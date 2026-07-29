<template>
  <el-dialog
    v-model="visible"
    :title="title"
    width="720px"
    destroy-on-close
    class="json-viewer-dialog"
    @closed="onClosed"
  >
    <div class="toolbar">
      <el-tag size="small" type="info">{{ jsonType }}</el-tag>
      <el-button size="small" @click="copyJson">复制</el-button>
    </div>
    <el-scrollbar max-height="60vh">
      <pre class="json-block">{{ formatted }}</pre>
    </el-scrollbar>
  </el-dialog>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'

const props = defineProps<{
  modelValue: boolean
  title?: string
  raw: string
}>()

const emit = defineEmits<{ 'update:modelValue': [value: boolean] }>()

const visible = ref(props.modelValue)

watch(
  () => props.modelValue,
  (value) => {
    visible.value = value
  },
)

watch(visible, (value) => emit('update:modelValue', value))

const parsed = computed(() => {
  try {
    return JSON.parse(props.raw.trim())
  } catch {
    return props.raw
  }
})

const formatted = computed(() => {
  if (typeof parsed.value === 'string') return parsed.value
  return JSON.stringify(parsed.value, null, 2)
})

const jsonType = computed(() => {
  if (Array.isArray(parsed.value)) return 'Array'
  if (parsed.value && typeof parsed.value === 'object') return 'Object'
  return 'Text'
})

function onClosed() {
  emit('update:modelValue', false)
}

async function copyJson() {
  await navigator.clipboard.writeText(formatted.value)
  ElMessage.success('已复制到剪贴板')
}
</script>

<style scoped>
.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.json-block {
  margin: 0;
  padding: 16px;
  background: #1e1e1e;
  color: #d4d4d4;
  border-radius: 8px;
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  font-size: 13px;
  line-height: 1.5;
  white-space: pre-wrap;
  word-break: break-word;
}
</style>
