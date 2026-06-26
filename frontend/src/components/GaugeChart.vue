<template>
  <div class="gauge-wrap">
    <v-chart class="gauge-chart" :option="option" autoresize />
    <div class="gauge-meta">
      <span class="gauge-label">{{ label }}</span>
      <span :class="['gauge-level', `level-${level}`]">{{ levelText }}</span>
    </div>
    <p class="gauge-desc">{{ description }}</p>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { GaugeChart } from 'echarts/charts'
import VChart from 'vue-echarts'
import { useI18n } from '../i18n'

use([CanvasRenderer, GaugeChart])

const props = defineProps({
  label: String,
  value: { type: Number, default: 50 },
  max: { type: Number, default: 100 },
  unit: { type: String, default: '' },
  level: { type: String, default: 'medium' },
  description: { type: String, default: '' },
  colorStops: {
    type: Array,
    default: () => [
      [0.2, '#10b981'],
      [0.5, '#f59e0b'],
      [0.8, '#fb923c'],
      [1, '#ef4444'],
    ],
  },
})

const { t } = useI18n()

const levelText = computed(() => t(`levels.${props.level}`) || props.level)

const option = computed(() => ({
  series: [{
    type: 'gauge',
    startAngle: 200,
    endAngle: -20,
    min: 0,
    max: props.max,
    splitNumber: 5,
    radius: '90%',
    center: ['50%', '58%'],
    axisLine: {
      lineStyle: {
        width: 14,
        color: props.colorStops,
      },
    },
    pointer: {
      itemStyle: { color: '#e8e8ed' },
      width: 4,
    },
    axisTick: { show: false },
    splitLine: { show: false },
    axisLabel: { show: false },
    detail: {
      valueAnimation: true,
      formatter: `{value}${props.unit}`,
      color: '#e8e8ed',
      fontSize: 22,
      fontFamily: 'JetBrains Mono',
      offsetCenter: [0, '20%'],
    },
    data: [{ value: props.value }],
  }],
}))
</script>

<style scoped>
.gauge-wrap {
  text-align: center;
  padding: 8px;
}

.gauge-chart {
  height: 200px;
  width: 100%;
}

.gauge-meta {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 10px;
  margin-top: -8px;
}

.gauge-label {
  font-weight: 600;
  font-size: 15px;
}

.gauge-level {
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 999px;
  background: var(--bg-elevated);
}

.gauge-desc {
  font-size: 12px;
  color: var(--text-secondary);
  margin-top: 10px;
  line-height: 1.5;
  min-height: 36px;
}
</style>
