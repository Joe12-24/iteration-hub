<template>
  <div>
    <h2>我的待办</h2>
    <el-empty v-if="!orders.length" description="暂无待办工单（P2 实现工单流转后展示）" />
    <el-table v-else :data="orders" stripe>
      <el-table-column prop="type" label="类型" />
      <el-table-column prop="status" label="状态" />
      <el-table-column prop="due_at" label="截止时间" />
      <el-table-column prop="ask_content" label="关联问题" show-overflow-tooltip />
    </el-table>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import http from '@/api/http'

const orders = ref<unknown[]>([])

onMounted(async () => {
  const { data } = await http.get('/work-orders/mine')
  orders.value = data
})
</script>
