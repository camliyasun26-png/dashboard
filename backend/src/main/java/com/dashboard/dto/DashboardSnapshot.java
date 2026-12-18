package com.dashboard.dto;

import java.util.List;

/**
 * 一次请求返回的看板快照。业务口径与 v1（Dash 版）完全一致：
 * 6 张图 + 4 个 KPI，全部由 MySQL 聚合查询得到，前端只负责渲染。
 *
 * @param version     数据指纹 n|sum|maxId，基础表变化时必然改变
 * @param generatedAt 响应生成时间（HH:mm:ss），缓存命中时也取当前时间
 * @param cached      本次是否命中 Redis 快照缓存
 */
public record DashboardSnapshot(
        String version,
        String generatedAt,
        boolean cached,
        Kpi kpi,
        List<Point> region,
        List<Point> category,
        List<TopOrder> top10,
        Trend trend,
        Quarter quarter,
        List<Point> month) {

    /** 顶部 4 个 KPI：销售额、订单行数、毛利率、覆盖范围。 */
    public record Kpi(double sales, long orderLines, Double margin, int regions, int categories) {
    }

    /** 通用「名称 + 数值」聚合点，用于环形图/柱状图/面积图。 */
    public record Point(String label, double value) {
    }

    /** 订单金额 Top10 的明细行。 */
    public record TopOrder(String erpcoNo, String productCategory, double amount) {
    }

    /** 一条折线/堆叠柱系列。 */
    public record Series(String name, List<Double> values) {
    }

    /** 区域 × 12 个月趋势。 */
    public record Trend(List<String> labels, List<Series> series) {
    }

    /** 季度 × 品类构成。 */
    public record Quarter(List<String> labels, List<Series> series) {
    }

    /** Redis 只缓存这部分纯数据，时间戳与命中标记每次重算。 */
    public record Payload(Kpi kpi,
                          List<Point> region,
                          List<Point> category,
                          List<TopOrder> top10,
                          Trend trend,
                          Quarter quarter,
                          List<Point> month) {

        public DashboardSnapshot wrap(String version, String generatedAt, boolean cached) {
            return new DashboardSnapshot(version, generatedAt, cached,
                    kpi, region, category, top10, trend, quarter, month);
        }
    }
}
