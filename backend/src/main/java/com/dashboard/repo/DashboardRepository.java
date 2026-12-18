package com.dashboard.repo;

import com.dashboard.dto.DashboardSnapshot.Kpi;
import com.dashboard.dto.DashboardSnapshot.Point;
import com.dashboard.dto.DashboardSnapshot.Quarter;
import com.dashboard.dto.DashboardSnapshot.Series;
import com.dashboard.dto.DashboardSnapshot.TopOrder;
import com.dashboard.dto.DashboardSnapshot.Trend;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.math.BigDecimal;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * 看板全部 SQL，与 v1（Python 版 queries.py）逐条一致，只读聚合。
 */
@Repository
public class DashboardRepository {

    /** 数据指纹：基础表发生变化时 (n, s, max_id) 三元组必有一条改变。 */
    private static final String SQL_VERSION = """
            SELECT COUNT(*)                            AS n,
                   ROUND(COALESCE(SUM(amount), 0), 2)  AS s,
                   COALESCE(MAX(id), 0)                AS max_id
            FROM previous_lesson_orders
            """;

    private static final String SQL_KPI = """
            SELECT (SELECT ROUND(COALESCE(SUM(total_amount), 0), 2) FROM monthly_trend) AS sales,
                   (SELECT COUNT(*) FROM data_preparation)                              AS order_lines,
                   (SELECT ROUND((SUM(amount) - SUM(cost)) / NULLIF(SUM(amount), 0) * 100, 2)
                      FROM data_preparation)                                           AS margin,
                   (SELECT COUNT(DISTINCT region) FROM previous_lesson_orders)          AS regions,
                   (SELECT COUNT(DISTINCT product_category) FROM previous_lesson_orders) AS categories
            """;

    private static final String SQL_REGION = """
            SELECT region, ROUND(SUM(grand_total), 2) AS amount
            FROM highlight_range
            GROUP BY region
            ORDER BY amount DESC
            """;

    private static final String SQL_CATEGORY = """
            SELECT '彩盒'     AS category, ROUND(SUM(gift_box), 2)      AS amount FROM highlight_range
            UNION ALL SELECT '宠物用品', ROUND(SUM(pet_supplies), 2)    FROM highlight_range
            UNION ALL SELECT '服装',     ROUND(SUM(apparel), 2)         FROM highlight_range
            UNION ALL SELECT '警告标',   ROUND(SUM(warning_label), 2)   FROM highlight_range
            UNION ALL SELECT '暖靴',     ROUND(SUM(warm_boots), 2)      FROM highlight_range
            UNION ALL SELECT '睡袋',     ROUND(SUM(sleeping_bag), 2)    FROM highlight_range
            ORDER BY amount DESC
            """;

    private static final String SQL_TOP10 = """
            SELECT erpco_no, product_category, ROUND(amount, 2) AS amount
            FROM data_preparation
            ORDER BY amount DESC
            LIMIT 10
            """;

    private static final String SQL_TREND = """
            SELECT region, jan_amount, feb_amount, mar_amount, apr_amount, may_amount, jun_amount,
                   jul_amount, aug_amount, sep_amount, oct_amount, nov_amount, dec_amount
            FROM monthly_trend
            ORDER BY total_amount DESC
            """;

    private static final String SQL_QUARTER = """
            SELECT quarter,
                   ROUND(SUM(gift_box), 2)      AS gift_box,
                   ROUND(SUM(pet_supplies), 2)  AS pet_supplies,
                   ROUND(SUM(apparel), 2)       AS apparel,
                   ROUND(SUM(warning_label), 2) AS warning_label,
                   ROUND(SUM(warm_boots), 2)    AS warm_boots,
                   ROUND(SUM(sleeping_bag), 2)  AS sleeping_bag
            FROM highlight_range
            GROUP BY quarter
            ORDER BY quarter
            """;

    private static final String SQL_MONTH = """
            SELECT order_month, ROUND(total_amount, 2) AS total_amount
            FROM data_bars
            ORDER BY CAST(REPLACE(order_month, '月', '') AS UNSIGNED)
            """;

