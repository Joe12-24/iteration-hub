<template>
  <div ref="chartRef" class="chart-box" />
</template>

<script setup lang="ts">
import * as echarts from 'echarts'
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import type { DimensionSlice } from '@/api/dashboard'

const props = defineProps<{
  slices: DimensionSlice[]
  chartType: 'bar' | 'pie' | 'line'
  title?: string
}>()

const chartRef = ref<HTMLDivElement>()
let chart: echarts.ECharts | null = null

function render() {
  if (!chartRef.value) return
  if (!chart) chart = echarts.init(chartRef.value)

  const labels = props.slices.map((s) => s.label)
  const values = props.slices.map((s) => s.count)

  if (props.chartType === 'pie') {
    chart.setOption({
      title: { text: props.title, left: 'center', textStyle: { fontSize: 14 } },
      tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
      legend: { type: 'scroll', bottom: 0 },
      series: [
        {
          type: 'pie',
          radius: ['35%', '65%'],
          data: props.slices.map((s) => ({ name: s.label, value: s.count })),
          label: { formatter: '{b}\n{d}%' },
        },
      ],
    })
    return
  }

  chart.setOption({
    title: { text: props.title, left: 'center', textStyle: { fontSize: 14 } },
    tooltip: { trigger: 'axis' },
    grid: { left: 48, right: 24, bottom: 60, top: 48 },
    xAxis: {
      type: 'category',
      data: labels,
      axisLabel: { rotate: labels.length > 6 ? 30 : 0, interval: 0 },
    },
    yAxis: { type: 'value', minInterval: 1 },
    series: [
      {
        type: props.chartType === 'line' ? 'line' : 'bar',
        data: values,
        smooth: true,
        itemStyle: { color: '#409EFF' },
        areaStyle: props.chartType === 'line' ? { opacity: 0.15 } : undefined,
      },
    ],
  })
}

function onResize() {
  chart?.resize()
}

onMounted(() => {
  render()
  window.addEventListener('resize', onResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', onResize)
  chart?.dispose()
})

watch(() => [props.slices, props.chartType, props.title], render, { deep: true })
</script>

<style scoped>
.chart-box {
  width: 100%;
  height: 380px;
}
</style>
