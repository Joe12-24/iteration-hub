<template>
  <div>
    <div class="toolbar">
      <div>
        <h2>我的待办</h2>
        <p class="hint">
          当前账号：<strong>{{ auth.displayName }}</strong>（{{ auth.username }}）
          · 负责人标识：{{ auth.assignees.join(', ') || '—' }}
        </p>
      </div>
    </div>

    <el-tabs v-model="scope" @tab-change="onTabChange">
      <el-tab-pane label="待办" name="pending">
        <template #label>
          待办
          <el-badge v-if="counts.pending" :value="counts.pending" class="tab-badge" />
        </template>
      </el-tab-pane>
      <el-tab-pane label="已完成" name="done">
        <template #label>
          已完成
          <el-badge v-if="counts.done" :value="counts.done" type="success" class="tab-badge" />
        </template>
      </el-tab-pane>
      <el-tab-pane label="我经手的" name="handled">
        <template #label>
          我经手的
          <el-badge v-if="counts.handled" :value="counts.handled" type="info" class="tab-badge" />
        </template>
      </el-tab-pane>
    </el-tabs>

    <p class="scope-desc">{{ scopeDescription }}</p>

    <el-card shadow="never">
      <div class="filters">
        <el-input
          v-model="keyword"
          clearable
          placeholder="搜索对话内容 / 点踩原因"
          style="width: 260px"
          @keyup.enter="load"
        />
        <el-select v-model="sourceType" clearable placeholder="来源类型" style="width: 120px">
          <el-option label="点踩" value="diss" />
          <el-option label="订阅" value="subscribe" />
        </el-select>
        <el-select v-model="rootCause" clearable placeholder="根因类型" style="width: 140px">
          <el-option v-for="(label, key) in meta?.root_causes ?? {}" :key="key" :label="label" :value="key" />
        </el-select>
        <el-select v-if="scope !== 'pending'" v-model="status" clearable placeholder="状态" style="width: 160px">
          <el-option v-for="(label, key) in meta?.statuses ?? {}" :key="key" :label="label" :value="key" />
        </el-select>
        <el-button type="primary" @click="load">查询</el-button>
      </div>

      <el-table :data="items" v-loading="loading" stripe style="margin-top: 12px" @row-click="goDetail">
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column label="来源" width="80">
          <template #default="{ row }">{{ row.source_type === 'diss' ? '点踩' : '订阅' }}</template>
        </el-table-column>
        <el-table-column label="状态" width="150">
          <template #default="{ row }">
            <el-tag size="small" :type="row.status === 'closed' ? 'success' : 'warning'">
              {{ meta?.statuses[row.status] ?? row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="根因" width="100">
          <template #default="{ row }">
            {{ row.root_cause ? (meta?.root_causes[row.root_cause] ?? row.root_cause) : '—' }}
          </template>
        </el-table-column>
        <el-table-column prop="domain" label="Domain" width="100" />
        <el-table-column prop="ask_content" label="对话内容" show-overflow-tooltip />
        <el-table-column prop="updated_at" label="更新时间" width="170">
          <template #default="{ row }">{{ formatTime(row.updated_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="90" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click.stop="goDetail(row)">
              {{ row.status === 'closed' ? '追溯' : '处理' }}
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-empty v-if="!loading && !items.length" :description="emptyText" />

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
import { computed, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { fetchMyCases, fetchWorkbenchMeta } from '@/api/workbench'
import { useAuthStore } from '@/stores/auth'
import type { CaseItem, WorkbenchMeta } from '@/types/workbench'

type Scope = 'pending' | 'done' | 'handled'

const router = useRouter()
const auth = useAuthStore()

const scope = ref<Scope>('pending')
const loading = ref(false)
const items = ref<CaseItem[]>([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)
const keyword = ref('')
const sourceType = ref<string>()
const rootCause = ref<string>()
const status = ref<string>()
const meta = ref<WorkbenchMeta | null>(null)
const counts = ref({ pending: 0, done: 0, handled: 0 })

const scopeDescription = computed(() => ({
  pending: '仅显示当前流转到您名下的 open case（未关闭）。',
  done: '已关闭且与您相关：关单时在您名下，或您曾参与处理。',
  handled: '您经手过的全部 case（含已转派给他人），便于完整追溯。',
}[scope.value]))

const emptyText = computed(() => ({
  pending: '暂无待办，case 流转到您名下后会出现在这里',
  done: '暂无已完成记录',
  handled: '暂无经手记录',
}[scope.value]))

async function loadCounts() {
  const [pending, done, handled] = await Promise.all([
    fetchMyCases({ scope: 'pending', page: 1, page_size: 1 }),
    fetchMyCases({ scope: 'done', page: 1, page_size: 1 }),
    fetchMyCases({ scope: 'handled', page: 1, page_size: 1 }),
  ])
  counts.value = {
    pending: pending.total,
    done: done.total,
    handled: handled.total,
  }
}

async function load() {
  loading.value = true
  try {
    const data = await fetchMyCases({
      scope: scope.value,
      page: page.value,
      page_size: pageSize.value,
      keyword: keyword.value || undefined,
      source_type: sourceType.value,
      root_cause: rootCause.value,
      status: status.value,
    })
    items.value = data.items
    total.value = data.total
    counts.value[scope.value] = data.total
  } finally {
    loading.value = false
  }
}

function onTabChange() {
  page.value = 1
  status.value = undefined
  load()
}

function goDetail(row: CaseItem) {
  router.push(`/workbench/${row.id}`)
}

function formatTime(value: string) {
  return new Date(value).toLocaleString()
}

watch([sourceType, rootCause, status], () => {
  page.value = 1
  load()
})

onMounted(async () => {
  meta.value = await fetchWorkbenchMeta()
  await loadCounts()
  await load()
})
</script>

<style scoped>
.toolbar { margin-bottom: 8px; }
.toolbar h2 { margin: 0; }
.hint { margin: 4px 0 0; color: #909399; font-size: 13px; }
.scope-desc { color: #606266; font-size: 13px; margin: 8px 0 12px; }
.filters { display: flex; gap: 8px; flex-wrap: wrap; }
.pager { display: flex; justify-content: flex-end; margin-top: 16px; }
.tab-badge { margin-left: 6px; }
</style>