    /** 12 个月列名，与月度趋势查询对应。 */
    private static final String[] MONTH_COLUMNS = {
            "jan_amount", "feb_amount", "mar_amount", "apr_amount", "may_amount", "jun_amount",
            "jul_amount", "aug_amount", "sep_amount", "oct_amount", "nov_amount", "dec_amount"};

    /** 品类列名 → 中文名，堆叠柱的图例顺序。 */
    private static final Map<String, String> CATEGORY_COLUMNS = new LinkedHashMap<>();

    static {
        CATEGORY_COLUMNS.put("gift_box", "彩盒");
        CATEGORY_COLUMNS.put("pet_supplies", "宠物用品");
        CATEGORY_COLUMNS.put("apparel", "服装");
        CATEGORY_COLUMNS.put("warning_label", "警告标");
        CATEGORY_COLUMNS.put("warm_boots", "暖靴");
        CATEGORY_COLUMNS.put("sleeping_bag", "睡袋");
    }

    private final JdbcTemplate jdbc;

    public DashboardRepository(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    public String version() {
        return jdbc.queryForObject(SQL_VERSION, (rs, rowNum) ->
                rs.getLong("n") + "|" + plain(rs.getBigDecimal("s")) + "|" + rs.getLong("max_id"));
    }

    public Kpi kpi() {
        return jdbc.queryForObject(SQL_KPI, (rs, rowNum) -> {
            BigDecimal margin = rs.getBigDecimal("margin");
            return new Kpi(
                    value(rs.getBigDecimal("sales")),
                    rs.getLong("order_lines"),
                    margin == null ? null : margin.doubleValue(),
                    rs.getInt("regions"),
                    rs.getInt("categories"));
        });
    }

    public List<Point> region() {
        return jdbc.query(SQL_REGION, (rs, rowNum) ->
                new Point(rs.getString("region"), value(rs.getBigDecimal("amount"))));
    }

    public List<Point> category() {
        return jdbc.query(SQL_CATEGORY, (rs, rowNum) ->
                new Point(rs.getString("category"), value(rs.getBigDecimal("amount"))));
    }

    public List<TopOrder> top10() {
        return jdbc.query(SQL_TOP10, (rs, rowNum) -> new TopOrder(
                rs.getString("erpco_no"),
                rs.getString("product_category"),
                value(rs.getBigDecimal("amount"))));
    }

    public Trend trend() {
        List<String> labels = new ArrayList<>();
        for (int i = 1; i <= 12; i++) {
            labels.add(i + "月");
        }
        List<Series> series = jdbc.query(SQL_TREND, (rs, rowNum) -> {
            List<Double> values = new ArrayList<>(MONTH_COLUMNS.length);
            for (String column : MONTH_COLUMNS) {
                values.add(value(rs.getBigDecimal(column)));
            }
            return new Series(rs.getString("region"), values);
        });
        return new Trend(labels, series);
    }

    public Quarter quarter() {
        List<String> labels = new ArrayList<>();
        Map<String, List<Double>> buckets = new LinkedHashMap<>();
        CATEGORY_COLUMNS.values().forEach(name -> buckets.put(name, new ArrayList<>()));

        for (Map<String, Object> row : jdbc.queryForList(SQL_QUARTER)) {
            labels.add(String.valueOf(row.get("quarter")));
            CATEGORY_COLUMNS.forEach((column, name) ->
                    buckets.get(name).add(value((BigDecimal) row.get(column))));
        }

        List<Series> series = new ArrayList<>();
        buckets.forEach((name, values) -> series.add(new Series(name, values)));
        return new Quarter(labels, series);
    }

    public List<Point> month() {
        return jdbc.query(SQL_MONTH, (rs, rowNum) ->
                new Point(rs.getString("order_month"), value(rs.getBigDecimal("total_amount"))));
    }

    /** 连接自检，供 /api/health 使用。 */
    public boolean ping() {
        Integer one = jdbc.queryForObject("SELECT 1", Integer.class);
        return one != null && one == 1;
    }

    private static double value(BigDecimal decimal) {
        return decimal == null ? 0d : decimal.doubleValue();
    }

    private static String plain(BigDecimal decimal) {
        return decimal == null ? "0" : decimal.toPlainString();
    }
}
