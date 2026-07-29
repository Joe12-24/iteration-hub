<template>
  <div>
    <h2>迭代看板</h2>
    <el-row :gutter="16">
      <el-col :span="6">
        <el-statistic title="待研判" :value="stats.pending_triage" />
      </el-col>
      <el-col :span="6">
        <el-statistic title="进行中工单" :value="stats.open_work_orders" />
      </el-col>
      <el-col :span="6">
        <el-statistic title="逾期工单" :value="stats.overdue_work_orders" />
      </el-col>
      <el-col :span="6">
        <el-statistic title="本周点踩" :value="stats.this_week_diss_count" />
      </el-col>
    </el-row>
    <el-alert
      style="margin-top: 24px"
      title="P1 起：同步 PGSQL 点踩数据后，此处展示实时统计"
      type="info"
      :closable="false"
    />
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive } from 'vue'
import http from '@/api/http'

const stats = reactive({
  pending_triage: 0,
  open_work_orders: 0,
  overdue_work_orders: 0,
  this_week_diss_count: 0,
})

onMounted(async () => {
  const { data } = await http.get('/dashboard/stats')
  Object.assign(stats, data)
})
</script>
