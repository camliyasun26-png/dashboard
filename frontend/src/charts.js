// Plotly figure 构造：与 v1（Python charts.py）保持 1:1 的视觉与交互
export const PALETTE = ['#18C8FF', '#37E6B4', '#7C6CFF', '#FFB454', '#FF6B9A', '#5CE1E6']

const FONT = 'Microsoft YaHei, Microsoft JhengHei, sans-serif'
const GRID = 'rgba(120,180,255,.10)'
const AXIS = 'rgba(120,180,255,.25)'

function baseLayout(legend = true, margin) {
  return {
    paper_bgcolor: 'rgba(0,0,0,0)',
    plot_bgcolor: 'rgba(0,0,0,0)',
    font: { family: FONT, size: 12, color: '#C9DDF5' },
    margin: margin || { l: 52, r: 18, t: 26, b: 32 },
    showlegend: legend,
    legend: {
      orientation: 'h',
      yanchor: 'bottom',
      y: 1.0,
      x: 0,
      bgcolor: 'rgba(0,0,0,0)',
      font: { size: 11 }
    },
    hoverlabel: {
      bgcolor: '#0E2344',
      bordercolor: '#1E5B9E',
      font: { color: '#E8F4FF', family: FONT }
    },
    xaxis: {
      showgrid: false,
      zeroline: false,
      linecolor: AXIS,
      tickfont: { size: 11 }
    },
    yaxis: {
      showgrid: true,
      gridcolor: GRID,
      zeroline: false,
      tickfont: { size: 11 }
    }
  }
}

export function emptyFigure(text = '暂无数据') {
  const layout = baseLayout(false)
  layout.xaxis.visible = false
  layout.yaxis.visible = false
  layout.annotations = [
    {
      text,
      showarrow: false,
      x: 0.5,
      y: 0.5,
      font: { size: 14, color: '#6E8BB5', family: FONT }
    }
  ]
  return { data: [], layout }
}

/** 区域销售额占比：环形图，中心显示总额（万元） */
export function regionDonut(rows) {
  if (!rows || !rows.length) return emptyFigure()
  const labels = rows.map((r) => r.label)
  const values = rows.map((r) => r.value)
  const total = values.reduce((sum, v) => sum + v, 0)
  const layout = baseLayout(true, { l: 8, r: 8, t: 26, b: 8 })
  layout.annotations = [
    {
      text:
        "<span style='font-size:11px;color:#8FB4DE'>总销售额</span><br>" +
        `<b style='font-size:17px;color:#E8F4FF'>${(total / 1e4).toLocaleString('zh-CN', {
          minimumFractionDigits: 1,
          maximumFractionDigits: 1
        })} 万</b>`,
      showarrow: false,
      x: 0.5,
      y: 0.5
    }
  ]
  return {
    data: [
      {
        type: 'pie',
        labels,
        values,
        hole: 0.58,
        sort: false,
        marker: { colors: PALETTE, line: { color: '#0B1736', width: 2 } },
        textinfo: 'percent',
        textfont: { size: 11, color: '#E8F4FF' },
        hovertemplate: '%{label}<br>¥%{value:,.2f}<br>占比 %{percent}<extra></extra>'
      }
    ],
    layout
  }
}

/** 产品类别销售额：纵向柱状图，柱外标注万元 */
export function categoryBar(rows) {
  if (!rows || !rows.length) return emptyFigure()
  const layout = baseLayout(false)
  layout.yaxis.tickformat = ',.0f'
  return {
    data: [
      {
        type: 'bar',
        x: rows.map((r) => r.label),
        y: rows.map((r) => r.value),
        marker: { color: PALETTE.slice(0, rows.length), line: { width: 0 } },
        text: rows.map((r) => `${(r.value / 1e4).toLocaleString('zh-CN', { maximumFractionDigits: 0 })}万`),
        textposition: 'outside',
        textfont: { size: 10, color: '#A9C7E8' },
        hovertemplate: '%{x}<br>¥%{y:,.2f}<extra></extra>'
      }
    ],
    layout
  }
}

/** 订单金额 Top10：横向条形图（金额从下往上递增） */
export function top10Bar(rows) {
  if (!rows || !rows.length) return emptyFigure()
  const sorted = [...rows].sort((a, b) => a.amount - b.amount)
  const layout = baseLayout(false, { l: 110, r: 60, t: 26, b: 32 })
  layout.xaxis.showgrid = true
  layout.xaxis.gridcolor = GRID
  layout.xaxis.tickformat = ',.0f'
  layout.yaxis.showgrid = false
  layout.yaxis.tickfont = { size: 10 }
  return {
    data: [
      {
        type: 'bar',
        orientation: 'h',
        x: sorted.map((r) => r.amount),
        y: sorted.map((r) => r.erpcoNo),
        marker: { color: '#18C8FF', line: { width: 0 } },
        text: sorted.map(
          (r) => `${(r.amount / 1e4).toLocaleString('zh-CN', { minimumFractionDigits: 1, maximumFractionDigits: 1 })}万`
        ),
        textposition: 'outside',
        textfont: { size: 10, color: '#A9C7E8' },
        customdata: sorted.map((r) => r.productCategory),
        hovertemplate: '%{y}<br>%{customdata}<br>¥%{x:,.2f}<extra></extra>'
      }
    ],
    layout
  }
}

/** 区域 × 月份趋势：多折线 */
export function trendLines(trend) {
  if (!trend || !trend.series || !trend.series.length) return emptyFigure()
  const layout = baseLayout(true)
  layout.yaxis.tickformat = ',.0f'
  const data = trend.series.map((s, i) => {
    const color = PALETTE[i % PALETTE.length]
    return {
      type: 'scatter',
      mode: 'lines+markers',
      name: s.name,
      x: trend.labels,
      y: s.values,
      line: { color, width: 2, shape: 'spline' },
      marker: { size: 4, color },
      hovertemplate: `%{x} ¥%{y:,.0f}<extra>${s.name}</extra>`
    }
  })
  return { data, layout }
}

/** 季度 × 品类：堆叠柱状图 */
export function quarterStack(quarter) {
  if (!quarter || !quarter.series || !quarter.series.length) return emptyFigure()
  const layout = baseLayout(true)
  layout.barmode = 'stack'
  layout.bargap = 0.35
  layout.yaxis.tickformat = ',.0f'
  const data = quarter.series.map((s, i) => ({
    type: 'bar',
    name: s.name,
    x: quarter.labels,
    y: s.values,
    marker: { color: PALETTE[i % PALETTE.length] },
    hovertemplate: `%{x}<br>${s.name} ¥%{y:,.0f}<extra></extra>`
  }))
  return { data, layout }
}

/** 月度销售额：面积图 */
export function monthArea(rows) {
  if (!rows || !rows.length) return emptyFigure()
  const layout = baseLayout(false)
  layout.yaxis.tickformat = ',.0f'
  return {
    data: [
      {
        type: 'scatter',
        mode: 'lines',
        x: rows.map((r) => r.label),
        y: rows.map((r) => r.value),
        line: { color: '#37E6B4', width: 2, shape: 'spline' },
        fill: 'tozeroy',
        fillcolor: 'rgba(55,230,180,.18)',
        hovertemplate: '%{x}<br>¥%{y:,.2f}<extra></extra>'
      }
    ],
    layout
  }
}
