<template>
  <div class="alloc-chart">
    <v-chart class="chart" :option="option" autoresize />
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { PieChart } from 'echarts/charts'
import { TooltipComponent, LegendComponent } from 'echarts/components'
import VChart from 'vue-echarts'

use([CanvasRenderer, PieChart, TooltipComponent, LegendComponent])

const props = defineProps({
  slices: { type: Array, default: () => [] },
})

const option = computed(() => ({
  tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
  legend: { bottom: 0, textStyle: { color: '#a1a1aa', fontSize: 11 } },
  series: [{
    type: 'pie',
    radius: ['42%', '68%'],
    center: ['50%', '45%'],
    label: { color: '#e8e8ed', fontSize: 11 },
    data: props.slices.map((s) => ({ name: s.label, value: s.value })),
  }],
}))
</script>

<style scoped>
.chart {
  height: 260px;
  width: 100%;
}
</style>
