<template>
  <div>
    <div class="toolbar">
      <h2>负面反馈研判</h2>
      <el-button type="primary" :loading="syncing" @click="syncData">同步 PGSQL 数据</el-button>
    </div>

    <el-table :data="items" v-loading="loading" stripe>
      <el-table-column prop="diss_time" label="点踩时间" width="180" />
      <el-table-column prop="ask_content" label="提问" show-overflow-tooltip />
      <el-table-column prop="diss_reason" label="点踩原因" width="200" show-overflow-tooltip />
      <el-table-column prop="triage_status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.triage_status === 'pending' ? 'warning' : 'success'">
            {{ row.triage_status === 'pending' ? '待研判' : '已研判' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="120">
        <template #default="{ row }">
          <el-button link type="primary" @click="router.push(`/feedback/${row.id}`)">研判</el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import http from '@/api/http'

interface FeedbackItem {
  id: string
  ask_content: string
  diss_reason: string
  diss_time: string
  triage_status: string
}

const router = useRouter()
const items = ref<FeedbackItem[]>([])
const loading = ref(false)
const syncing = ref(false)

async function load() {
  loading.value = true
  try {
    const { data } = await http.get('/feedback')
    items.value = data.items
  } finally {
    loading.value = false
  }
}

async function syncData() {
  syncing.value = true
  try {
    const { data } = await http.post('/feedback/sync')
    ElMessage.success(data.message)
    await load()
  } finally {
    syncing.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}
</style>
