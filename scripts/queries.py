# -*- coding: utf-8 -*-
"""所有看板 SQL，全部为只读聚合查询。"""

# 数据版本号：基础表发生变化时，(n, s, max_id) 三元组必有一条改变
SQL_VERSION = """
SELECT COUNT(*)                          AS n,
       ROUND(COALESCE(SUM(amount), 0), 2) AS s,
       COALESCE(MAX(id), 0)              AS max_id
FROM previous_lesson_orders
"""

# 顶部 KPI
SQL_KPI = """
SELECT (SELECT ROUND(COALESCE(SUM(total_amount), 0), 2) FROM monthly_trend) AS sales,
       (SELECT COUNT(*) FROM data_preparation)                              AS order_lines,
       (SELECT ROUND((SUM(amount) - SUM(cost)) / NULLIF(SUM(amount), 0) * 100, 2)
          FROM data_preparation)                                           AS margin,
       (SELECT COUNT(DISTINCT region) FROM previous_lesson_orders)          AS regions,
       (SELECT COUNT(DISTINCT product_category) FROM previous_lesson_orders) AS categories
"""

# 各区域销售额（环形图）
SQL_REGION = """
SELECT region, ROUND(SUM(grand_total), 2) AS amount
FROM highlight_range
GROUP BY region
ORDER BY amount DESC
"""

# 产品类别销售额（柱状图）
SQL_CATEGORY = """
SELECT '彩盒'     AS category, ROUND(SUM(gift_box), 2)      AS amount FROM highlight_range
UNION ALL SELECT '宠物用品', ROUND(SUM(pet_supplies), 2)    FROM highlight_range
UNION ALL SELECT '服装',     ROUND(SUM(apparel), 2)         FROM highlight_range
UNION ALL SELECT '警告标',   ROUND(SUM(warning_label), 2)   FROM highlight_range
UNION ALL SELECT '暖靴',     ROUND(SUM(warm_boots), 2)      FROM highlight_range
UNION ALL SELECT '睡袋',     ROUND(SUM(sleeping_bag), 2)    FROM highlight_range
ORDER BY amount DESC
"""

# 订单行金额 Top10（横向条形图）
SQL_TOP10 = """
SELECT erpco_no, product_category, ROUND(amount, 2) AS amount
FROM data_preparation
ORDER BY amount DESC
LIMIT 10
"""

# 区域 × 12 个月（多折线）
SQL_TREND = """
SELECT region, jan_amount, feb_amount, mar_amount, apr_amount, may_amount, jun_amount,
       jul_amount, aug_amount, sep_amount, oct_amount, nov_amount, dec_amount
FROM monthly_trend
ORDER BY total_amount DESC
"""

# 季度 × 品类（堆叠柱）
SQL_QUARTER = """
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
"""

# 月度销售额（面积图）
SQL_MONTH = """
SELECT order_month, ROUND(total_amount, 2) AS total_amount
FROM data_bars
ORDER BY CAST(REPLACE(order_month, '月', '') AS UNSIGNED)
"""
