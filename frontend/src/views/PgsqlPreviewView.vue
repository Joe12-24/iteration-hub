<template>
  <div class="pgsql-preview">
    <div class="toolbar">
      <div>
        <h2>PGSQL 数据预览</h2>
        <p class="hint">自动读取项目根目录 1.xlsx / 1.txt，表头即列名，字段按源文件顺序对齐</p>
      </div>
      <div class="toolbar-actions">
        <el-upload
          :show-file-list="false"
          accept=".txt,.tsv,.csv,.xlsx,.xls"
          :before-upload="onUpload"
        >
          <el-button type="primary">导入文件</el-button>
        </el-upload>
        <el-button :loading="loading" @click="reload">重新加载</el-button>
      </div>
    </div>

    <el-card v-if="meta" shadow="never" class="meta-card">
      <el-space wrap>
        <el-tag>来源：{{ meta.source }}</el-tag>
        <el-tag type="info">{{ meta.sourceType.toUpperCase() }}</el-tag>
        <el-tag type="success">{{ meta.columns.length }} 列</el-tag>
        <el-tag type="warning">{{ meta.rows.length }} 行</el-tag>
        <el-tag v-if="meta.columnsAligned" type="success">24 列对齐</el-tag>
        <el-tag v-else type="danger">列头不一致</el-tag>
      </el-space>
    </el-card>

    <el-card shadow="never" class="query-card">
      <template #header>模拟 SQL</template>
      <pre class="sql-block">{{ mockSql }}</pre>
    </el-card>

    <el-card shadow="never" style="margin-top: 16px">
      <div class="filters">
        <el-input
          v-model="keyword"
          clearable
          placeholder="搜索对话内容 / 点踩原因 / k号 / requestId"
          style="width: 360px"
        />
        <el-popover placement="bottom" :width="320" trigger="click">
          <template #reference>
            <el-button>列显示 ({{ visibleColumns.length }}/{{ allColumns.length }})</el-button>
          </template>
          <el-checkbox-group v-model="visibleColumns" class="column-picker">
            <el-checkbox v-for="col in allColumns" :key="col" :label="col">{{ col }}</el-checkbox>
          </el-checkbox-group>
        </el-popover>
        <span class="stat">筛选后 {{ filteredRows.length }} 条</span>
      </div>

      <div class="table-wrap">
        <el-table
          :data="pagedRows"
          v-loading="loading"
          stripe
          border
          table-layout="fixed"
          style="width: max-content; min-width: 100%"
          max-height="640"
        >
          <el-table-column type="index" label="#" width="56" fixed="left" />
          <el-table-column
            v-for="col in displayColumns"
            :key="col"
            :prop="col"
            :label="col"
            :min-width="columnWidth(col)"
            :show-overflow-tooltip="!isJsonColumn(col)"
          >
            <template #default="{ row }">
              <template v-if="col === '会话link' && row[col]?.trim()">
                <el-link :href="row[col]" target="_blank" type="primary">打开</el-link>
              </template>
              <template v-else-if="isJsonValue(row[col])">
                <el-button link type="primary" @click="openJson(col, row[col])">查看 JSON</el-button>
              </template>
              <template v-else>
                <span class="cell-text">{{ displayCell(row[col], col) }}</span>
              </template>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <div class="pager">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :total="filteredRows.length"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next"
        />
      </div>
    </el-card>

    <JsonViewerDialog
      v-model="jsonDialogVisible"
      :title="jsonDialogTitle"
      :raw="jsonDialogRaw"
    />
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import type { UploadRawFile } from 'element-plus'
import JsonViewerDialog from '@/components/JsonViewerDialog.vue'
import {
  columnWidth,
  columnsMatchExpected,
  FEEDBACK_EXPORT_COLUMNS,
  formatCellPreview,
  isJsonValue,
  parseDataBuffer,
  parseDelimitedText,
  type PgsqlDumpResult,
} from '@/utils/parsePgsqlDump'

const mockSql = `-- 模拟查询：点踩会话明细
SELECT *
FROM feedback_export
ORDER BY "提问时间" DESC;`

const loading = ref(false)
const keyword = ref('')
const page = ref(1)
const pageSize = ref(20)
const dump = ref<PgsqlDumpResult>({ columns: [], rows: [], sourceType: 'tsv' })
const dataSource = ref('')

const jsonDialogVisible = ref(false)
const jsonDialogTitle = ref('')
const jsonDialogRaw = ref('')

const allColumns = computed(() => dump.value.columns)
const visibleColumns = ref<string[]>([])

watch(allColumns, (cols) => {
  visibleColumns.value = [...cols]
}, { immediate: true })

const meta = computed(() => {
  if (!dump.value.columns.length) return null
  return {
    source: dataSource.value,
    sourceType: dump.value.sourceType,
    columns: dump.value.columns,
    rows: dump.value.rows,
    columnsAligned: columnsMatchExpected(dump.value.columns),
  }
})

