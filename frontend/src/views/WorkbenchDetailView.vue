<template>
  <div v-loading="loading">
    <el-page-header @back="router.back()" content="Case 处理" />

    <el-row :gutter="16" v-if="detail" style="margin-top: 16px">
      <el-col :span="14">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>Case #{{ detail.id }} · {{ detail.external_key }}</span>
              <el-button type="primary" :loading="saving" @click="onSave">保存编辑</el-button>
            </div>
          </template>

          <el-descriptions :column="2" border size="small" style="margin-bottom: 16px">
            <el-descriptions-item label="来源">{{ detail.source_type === 'diss' ? '点踩' : '订阅' }}</el-descriptions-item>
            <el-descriptions-item label="Domain">{{ detail.domain || '—' }}</el-descriptions-item>
            <el-descriptions-item label="状态">{{ meta?.statuses[detail.status] ?? detail.status }}</el-descriptions-item>
            <el-descriptions-item label="负责人">{{ meta?.assignees[detail.assignee] ?? detail.assignee }}</el-descriptions-item>
            <el-descriptions-item label="根因">{{ detail.root_cause ? (meta?.root_causes[detail.root_cause] ?? detail.root_cause) : '—' }}</el-descriptions-item>
            <el-descriptions-item label="会话">
              <el-link v-if="detail.chat_link" :href="detail.chat_link" target="_blank" type="primary">打开</el-link>
              <span v-else>—</span>
            </el-descriptions-item>
          </el-descriptions>

          <el-form :model="form" label-width="110px">
            <el-form-item label="根因类型">
              <el-select v-model="form.root_cause" clearable style="width: 100%">
                <el-option v-for="(label, key) in meta?.root_causes ?? {}" :key="key" :label="label" :value="key" />
              </el-select>
            </el-form-item>
            <el-form-item label="Domain">
              <el-select v-model="form.domain" clearable filterable allow-create style="width: 100%">
                <el-option v-for="d in meta?.domains ?? []" :key="d" :label="d" :value="d" />
              </el-select>
            </el-form-item>
            <el-form-item label="对话内容">
              <el-input v-model="form.ask_content" type="textarea" :rows="2" />
            </el-form-item>
            <el-form-item label="回答内容">
              <el-input v-model="form.answer_content" type="textarea" :rows="4" />
            </el-form-item>
            <el-form-item label="点踩原因">
              <el-input v-model="form.diss_reason" type="textarea" :rows="2" />
            </el-form-item>
            <el-form-item label="初步分析">
              <el-input v-model="form.analysis_result" type="textarea" :rows="2" />
            </el-form-item>
            <el-form-item label="业务分析">
              <el-input v-model="form.owner_note" type="textarea" :rows="2" />
            </el-form-item>
            <el-form-item label="FAQ 草稿">
              <el-input v-model="form.faq_draft" type="textarea" :rows="4" placeholder="Owner 在此补充 FAQ" />
            </el-form-item>
            <el-form-item label="修复结果">
              <el-input v-model="form.fix_result" type="textarea" :rows="2" />
            </el-form-item>
            <el-form-item label="流转备注">
              <el-input v-model="form.workflow_note" type="textarea" :rows="2" />
            </el-form-item>
          </el-form>

          <div v-if="detail.raw_json">
            <el-button link type="primary" @click="jsonVisible = true">查看对话 JSON</el-button>
          </div>
        </el-card>
      </el-col>

      <el-col :span="10">
        <el-card>
          <template #header>流转操作</template>
          <el-form label-width="80px">
            <el-form-item label="操作">
              <el-select v-model="transitionAction" placeholder="选择流转动作" style="width: 100%">
                <el-option
                  v-for="action in detail.available_actions"
                  :key="action"
                  :label="ACTION_LABELS[action] ?? action"
                  :value="action"
                />
              </el-select>
            </el-form-item>
            <el-form-item label="备注">
              <el-input v-model="transitionNote" type="textarea" :rows="3" placeholder="流转说明" />
            </el-form-item>
            <el-button
              type="primary"
              :disabled="!transitionAction"
              :loading="transitioning"
              style="width: 100%"
              @click="onTransition"
            >
              确认流转
            </el-button>
          </el-form>
        </el-card>

        <el-card style="margin-top: 16px">
          <template #header>流转记录</template>
          <el-timeline>
            <el-timeline-item
              v-for="item in detail.transitions"
              :key="item.id"
              :timestamp="formatTime(item.created_at)"
              placement="top"
            >
              <p><strong>{{ item.operator }}</strong> · {{ item.action }}</p>
              <p>{{ meta?.statuses[item.from_status] || '—' }} → {{ meta?.statuses[item.to_status] || item.to_status }}</p>
              <p v-if="item.to_assignee">负责人 → {{ meta?.assignees[item.to_assignee] ?? item.to_assignee }}</p>
              <p v-if="item.note" class="note">{{ item.note }}</p>
            </el-timeline-item>
          </el-timeline>
        </el-card>
      </el-col>
    </el-row>

    <JsonViewerDialog v-model="jsonVisible" title="对话json" :raw="detail?.raw_json ?? ''" />
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import JsonViewerDialog from '@/components/JsonViewerDialog.vue'
import { fetchCaseDetail, fetchWorkbenchMeta, saveCase, transitionCase } from '@/api/workbench'
import { useAuthStore } from '@/stores/auth'
import { ACTION_LABELS, type CaseDetail, type WorkbenchMeta } from '@/types/workbench'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const loading = ref(false)
const saving = ref(false)
const transitioning = ref(false)
const jsonVisible = ref(false)
const detail = ref<CaseDetail | null>(null)
const meta = ref<WorkbenchMeta | null>(null)
const transitionAction = ref('')
const transitionNote = ref('')

