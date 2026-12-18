<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import ChartCard from './components/ChartCard.vue'
import KpiCard from './components/KpiCard.vue'
import { getMeta, getSnapshot } from './api'
import {
  categoryBar,
  emptyFigure,
  monthArea,
  quarterStack,
  regionDonut,
  top10Bar,
  trendLines
} from './charts'

const CHART_CARDS = [
  { key: 'region', title: '区域销售额占比', hint: '各区域合计 / 环形占比' },
  { key: 'category', title: '产品类别销售额', hint: '6 个品类纵向汇总' },
  { key: 'top10', title: '订单金额 Top10', hint: 'ERPCO 订单行' },
  { key: 'trend', title: '区域 × 月份趋势', hint: '12 个月多折线' },
  { key: 'quarter', title: '季度 × 品类构成', hint: '堆叠柱状' },
  { key: 'month', title: '月度销售额走势', hint: '全年面积图' }
]

const KPI_CARDS = [
  { key: 'sales', label: '销售额合计', accent: '#18C8FF', hint: '去重后订单金额' },
  { key: 'orderLines', label: '订单行数', accent: '#37E6B4', hint: 'ERPCO 订单行' },
  { key: 'margin', label: '综合毛利率', accent: '#FFB454', hint: '(金额 - 成本) / 金额' },
  { key: 'coverage', label: '覆盖范围', accent: '#7C6CFF', hint: '区域 / 产品类别' }
]

const meta = ref({
  title: '销售数据可视化大屏',
  subtitle: 'dashboard2 · MySQL + Redis 实时聚合',
  refreshMs: 10000
})
const snapshot = ref(null)
const error = ref('')
const updatedAt = ref('')
const version = ref(null)

let timer = null

const figures = computed(() => {
  const data = snapshot.value
  if (!data) {
    const blank = emptyFigure()
    return Object.fromEntries(CHART_CARDS.map((card) => [card.key, blank]))
  }
  return {
    region: regionDonut(data.region),
    category: categoryBar(data.category),
    top10: top10Bar(data.top10),
    trend: trendLines(data.trend),
    quarter: quarterStack(data.quarter),
    month: monthArea(data.month)
  }
})

const kpiValues = computed(() => {
  const kpi = snapshot.value && snapshot.value.kpi
  if (!kpi) {
    return { sales: '—', orderLines: '—', margin: '—', coverage: '—' }
  }
  return {
    sales: Number(kpi.sales || 0).toLocaleString('zh-CN', {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2
    }),
    orderLines: Number(kpi.orderLines || 0).toLocaleString('zh-CN'),
    margin: kpi.margin == null ? '—' : `${Number(kpi.margin).toFixed(1)}%`,
    coverage: `${kpi.regions} 区域 / ${kpi.categories} 品类`
  }
})

/**
 * @param {boolean} manual 手动刷新时必定重绘；自动轮询在数据指纹未变时跳过，避免闪烁
 */
async function refresh(manual = false) {
  try {
    const data = await getSnapshot()
    error.value = ''
    if (!manual && snapshot.value && version.value === data.version) return
    version.value = data.version
    snapshot.value = data
    updatedAt.value = `更新于 ${data.generatedAt}`
  } catch (ex) {
    error.value = `接口请求失败：${ex.message}`
  }
}

function startPolling() {
  if (timer) window.clearInterval(timer)
  timer = window.setInterval(() => refresh(false), Number(meta.value.refreshMs) || 10000)
}

onMounted(async () => {
  try {
    const remote = await getMeta()
    meta.value = { ...meta.value, ...remote }
  } catch (ignored) {
    // meta 拉不到就用本地默认值，不阻断看板
  }
  await refresh(true)
  startPolling()
})

onBeforeUnmount(() => {
  if (timer) window.clearInterval(timer)
})
</script>

<template>
  <div class="page">
    <div class="topbar">
      <div class="brand">
        <span class="logo">▣</span>
        <span class="app-title">{{ meta.title }}</span>
        <span class="app-sub">{{ meta.subtitle }}</span>
      </div>
      <div class="toolbar">
        <span class="updated">{{ updatedAt }}</span>
        <button class="refresh-btn" @click="refresh(true)">⟳ 立即刷新</button>
      </div>
    </div>

    <div v-if="error" class="banner">{{ error }}</div>

    <div class="kpi-row">
      <KpiCard
        v-for="card in KPI_CARDS"
        :key="card.key"
        :label="card.label"
        :value="kpiValues[card.key]"
        :hint="card.hint"
        :accent="card.accent"
      />
    </div>

    <div class="grid">
      <ChartCard
        v-for="card in CHART_CARDS"
        :key="card.key"
        :title="card.title"
        :hint="card.hint"
        :figure="figures[card.key]"
      />
    </div>
  </div>
</template>
