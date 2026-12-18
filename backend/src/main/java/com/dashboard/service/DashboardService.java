package com.dashboard.service;

import com.dashboard.dto.DashboardSnapshot;
import com.dashboard.dto.DashboardSnapshot.Payload;
import com.dashboard.repo.DashboardRepository;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.data.redis.connection.RedisConnection;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Service;

import java.time.Duration;
import java.time.LocalTime;
import java.time.format.DateTimeFormatter;

/**
 * 业务层：先取数据指纹，再按指纹读写 Redis 快照。
 * 基础表一更新 → 指纹变化 → 新 key，天然不会读到旧数据；
 * 指纹对得上时直接命中缓存，避免每次轮询都打 7 条聚合查询。
 */
@Service
public class DashboardService {

    private static final Logger log = LoggerFactory.getLogger(DashboardService.class);
    private static final String SNAPSHOT_PREFIX = "dashboard:snapshot:";
    private static final String VERSION_KEY = "dashboard:version";
    private static final DateTimeFormatter TIME = DateTimeFormatter.ofPattern("HH:mm:ss");

    private final DashboardRepository repository;
    private final StringRedisTemplate redis;
    private final ObjectMapper mapper;
    private final Duration snapshotTtl;
    private final Duration versionTtl;

    private volatile boolean redisWarned = false;

    public DashboardService(DashboardRepository repository,
                            StringRedisTemplate redis,
                            ObjectMapper mapper,
                            @Value("${dashboard.cache.snapshot-ttl-seconds:60}") long snapshotTtlSeconds,
                            @Value("${dashboard.cache.version-ttl-seconds:3}") long versionTtlSeconds) {
        this.repository = repository;
        this.redis = redis;
        this.mapper = mapper;
        this.snapshotTtl = Duration.ofSeconds(snapshotTtlSeconds);
        this.versionTtl = Duration.ofSeconds(versionTtlSeconds);
    }

    public DashboardSnapshot snapshot() {
        String version = version();
        String key = SNAPSHOT_PREFIX + version;

        String cached = redisGet(key);
        if (cached != null) {
            try {
                return mapper.readValue(cached, Payload.class)
                        .wrap(version, LocalTime.now().format(TIME), true);
            } catch (Exception ex) {
                log.warn("快照缓存反序列化失败，回退数据库查询：{}", ex.getMessage());
            }
        }

        Payload payload = load();
        try {
            redisPut(key, mapper.writeValueAsString(payload), snapshotTtl);
        } catch (Exception ex) {
            log.warn("快照写入 Redis 失败：{}", ex.getMessage());
        }
        return payload.wrap(version, LocalTime.now().format(TIME), false);
    }

    public String version() {
        String cached = redisGet(VERSION_KEY);
        if (cached != null) {
            return cached;
        }
        String version = repository.version();
        redisPut(VERSION_KEY, version, versionTtl);
        return version;
    }

    public Health health() {
        boolean mysql;
        String message = "";
        try {
            mysql = repository.ping();
        } catch (Exception ex) {
            mysql = false;
            message = ex.getMessage() == null ? ex.getClass().getSimpleName() : ex.getMessage();
        }
        return new Health(mysql, redisPing(), message);
    }

    private Payload load() {
        return new Payload(
                repository.kpi(),
                repository.region(),
                repository.category(),
                repository.top10(),
                repository.trend(),
                repository.quarter(),
                repository.month());
    }

    private String redisGet(String key) {
        try {
            return redis.opsForValue().get(key);
        } catch (RuntimeException ex) {
            warnRedis(ex);
            return null;
        }
    }

    private void redisPut(String key, String value, Duration ttl) {
        try {
            redis.opsForValue().set(key, value, ttl);
        } catch (RuntimeException ex) {
            warnRedis(ex);
        }
    }

    private boolean redisPing() {
        try (RedisConnection connection = redis.getConnectionFactory().getConnection()) {
            return "PONG".equalsIgnoreCase(connection.ping());
        } catch (RuntimeException ex) {
            return false;
        }
    }

    /** Redis 不可用时只提示一次，业务继续走数据库，看板不中断。 */
    private void warnRedis(RuntimeException ex) {
        if (!redisWarned) {
            redisWarned = true;
            log.warn("Redis 不可用，已降级为直查 MySQL：{}", ex.getMessage());
        }
    }

    /** /api/health 的返回体。 */
    public record Health(boolean mysql, boolean redis, String message) {
    }
}