const form = reactive({
  domain: '',
  root_cause: '',
  ask_content: '',
  answer_content: '',
  diss_reason: '',
  analysis_result: '',
  owner_note: '',
  faq_draft: '',
  fix_result: '',
  workflow_note: '',
})

function fillForm(data: CaseDetail) {
  form.domain = data.domain ?? ''
  form.root_cause = data.root_cause ?? ''
  form.ask_content = data.ask_content ?? ''
  form.answer_content = data.answer_content ?? ''
  form.diss_reason = data.diss_reason ?? ''
  form.analysis_result = data.analysis_result ?? ''
  form.owner_note = data.owner_note ?? ''
  form.faq_draft = data.faq_draft ?? ''
  form.fix_result = data.fix_result ?? ''
  form.workflow_note = data.workflow_note ?? ''
}

async function load() {
  loading.value = true
  try {
    const id = Number(route.params.id)
    detail.value = await fetchCaseDetail(id)
    fillForm(detail.value)
    transitionAction.value = detail.value.available_actions[0] ?? ''
  } finally {
    loading.value = false
  }
}

async function onSave() {
  if (!detail.value) return
  saving.value = true
  try {
    await saveCase(detail.value.id, { ...form })
    ElMessage.success('已保存到本地 SQLite')
    await load()
  } finally {
    saving.value = false
  }
}

async function onTransition() {
  if (!detail.value || !transitionAction.value) return
  transitioning.value = true
  try {
    detail.value = await transitionCase(detail.value.id, {
      action: transitionAction.value,
      operator: auth.username ?? 'admin',
      note: transitionNote.value || undefined,
      domain: form.domain || undefined,
      root_cause: form.root_cause || undefined,
      batch_passed: transitionAction.value === 'to_acceptance' ? true : undefined,
    })
    fillForm(detail.value)
    transitionAction.value = detail.value.available_actions[0] ?? ''
    transitionNote.value = ''
    ElMessage.success('流转成功')
  } catch (e: unknown) {
    const err = e as { response?: { data?: { detail?: string } } }
    ElMessage.error(err.response?.data?.detail ?? '流转失败')
  } finally {
    transitioning.value = false
  }
}

function formatTime(value: string) {
  return new Date(value).toLocaleString()
}

onMounted(async () => {
  meta.value = await fetchWorkbenchMeta()
  await load()
})
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.note { color: #606266; font-size: 13px; margin: 4px 0 0; }
</style>
