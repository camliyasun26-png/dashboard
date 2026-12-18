# -*- coding: utf-8 -*-
"""Plotly 图表构造，统一深色大屏风格。"""
import pandas as pd
import plotly.graph_objects as go

FONT = "Microsoft YaHei, Microsoft JhengHei, sans-serif"
PALETTE = ["#18C8FF", "#37E6B4", "#7C6CFF", "#FFB454", "#FF6B9A", "#5CE1E6"]
MONTH_COLS = ["jan_amount", "feb_amount", "mar_amount", "apr_amount", "may_amount", "jun_amount",
              "jul_amount", "aug_amount", "sep_amount", "oct_amount", "nov_amount", "dec_amount"]
MONTH_LABELS = [f"{i}月" for i in range(1, 13)]
CATEGORY_COLS = {"gift_box": "彩盒", "pet_supplies": "宠物用品", "apparel": "服装",
                 "warning_label": "警告标", "warm_boots": "暖靴", "sleeping_bag": "睡袋"}


def _layout(fig: go.Figure, legend: bool = True, margin: dict | None = None) -> go.Figure:
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, size=12, color="#C9DDF5"),
        margin=margin or dict(l=52, r=18, t=26, b=32),
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0,
                    bgcolor="rgba(0,0,0,0)", font=dict(size=11)),
        hoverlabel=dict(bgcolor="#0E2344", bordercolor="#1E5B9E",
                        font=dict(color="#E8F4FF", family=FONT)),
    )
    fig.update_xaxes(showgrid=False, zeroline=False,
                     linecolor="rgba(120,180,255,.25)", tickfont=dict(size=11))
    fig.update_yaxes(showgrid=True, gridcolor="rgba(120,180,255,.10)",
                     zeroline=False, tickfont=dict(size=11))
    return fig


def empty_figure(text: str = "暂无数据") -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text=text, showarrow=False, x=0.5, y=0.5,
                       font=dict(size=14, color="#6E8BB5", family=FONT))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return _layout(fig, legend=False)


def region_donut(df: pd.DataFrame) -> go.Figure:
    if df.empty:
        return empty_figure()
    fig = go.Figure(go.Pie(
        labels=df["region"], values=df["amount"], hole=0.58, sort=False,
        marker=dict(colors=PALETTE, line=dict(color="#0B1736", width=2)),
        textinfo="percent", textfont=dict(size=11, color="#E8F4FF"),
        hovertemplate="%{label}<br>¥%{value:,.2f}<br>占比 %{percent}<extra></extra>",
    ))
    total = float(df["amount"].sum())
    fig.add_annotation(
        text=f"<span style='font-size:11px;color:#8FB4DE'>总销售额</span><br>"
             f"<b style='font-size:17px;color:#E8F4FF'>{total / 1e4:,.1f} 万</b>",
        showarrow=False, x=0.5, y=0.5,
    )
    return _layout(fig, legend=True, margin=dict(l=8, r=8, t=26, b=8))


def category_bar(df: pd.DataFrame) -> go.Figure:
    if df.empty:
        return empty_figure()
    fig = go.Figure(go.Bar(
        x=df["category"], y=df["amount"],
        marker=dict(color=PALETTE[:len(df)], line=dict(width=0)),
        text=[f"{v / 1e4:,.0f}万" for v in df["amount"]],
        textposition="outside", textfont=dict(size=10, color="#A9C7E8"),
        hovertemplate="%{x}<br>¥%{y:,.2f}<extra></extra>",
    ))
    fig.update_yaxes(tickformat=",.0f")
    return _layout(fig, legend=False)


def top10_bar(df: pd.DataFrame) -> go.Figure:
    if df.empty:
        return empty_figure()
    df = df.sort_values("amount")
    fig = go.Figure(go.Bar(
        x=df["amount"], y=df["erpco_no"], orientation="h",
        marker=dict(color="#18C8FF", line=dict(width=0)),
        text=[f"{v / 1e4:,.1f}万" for v in df["amount"]],
        textposition="outside", textfont=dict(size=10, color="#A9C7E8"),
        customdata=df["product_category"],
        hovertemplate="%{y}<br>%{customdata}<br>¥%{x:,.2f}<extra></extra>",
    ))
    fig.update_xaxes(showgrid=True, gridcolor="rgba(120,180,255,.10)", tickformat=",.0f")
    fig.update_yaxes(showgrid=False, tickfont=dict(size=10))
    return _layout(fig, legend=False, margin=dict(l=110, r=60, t=26, b=32))


def trend_lines(df: pd.DataFrame) -> go.Figure:
    if df.empty:
        return empty_figure()
    fig = go.Figure()
    for i, (_, row) in enumerate(df.iterrows()):
        color = PALETTE[i % len(PALETTE)]
        fig.add_trace(go.Scatter(
            x=MONTH_LABELS, y=[row[c] for c in MONTH_COLS],
            name=row["region"], mode="lines+markers",
            line=dict(color=color, width=2, shape="spline"),
            marker=dict(size=4, color=color),
            hovertemplate="%{x} ¥%{y:,.0f}<extra>" + str(row["region"]) + "</extra>",
        ))
    fig.update_yaxes(tickformat=",.0f")
    return _layout(fig, legend=True)


def quarter_stack(df: pd.DataFrame) -> go.Figure:
    if df.empty:
        return empty_figure()
    fig = go.Figure()
    for i, (col, label) in enumerate(CATEGORY_COLS.items()):
        if col not in df.columns:
            continue
        fig.add_trace(go.Bar(
            x=df["quarter"], y=df[col], name=label,
            marker=dict(color=PALETTE[i % len(PALETTE)]),
            hovertemplate="%{x}<br>" + label + " ¥%{y:,.0f}<extra></extra>",
        ))
    fig.update_layout(barmode="stack", bargap=0.35)
    fig.update_yaxes(tickformat=",.0f")
    return _layout(fig, legend=True)


def month_area(df: pd.DataFrame) -> go.Figure:
    if df.empty:
        return empty_figure()
    fig = go.Figure(go.Scatter(
        x=df["order_month"], y=df["total_amount"],
        mode="lines", line=dict(color="#37E6B4", width=2, shape="spline"),
        fill="tozeroy", fillcolor="rgba(55,230,180,.18)",
        hovertemplate="%{x}<br>¥%{y:,.2f}<extra></extra>",
    ))
    fig.update_yaxes(tickformat=",.0f")
    return _layout(fig, legend=False)
