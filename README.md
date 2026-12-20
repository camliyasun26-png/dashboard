# 销售数据可视化大屏（v1 · Python + Dash）

基于 MySQL 销售数据的实时可视化大屏。后端用 Python 直接查询 MySQL 并聚合，前端用 Dash + Plotly 渲染深色科技风看板，单个进程同时提供页面与数据。

> 本仓库 `main` 分支为 **v1（Python + Dash）**；`v2` 分支为 **Spring Boot + Vue + Redis** 重构版，业务口径与 v1 完全一致。

---

# 本地网页界面示例

### 主看板：KPI 与区域 / 品类汇总

![主看板](_image/demo1.png)

> 顶部 4 项 KPI：销售额合计 28,887,612.99、订单行数 1,206、综合毛利率 13.7%、覆盖 5 区域 / 6 品类；下方为区域销售额占比环形图与产品类别柱状图。

### 明细与趋势：Top10、区域趋势、季度构成、月度走势

![明细与趋势](_image/demo2.png)

> 订单金额 Top10、区域 × 月份多折线、季度 × 品类堆叠柱、月度销售额面积图；每张卡片右上角 ⛶ 进入全屏，✕ 或 `Esc` 退出。

---

## 界面构成

| 区域 | 内容 |
| --- | --- |
| 顶部 KPI（4 项） | 销售额合计、订单行数、综合毛利率、覆盖范围（区域 / 品类数） |
| 区域销售额占比 | 环形图，按区域汇总 |
| 产品类别销售额 | 柱状图，6 个品类 |
| 订单金额 Top10 | 横向条形图，ERPCO 订单行 |
| 区域 × 月份趋势 | 多折线，12 个月 |
| 季度 × 品类构成 | 堆叠柱状图 |
| 月度销售额走势 | 面积图，全年 12 个月 |

交互：

- 每 **10 秒**自动刷新，顶部「刷新」按钮可手动触发
- 每张图表卡片右上角 **⛶** 进入全屏，**✕** 或 `Esc` 退出
- 基础表数据变更后，图表随下一次刷新自动同步（视图实时计算，无快照延迟）

---

## 技术栈

| 层次 | 选型 |
| --- | --- |
| 数据库 | MySQL 8.0（InnoDB） |
| 数据访问 | SQLAlchemy 2.0 + PyMySQL |
| 计算 | pandas |
| Web 框架 | Dash 4.5（Flask 内核） |
| 图表 | Plotly 5.24 |
| 语言 | Python 3.9+（开发环境 3.13） |

---

## 目录结构

```
dashboard/
├── README.md
├── .gitignore
└── scripts/
    ├── app.py            # Dash 应用、布局、回调（刷新 / 全屏）
    ├── config.py         # 读取 .env，数据库与刷新配置
    ├── db.py             # 连接池、查询封装、数据指纹
    ├── queries.py        # 7 条只读聚合 SQL
    ├── charts.py         # 6 个 Plotly 图表构造函数
    ├── components.py     # 顶栏、KPI 卡、图表卡
    ├── assets/
    │   └── style.css     # 深色大屏样式、3×2 栅格、全屏态
    ├── requirements.txt
    └── .env              # 本地口令，已被 .gitignore 排除
```

---

## 数据准备（MySQL）

看板依赖 `dashboard2` 库中的 1 张基础表与 4 张视图：

| 对象 | 类型 | 说明 |
| --- | --- | --- |
| `previous_lesson_orders` | 表 | 订单明细基础表，字段含 `invoice_no`、`work_order_no`、`erpco_no`、`region`、`product_category`、`quantity`、`amount`、`cost`、`order_date` 等 |
| `highlight_range` | 视图 | 区域 / 季度 / 品类维度的汇总 |
| `data_preparation` | 视图 | 订单行粒度明细（用于 Top10 与毛利率） |
| `monthly_trend` | 视图 | 区域 × 12 个月金额 |
| `data_bars` | 视图 | 月度销售额 |

视图使用 `CREATE OR REPLACE VIEW` 定义，每次查询实时计算，因此基础表一改，看板刷新后立即生效。

确认对象是否齐备：

```sql
USE dashboard2;
SHOW FULL TABLES WHERE Table_type = 'VIEW';
SELECT COUNT(*) FROM previous_lesson_orders;
```

### 数据口径

- 基础表 2440 行，实际对应 **1220 张订单**：每张订单被记录了两次，两行仅 `order_date` 不同，其余 10 列完全一致。
- 视图内使用 `ROW_NUMBER() OVER (PARTITION BY invoice_no, work_order_no, erpco_no, region, product_category, quantity, amount, cost ORDER BY order_date)` 取 `rn = 1` 去重。不去重会导致销售额等指标整体翻倍。
- 综合毛利率 = `(SUM(amount) - SUM(cost)) / SUM(amount) × 100%`。

---

## 快速开始

### 1. 环境要求

- Python 3.9 及以上
- MySQL 8.0 已启动，且已建好上述基础表与视图

### 2. 安装依赖

```bash
cd scripts
pip install -r requirements.txt
```

### 3. 创建 `scripts/.env`

```ini
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=你的数据库口令
DB_NAME=dashboard2
REFRESH_MS=10000
APP_HOST=127.0.0.1
APP_PORT=8050
```

`.env` 已在 `.gitignore` 中排除，不会进入版本库。

### 4. 启动

```bash
cd scripts
python app.py
```

浏览器打开 <http://127.0.0.1:8050>。

---

## 配置项

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `DB_HOST` | `127.0.0.1` | MySQL 地址 |
| `DB_PORT` | `3306` | MySQL 端口 |
| `DB_USER` | `root` | 用户名 |
| `DB_PASSWORD` | 空 | 口令 |
| `DB_NAME` | `dashboard2` | 库名 |
| `REFRESH_MS` | `10000` | 自动刷新间隔（毫秒） |
| `APP_HOST` | `127.0.0.1` | 监听地址，局域网访问改为 `0.0.0.0` |
| `APP_PORT` | `8050` | 监听端口 |

---

## 实现要点

- **单回调多输出**：一次刷新同时产出 4 个 KPI、6 张图、更新时间与错误条，避免回调互相等待。
- **数据指纹**：`(COUNT(*), ROUND(SUM(amount),2), MAX(id))` 三元组不变时直接 `no_update`，不做无谓重绘。
- **异常降级**：数据库不可达时不崩溃，页面顶部显示红色提示条，保留上一次可用画面。
- **静态资源定位**：`assets_folder` 基于 `__file__` 解析，任意工作目录启动样式都不丢。
- **全屏切换**：`MATCH` 模式回调在卡片上切换 `is-full` 类，并用 `Plotly.Plots.resize` 适配尺寸。

---

## 已知说明

- 季度图例顺序为「第一季 / 第三季 / 第二季 / 第四季」，源于 SQL 中按字符串 `ORDER BY quarter` 排序，属既有口径，如需自然季度顺序可改为 `FIELD(quarter, '第一季度', ...)`。
- 页面为深色大屏风格，建议 1920×1080 及以上分辨率浏览；窄屏下栅格会自动降为单列。

---

## 版本说明

| 分支 | 技术栈 | 说明 |
| --- | --- | --- |
| `main` | MySQL + Python（Dash / Plotly） | 本 README 对应版本 |
| `v2` | MySQL + Redis + Spring Boot + Vue 3 | 后端补充 Redis 指纹缓存与 REST 接口，前端改为 Vue + Plotly.js |

两版图表数量、KPI 定义与统计口径保持一致。
