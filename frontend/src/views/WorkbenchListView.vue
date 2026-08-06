<template>
  <div>
    <div class="toolbar">
      <div>
        <h2>Badcase 工作台</h2>
        <p class="hint">支持本地保存、流转分派、流转记录（SQLite）</p>
      </div>
      <div class="actions">
        <el-button :loading="importing" type="primary" @click="onImport(false)">从 1.xlsx 导入</el-button>
        <el-button :loading="importing" @click="onImport(true)">全量覆盖导入</el-button>
      </div>
    </div>

    <el-row :gutter="12" class="stats" v-if="stats">
      <el-col :span="6"><el-statistic title="总量" :value="stats.total" /></el-col>
      <el-col :span="6"><el-statistic title="在途" :value="stats.open" /></el-col>
      <el-col :span="6"><el-statistic title="已关闭" :value="stats.closed" /></el-col>
      <el-col :span="6"><el-statistic title="待跑批" :value="stats.by_status.pending_batch ?? 0" /></el-col>
    </el-row>

    <el-card shadow="never" style="margin-top: 16px">
      <div class="filters">
        <el-input v-model="keyword" clearable placeholder="搜索对话内容 / 点踩原因" style="width: 280px" @keyup.enter="load" />
        <el-select v-model="status" clearable placeholder="状态" style="width: 180px">
          <el-option v-for="(label, key) in meta?.statuses ?? {}" :key="key" :label="label" :value="key" />
        </el-select>
        <el-select v-model="assignee" clearable placeholder="负责人" style="width: 160px">
          <el-option v-for="(label, key) in meta?.assignees ?? {}" :key="key" :label="label" :value="key" />
        </el-select>
        <el-button @click="load">查询</el-button>
      </div>

      <el-table :data="items" v-loading="loading" stripe style="margin-top: 12px" @row-click="goDetail">
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column label="来源" width="80">
          <template #default="{ row }">{{ row.source_type === 'diss' ? '点踩' : '订阅' }}</template>
        </el-table-column>
        <el-table-column label="状态" width="150">
          <template #default="{ row }">
            <el-tag size="small">{{ meta?.statuses[row.status] ?? row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="负责人" width="120">
          <template #default="{ row }">{{ meta?.assignees[row.assignee] ?? row.assignee }}</template>
        </el-table-column>
        <el-table-column prop="domain" label="Domain" width="100" />
        <el-table-column prop="ask_content" label="对话内容" show-overflow-tooltip />
        <el-table-column prop="diss_reason" label="点踩原因" width="140" show-overflow-tooltip />
        <el-table-column label="操作" width="90" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click.stop="goDetail(row)">处理</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pager">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :total="total"
          layout="total, prev, pager, next"
          @current-change="load"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { fetchCases, fetchWorkbenchMeta, fetchWorkbenchStats, importWorkbenchCases } from '@/api/workbench'
import type { CaseItem, WorkbenchMeta, WorkbenchStats } from '@/types/workbench'

const router = useRouter()
const loading = ref(false)
const importing = ref(false)
const items = ref<CaseItem[]>([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)
const keyword = ref('')
const status = ref<string>()
const assignee = ref<string>()
const meta = ref<WorkbenchMeta | null>(null)
const stats = ref<WorkbenchStats | null>(null)

async function loadMeta() {
  meta.value = await fetchWorkbenchMeta()
  stats.value = await fetchWorkbenchStats()
}

async function load() {
  loading.value = true
  try {
    const data = await fetchCases({
      page: page.value,
      page_size: pageSize.value,
      keyword: keyword.value || undefined,
      status: status.value,
      assignee: assignee.value,
    })
    items.value = data.items
    total.value = data.total
    stats.value = await fetchWorkbenchStats()
  } finally {
    loading.value = false
  }
}

async function onImport(replace: boolean) {
  importing.value = true
  try {
    const data = await importWorkbenchCases(replace)
    ElMessage.success(`导入 ${data.imported} 条，跳过 ${data.skipped} 条（${data.source}）`)
    await load()
  } catch {
    ElMessage.error('导入失败，请确认项目根目录有 1.xlsx')
  } finally {
    importing.value = false
  }
}

function goDetail(row: CaseItem) {
  router.push(`/workbench/${row.id}`)
}

watch([status, assignee], () => {
  page.value = 1
  load()
})

onMounted(async () => {
  await loadMeta()
  await load()
})
</script>

<style scoped>
.toolbar { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 12px; }
.toolbar h2 { margin: 0; }
.hint { margin: 4px 0 0; color: #909399; font-size: 13px; }
.actions { display: flex; gap: 8px; }
.filters { display: flex; gap: 8px; flex-wrap: wrap; }
.pager { display: flex; justify-content: flex-end; margin-top: 16px; }
.stats { margin-top: 8px; }
</style>
