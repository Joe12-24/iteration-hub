<template>
  <div class="dashboard">
    <div class="toolbar">
      <div>
        <h2>迭代看板</h2>
        <p class="hint">Badcase 多维度统计 · 支持表格 / 柱状 / 饼图 / 折线切换 · 可导出</p>
      </div>
      <el-dropdown @command="onExport">
        <el-button type="primary">
          导出 <el-icon class="el-icon--right"><ArrowDown /></el-icon>
        </el-button>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item command="xlsx">Excel (.xlsx)</el-dropdown-item>
            <el-dropdown-item command="csv">CSV (.csv)</el-dropdown-item>
            <el-dropdown-item command="json">JSON (.json)</el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </div>

    <el-row v-if="analytics" :gutter="12" class="summary">
      <el-col :span="4"><el-statistic title="Badcase 总量" :value="analytics.summary.total" /></el-col>
      <el-col :span="4"><el-statistic title="在途" :value="analytics.summary.open" /></el-col>
      <el-col :span="4"><el-statistic title="已关闭" :value="analytics.summary.closed" /></el-col>
      <el-col :span="4"><el-statistic title="点踩" :value="analytics.summary.diss_count" /></el-col>
      <el-col :span="4"><el-statistic title="显示订阅" :value="analytics.summary.subscribe_count" /></el-col>
      <el-col :span="4"><el-statistic title="待跑批" :value="analytics.summary.pending_batch" /></el-col>
    </el-row>

    <el-row v-if="analytics" :gutter="12" class="summary sub">
      <el-col :span="8"><el-statistic title="本周关闭" :value="analytics.summary.closed_this_week" /></el-col>
      <el-col :span="8"><el-statistic title="本月关闭" :value="analytics.summary.closed_this_month" /></el-col>
      <el-col :span="8">
        <el-statistic
          title="关闭率"
          :value="analytics.summary.total ? Math.round((analytics.summary.closed / analytics.summary.total) * 100) : 0"
          suffix="%"
        />
      </el-col>
    </el-row>

    <el-card shadow="never" v-loading="loading" style="margin-top: 16px">
      <div class="controls">
        <el-select v-model="dimension" style="width: 200px" @change="load">
          <el-option
            v-for="d in analytics?.available_dimensions ?? []"
            :key="d.key"
            :label="d.label"
            :value="d.key"
          />
        </el-select>

        <el-radio-group v-model="viewMode">
          <el-radio-button value="table">表格</el-radio-button>
          <el-radio-button value="bar">柱状图</el-radio-button>
          <el-radio-button value="pie">饼图</el-radio-button>
          <el-radio-button value="line" :disabled="!supportsLine">折线图</el-radio-button>
        </el-radio-group>
      </div>

      <h3 class="dim-title">{{ analytics?.dimension_label }}（{{ analytics?.slices.length ?? 0 }} 项）</h3>

      <el-table
        v-if="viewMode === 'table'"
        :data="analytics?.slices ?? []"
        stripe
        style="margin-top: 12px"
      >
        <el-table-column prop="label" label="分类" min-width="200" />
        <el-table-column prop="count" label="数量" width="100" sortable />
        <el-table-column label="占比" width="200">
          <template #default="{ row }">
            <el-progress :percentage="row.percentage" :stroke-width="14" :text-inside="true" />
          </template>
        </el-table-column>
      </el-table>

      <DashboardChart
        v-else
        :slices="analytics?.slices ?? []"
        :chart-type="viewMode as 'bar' | 'pie' | 'line'"
        :title="analytics?.dimension_label"
      />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { ArrowDown } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import * as XLSX from 'xlsx'
import DashboardChart from '@/components/DashboardChart.vue'
import {
  fetchDashboardAnalytics,
  fetchDashboardExportCsv,
  fetchDashboardExportJson,
  type DashboardAnalytics,
} from '@/api/dashboard'

const loading = ref(false)
const dimension = ref('status')
const viewMode = ref<'table' | 'bar' | 'pie' | 'line'>('bar')
const analytics = ref<DashboardAnalytics | null>(null)

const supportsLine = computed(() => {
  const dim = analytics.value?.available_dimensions.find((d) => d.key === dimension.value)
  return dim?.chart_types.includes('line') ?? false
})

watch(dimension, () => {
  if (viewMode.value === 'line' && !supportsLine.value) {
    viewMode.value = 'bar'
  }
})

async function load() {
  loading.value = true
  try {
    analytics.value = await fetchDashboardAnalytics(dimension.value)
  } finally {
    loading.value = false
  }
}

function downloadBlob(blob: Blob, filename: string) {
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  a.click()
  URL.revokeObjectURL(url)
}

async function exportXlsx() {
  if (!analytics.value) return
  const wb = XLSX.utils.book_new()

  const summaryRows = [
    ['指标', '数值'],
    ['总量', analytics.value.summary.total],
    ['在途', analytics.value.summary.open],
    ['已关闭', analytics.value.summary.closed],
    ['点踩', analytics.value.summary.diss_count],
    ['显示订阅', analytics.value.summary.subscribe_count],
    ['本周关闭', analytics.value.summary.closed_this_week],
    ['本月关闭', analytics.value.summary.closed_this_month],
  ]
  XLSX.utils.book_append_sheet(wb, XLSX.utils.aoa_to_sheet(summaryRows), '汇总')

  for (const dim of analytics.value.available_dimensions) {
    const data = await fetchDashboardAnalytics(dim.key)
    const rows = [['分类', '数量', '占比%'], ...data.slices.map((s) => [s.label, s.count, s.percentage])]
    const sheetName = dim.label.slice(0, 31)
    XLSX.utils.book_append_sheet(wb, XLSX.utils.aoa_to_sheet(rows), sheetName)
  }

  XLSX.writeFile(wb, `badcase-dashboard-${Date.now()}.xlsx`)
  ElMessage.success('Excel 已导出')
}

async function onExport(cmd: string) {
  try {
    if (cmd === 'xlsx') {
      await exportXlsx()
      return
    }
    if (cmd === 'csv') {
      const blob = await fetchDashboardExportCsv()
      downloadBlob(blob, `badcase-dashboard-${Date.now()}.csv`)
    } else {
      const blob = await fetchDashboardExportJson()
      downloadBlob(blob, `badcase-dashboard-${Date.now()}.json`)
    }
    ElMessage.success('导出成功')
  } catch {
    ElMessage.error('导出失败')
  }
}

onMounted(load)
</script>

<style scoped>
.dashboard .toolbar {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}
.dashboard h2 { margin: 0; }
.hint { margin: 4px 0 0; color: #909399; font-size: 13px; }
.summary { margin-top: 8px; }
.summary.sub { margin-top: 8px; }
.controls {
  display: flex;
  gap: 16px;
  align-items: center;
  flex-wrap: wrap;
}
.dim-title {
  margin: 16px 0 0;
  font-size: 15px;
  font-weight: 600;
}
</style>
