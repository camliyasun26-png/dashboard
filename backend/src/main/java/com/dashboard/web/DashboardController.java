package com.dashboard.web;

import com.dashboard.dto.DashboardSnapshot;
import com.dashboard.service.DashboardService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.LinkedHashMap;
import java.util.Map;

/**
 * 大屏对外的 HTTP 接口，全部给 Vue 调用。
 */
@RestController
@RequestMapping("/api")
public class DashboardController {

    private static final Logger log = LoggerFactory.getLogger(DashboardController.class);

    private final DashboardService service;
    private final long refreshMs;

    public DashboardController(DashboardService service,
                               @Value("${dashboard.refresh-ms:10000}") long refreshMs) {
        this.service = service;
        this.refreshMs = refreshMs;
    }

    /** 页面标题与轮询间隔，避免前端写死。 */
    @GetMapping("/dashboard/meta")
    public Map<String, Object> meta() {
        Map<String, Object> body = new LinkedHashMap<>();
        body.put("title", "销售数据可视化大屏");
        body.put("subtitle", "dashboard2 · MySQL + Redis 实时聚合");
        body.put("refreshMs", refreshMs);
        return body;
    }

    /** 一次拿全 4 个 KPI + 6 张图的数据。 */
    @GetMapping("/dashboard/snapshot")
    public DashboardSnapshot snapshot() {
        return service.snapshot();
    }

    /** 轻量接口：只取数据指纹，供前端判断是否需要刷新。 */
    @GetMapping("/dashboard/version")
    public Map<String, String> version() {
        return Map.of("version", service.version());
    }

    @GetMapping("/health")
    public DashboardService.Health health() {
        return service.health();
    }

    @ExceptionHandler(Exception.class)
    public ResponseEntity<Map<String, String>> handle(Exception ex) {
        log.error("接口处理失败", ex);
        String message = ex.getMessage() == null ? ex.getClass().getSimpleName() : ex.getMessage();
        return ResponseEntity.status(HttpStatus.SERVICE_UNAVAILABLE)
                .body(Map.of("error", message));
    }
}
