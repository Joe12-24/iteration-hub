<template>
  <div v-loading="loading">
    <el-page-header @back="router.back()" content="研判详情" />

    <el-card v-if="item" style="margin-top: 16px">
      <template #header>会话内容</template>
      <p><strong>提问：</strong>{{ item.ask_content }}</p>
      <p><strong>回答：</strong>{{ item.answer_content || '—' }}</p>
      <p><strong>点踩原因：</strong>{{ item.diss_reason || '—' }}</p>
    </el-card>

    <el-card style="margin-top: 16px">
      <template #header>研判分类</template>
      <el-form :model="form" label-width="100px">
        <el-form-item label="根因标签" required>
          <el-select v-model="form.label" placeholder="选择五类标签之一" style="width: 100%">
            <el-option label="意图路由错误 → 流转CKP" value="intent_routing_error" />
            <el-option label="知识库素材缺失 → 流转业务" value="kb_missing" />
            <el-option label="现有词条不准/过时 → 自处理" value="kb_outdated" />
            <el-option label="Prompt策略问题 → 自处理" value="prompt_issue" />
            <el-option label="待业务核验待定 → 流转业务" value="pending_business" />
          </el-select>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.note" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="submitting" @click="submit">提交研判并分派</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import http from '@/api/http'

const route = useRoute()
const router = useRouter()
const loading = ref(false)
const submitting = ref(false)
const item = ref<Record<string, string> | null>(null)
const form = reactive({ label: '', note: '' })

async function load() {
  loading.value = true
  try {
    const { data } = await http.get(`/feedback/${route.params.id}`)
    item.value = data
  } finally {
    loading.value = false
  }
}

async function submit() {
  if (!form.label) {
    ElMessage.warning('请选择根因标签')
    return
  }
  submitting.value = true
  try {
    const { data } = await http.post('/triage', {
      feedback_item_id: route.params.id,
      label: form.label,
      note: form.note,
    })
    ElMessage.success(data.message)
    router.push('/feedback')
  } finally {
    submitting.value = false
  }
}

onMounted(load)
</script>
