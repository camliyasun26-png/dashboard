# -*- coding: utf-8 -*-
"""页面内的可复用组件：标题栏、KPI 卡、图表卡。"""
from dash import html


def topbar(updated_id: str, button_id: str):
    return html.Div([
        html.Div([
            html.Span("▣", className="logo"),
            html.Span("销售数据可视化大屏", className="app-title"),
            html.Span("dashboard2 · MySQL 实时聚合", className="app-sub"),
        ], className="brand"),
        html.Div([
            html.Span("", id=updated_id, className="updated"),
            html.Button("⟳ 立即刷新", id=button_id, className="refresh-btn", n_clicks=0),
        ], className="toolbar"),
    ], className="topbar")


def kpi_card(label: str, value_id: str, accent: str, hint: str = ""):
    return html.Div([
        html.Div(className="kpi-bar", style={"background": accent}),
        html.Div(label, className="kpi-label"),
        html.Div("—", id=value_id, className="kpi-value"),
        html.Div(hint, className="kpi-sub"),
    ], className="kpi-card")


def chart_card(index: str, title: str, graph, hint: str = ""):
    return html.Div([
        html.Div([
            html.Span(title, className="card-title"),
            html.Span(hint, className="card-hint"),
            html.Button("⛶", id={"type": "fs-btn", "index": index},
                        className="fs-btn", n_clicks=0, title="全屏 / 还原"),
        ], className="card-head"),
        html.Div(graph, className="card-body"),
    ], id={"type": "card", "index": index}, className="card")
