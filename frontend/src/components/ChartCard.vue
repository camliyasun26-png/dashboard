<script setup>
import { nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import Plotly from 'plotly.js-dist-min'

const props = defineProps({
  title: { type: String, required: true },
  hint: { type: String, default: '' },
  figure: { type: Object, default: null }
})

const host = ref(null)
const isFull = ref(false)
const PLOT_CONFIG = { displayModeBar: false, responsive: true }

function draw() {
  if (!host.value || !props.figure) return
  Plotly.react(host.value, props.figure.data, props.figure.layout, PLOT_CONFIG)
}

function toggleFullscreen() {
  isFull.value = !isFull.value
  // 全屏 / 还原后画布尺寸变了，让 Plotly 重新测量
  nextTick(() => window.setTimeout(() => {
    if (host.value) Plotly.Plots.resize(host.value)
  }, 120))
}

function handleWindowResize() {
  if (host.value) Plotly.Plots.resize(host.value)
}

watch(() => props.figure, draw, { deep: false })
onMounted(() => {
  draw()
  window.addEventListener('resize', handleWindowResize)
})
onBeforeUnmount(() => {
  window.removeEventListener('resize', handleWindowResize)
  if (host.value) Plotly.purge(host.value)
})

defineExpose({ isFull })
</script>

<template>
  <div class="card" :class="{ 'is-full': isFull }">
    <div class="card-head">
      <span class="card-title">{{ title }}</span>
      <span class="card-hint">{{ hint }}</span>
      <button class="fs-btn" :title="isFull ? '还原' : '全屏'" @click="toggleFullscreen">
        {{ isFull ? '✕' : '⛶' }}
      </button>
    </div>
    <div ref="host" class="card-body"></div>
  </div>
</template>
