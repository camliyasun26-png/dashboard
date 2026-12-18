<script setup>
defineProps({
  label: { type: String, required: true },
  value: { type: String, default: '—' },
  hint: { type: String, default: '' },
  accent: { type: String, default: '#18C8FF' }
})
</script>

<template>
  <div class="kpi-card">
    <div class="kpi-bar" :style="{ background: accent }"></div>
    <div class="kpi-label">{{ label }}</div>
    <div class="kpi-value">{{ value }}</div>
    <div class="kpi-sub">{{ hint }}</div>
  </div>
</template>