const displayColumns = computed(() => {
  const sourceCols = dump.value.columns.filter((col) => visibleColumns.value.includes(col))
  if (columnsMatchExpected(dump.value.columns)) {
    return FEEDBACK_EXPORT_COLUMNS.filter((col) => visibleColumns.value.includes(col))
  }
  return sourceCols
})

const filteredRows = computed(() => {
  const q = keyword.value.trim().toLowerCase()
  if (!q) return dump.value.rows
  const searchFields = dump.value.columns.filter((col) =>
    ['对话内容', '点踩原因', 'k号', 'requestId', '会话名称', 'Domain', '回答内容', '负责人'].includes(col),
  )
  return dump.value.rows.filter((row) =>
    searchFields.some((field) => (row[field] ?? '').toLowerCase().includes(q)),
  )
})

const pagedRows = computed(() => {
  const start = (page.value - 1) * pageSize.value
  return filteredRows.value.slice(start, start + pageSize.value)
})

watch(keyword, () => {
  page.value = 1
})

function isJsonColumn(col: string): boolean {
  return /json/i.test(col)
}

function displayCell(value: string | undefined, col: string): string {
  if (isJsonColumn(col) && isJsonValue(value)) return 'JSON'
  return formatCellPreview(value)
}

function openJson(column: string, raw: string) {
  jsonDialogTitle.value = column
  jsonDialogRaw.value = raw
  jsonDialogVisible.value = true
}

function applyDump(parsed: PgsqlDumpResult, source: string) {
  if (!parsed.columns.length || !parsed.rows.length) {
    ElMessage.warning(`${source} 为空或格式无法识别`)
    return
  }
  dump.value = parsed
  dataSource.value = source
  page.value = 1
  const aligned = columnsMatchExpected(parsed.columns)
  ElMessage.success(
    aligned
      ? `已加载 ${parsed.rows.length} 行，24 列与表头对齐（${source}）`
      : `已加载 ${parsed.rows.length} 行 × ${parsed.columns.length} 列，但列头与标准不一致（${source}）`,
  )
}

function applyText(text: string, source: string) {
  applyDump(parseDelimitedText(text), source)
}

async function loadFromUrl(url: string, source: string): Promise<boolean> {
  const res = await fetch(url, { cache: 'no-store' })
  if (!res.ok) return false

  if (url.endsWith('.xlsx') || url.endsWith('.xls')) {
    const buffer = await res.arrayBuffer()
    if (!buffer.byteLength) return false
    applyDump(parseDataBuffer(buffer), source)
    return true
  }

  const text = await res.text()
  if (!text.trim()) return false
  applyText(text, source)
  return true
}

async function reload() {
  loading.value = true
  try {
    const loaded =
      (await loadFromUrl('/1.xlsx', '1.xlsx')) ||
      (await loadFromUrl('/1.txt', '1.txt'))
    if (!loaded) {
      ElMessage.warning('未找到 1.xlsx / 1.txt，请放到项目根目录，或通过「导入文件」上传')
    }
  } catch {
    ElMessage.error('加载数据失败')
  } finally {
    loading.value = false
  }
}

function onUpload(file: UploadRawFile) {
  const lowerName = file.name.toLowerCase()
  if (lowerName.endsWith('.xlsx') || lowerName.endsWith('.xls')) {
    const reader = new FileReader()
    reader.onload = () => {
      applyDump(parseDataBuffer(reader.result as ArrayBuffer), file.name)
    }
    reader.readAsArrayBuffer(file)
    return false
  }

  const reader = new FileReader()
  reader.onload = () => {
    applyText(String(reader.result ?? ''), file.name)
  }
  reader.readAsText(file, 'utf-8')
  return false
}

onMounted(reload)
</script>

<style scoped>
.pgsql-preview .toolbar {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
  gap: 16px;
}

.pgsql-preview h2 {
  margin: 0;
}

.hint {
  margin: 4px 0 0;
  color: #909399;
  font-size: 13px;
}

.toolbar-actions {
  display: flex;
  gap: 8px;
  flex-shrink: 0;
}

.meta-card {
  margin-bottom: 16px;
}

.query-card :deep(.el-card__body) {
  padding-top: 0;
}

.sql-block {
  margin: 0;
  padding: 12px 16px;
  background: #f5f7fa;
  border-radius: 6px;
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  font-size: 13px;
  line-height: 1.6;
  white-space: pre-wrap;
}

.filters {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.stat {
  color: #606266;
  font-size: 13px;
}

.table-wrap {
  margin-top: 12px;
  overflow-x: auto;
}

.cell-text {
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.column-picker {
  display: flex;
  flex-direction: column;
  gap: 6px;
  max-height: 360px;
  overflow: auto;
}

.pager {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
}
</style>
