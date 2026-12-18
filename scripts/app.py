# -*- coding: utf-8 -*-
"""销售数据可视化大屏：Dash + Plotly + MySQL(dashboard2)。"""
from datetime import datetime
from pathlib import Path

import pandas as pd
from dash import (ALL, MATCH, Dash, Input, Output, State, callback,
                  clientside_callback, ctx, dcc, html, no_update)

import charts
import components
import config
import db
from queries import (SQL_CATEGORY, SQL_KPI, SQL_MONTH, SQL_QUARTER,
                     SQL_REGION, SQL_TOP10, SQL_TREND)

ASSETS_DIR = Path(__file__).resolve().parent / "assets"

app = Dash(__name__, title="销售数据可视化大屏", update_title=None,
           assets_folder=str(ASSETS_DIR),
           suppress_callback_exceptions=True, meta_tags=[
               {"name": "viewport", "content": "width=device-width, initial-scale=1"}])

GRAPH_CONFIG = {"displayModeBar": False, "responsive": True}

CHART_CARDS = [
    ("region", "区域销售额占比", "fig-region", "各区域合计 / 环形占比"),
    ("category", "产品类别销售额", "fig-category", "6 个品类纵向汇总"),
    ("top10", "订单金额 Top10", "fig-top", "ERPCO 订单行"),
    ("trend", "区域 × 月份趋势", "fig-trend", "12 个月多折线"),
    ("quarter", "季度 × 品类构成", "fig-quarter", "堆叠柱状"),
    ("month", "月度销售额走势", "fig-month", "全年面积图"),
]

app.layout = html.Div([
    dcc.Interval(id="tick", interval=config.REFRESH_MS, n_intervals=0),
    dcc.Store(id="version"),
    dcc.Store(id="resize-trigger"),

    components.topbar("updated-at", "refresh-btn"),
    html.Div(id="error-banner", className="banner", style={"display": "none"}),

    html.Div([
        components.kpi_card("销售额合计", "kpi-sales", "#18C8FF", "去重后订单金额"),
        components.kpi_card("订单行数", "kpi-orders", "#37E6B4", "ERPCO 订单行"),
        components.kpi_card("综合毛利率", "kpi-margin", "#FFB454", "(金额 - 成本) / 金额"),
        components.kpi_card("覆盖范围", "kpi-coverage", "#7C6CFF", "区域 / 产品类别"),
    ], className="kpi-row"),

    html.Div([
        components.chart_card(
            idx, title,
            dcc.Graph(id=graph_id, config=GRAPH_CONFIG, style={"height": "100%"}),
            hint,
        )
        for idx, title, graph_id, hint in CHART_CARDS
    ], className="grid"),
], className="page")


def _short(exc: Exception, limit: int = 200) -> str:
    msg = str(exc).replace("\n", " ")
    if config.DB_PASSWORD:
        msg = msg.replace(config.DB_PASSWORD, "***")
    return msg[:limit]


@callback(
    Output("kpi-sales", "children"),
    Output("kpi-orders", "children"),
    Output("kpi-margin", "children"),
    Output("kpi-coverage", "children"),
    Output("fig-region", "figure"),
    Output("fig-category", "figure"),
    Output("fig-top", "figure"),
    Output("fig-trend", "figure"),
    Output("fig-quarter", "figure"),
    Output("fig-month", "figure"),
    Output("updated-at", "children"),
    Output("error-banner", "children"),
    Output("error-banner", "style"),
    Output("version", "data"),
    Input("tick", "n_intervals"),
    Input("refresh-btn", "n_clicks"),
    State("version", "data"),
    prevent_initial_call=False,
)
def refresh(n_intervals, n_clicks, version):
    try:
        signature = list(db.data_version())
    except Exception as exc:  # 数据库不可用时降级为提示条，不打断页面
        return (*[no_update] * 10, no_update,
                f"数据库连接失败：{_short(exc)}",
                {"display": "block"}, no_update)

    # 自动轮询且数据未变化 -> 不重绘，避免闪烁
    if ctx.triggered_id == "tick" and version == signature:
        return (no_update,) * 14

    try:
        kpi = db.query(SQL_KPI).iloc[0]
        region_df = db.query(SQL_REGION)
        category_df = db.query(SQL_CATEGORY)
        top10_df = db.query(SQL_TOP10)
        trend_df = db.query(SQL_TREND)
        quarter_df = db.query(SQL_QUARTER)
        month_df = db.query(SQL_MONTH)
    except Exception as exc:
        return (*[no_update] * 10, no_update,
                f"查询失败：{_short(exc)}", {"display": "block"}, no_update)

    sales = float(kpi["sales"] or 0)
    order_lines = int(kpi["order_lines"] or 0)
    margin = kpi["margin"]
    regions = int(kpi["regions"] or 0)
    categories = int(kpi["categories"] or 0)
    margin_text = "—" if pd.isna(margin) else f"{float(margin):.1f}%"

    return (
        f"{sales:,.2f}",
        f"{order_lines:,}",
        margin_text,
        f"{regions} 区域 / {categories} 品类",
        charts.region_donut(region_df),
        charts.category_bar(category_df),
        charts.top10_bar(top10_df),
        charts.trend_lines(trend_df),
        charts.quarter_stack(quarter_df),
        charts.month_area(month_df),
        f"更新于 {datetime.now():%H:%M:%S}",
        "",
        {"display": "none"},
        signature,
    )


@callback(
    Output({"type": "card", "index": MATCH}, "className"),
    Output({"type": "fs-btn", "index": MATCH}, "children"),
    Input({"type": "fs-btn", "index": MATCH}, "n_clicks"),
    State({"type": "card", "index": MATCH}, "className"),
    prevent_initial_call=True,
)
def toggle_fullscreen(n_clicks, class_name):
    if "is-full" in (class_name or ""):
        return "card", "⛶"
    return "card is-full", "✕"


# 全屏 / 还原后让 Plotly 重新计算画布尺寸
clientside_callback(
    """
    function(_, __) {
        setTimeout(function () {
            document.querySelectorAll('.js-plotly-plot').forEach(function (p) {
                if (window.Plotly) { window.Plotly.Plots.resize(p); }
            });
        }, 120);
        return window.dash_clientside.no_update;
    }
    """,
    Output("resize-trigger", "data"),
    Input({"type": "fs-btn", "index": ALL}, "n_clicks"),
    prevent_initial_call=True,
)


if __name__ == "__main__":
    app.run(host=config.APP_HOST, port=config.APP_PORT, debug=False, use_reloader=False)
