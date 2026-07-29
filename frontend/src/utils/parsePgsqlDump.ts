import * as XLSX from 'xlsx'

export interface PgsqlDumpResult {
  columns: string[]
  rows: Record<string, string>[]
  sourceType: 'tsv' | 'csv' | 'excel'
}

/** 1.xlsx 标准列头（按顺序） */
export const FEEDBACK_EXPORT_COLUMNS = [
  'Domain',
  '是否联网',
  '对话编号',
  '问题编号',
  'requestId',
  '提问时间',
  '会话名称',
  'k号',
  '对话模式',
  '对话内容',
  '初步分析结果',
  '负责人',
  '业务分析',
  '修复结果',
  '业务确认',
  '回答内容',
  'bad case类型',
  '点踩原因',
  '@的Domain',
  '会话link',
  '是否BI',
  '对话json',
  'BI返回内容',
  '是否是G level',
] as const

function detectDelimiter(headerLine: string): '\t' | ',' {
  const tabs = (headerLine.match(/\t/g) ?? []).length
  const commas = (headerLine.match(/,/g) ?? []).length
  return tabs >= commas ? '\t' : ','
}

function parseCsvLine(line: string): string[] {
  const values: string[] = []
  let current = ''
  let inQuotes = false

  for (let i = 0; i < line.length; i += 1) {
    const ch = line[i]
    if (ch === '"') {
      if (inQuotes && line[i + 1] === '"') {
        current += '"'
        i += 1
      } else {
        inQuotes = !inQuotes
      }
      continue
    }
    if (ch === ',' && !inQuotes) {
      values.push(current)
      current = ''
      continue
    }
    current += ch
  }
  values.push(current)
  return values
}

function splitLine(line: string, delimiter: '\t' | ','): string[] {
  if (delimiter === '\t') return line.split('\t')
  return parseCsvLine(line)
}

function findJsonColumnIndices(columns: string[]): number[] {
  return columns
    .map((col, index) => ({ col, index }))
    .filter(({ col }) => /json/i.test(col))
    .map(({ index }) => index)
}

/** 补齐尾部空列，并将 JSON 列里多余的 tab 合并回去 */
function normalizeRowValues(
  values: string[],
  columns: string[],
  jsonColumnIndices: number[],
): string[] {
  const targetLen = columns.length

  if (values.length < targetLen) {
    return [...values, ...Array(targetLen - values.length).fill('')]
  }

  if (values.length === targetLen) {
    return values
  }

  const result = values.slice(0, targetLen)

  if (jsonColumnIndices.length) {
    const jsonIndex = jsonColumnIndices[0]
    const tailCount = targetLen - jsonIndex - 1
    const jsonParts = values.slice(jsonIndex, values.length - tailCount)
    result[jsonIndex] = jsonParts.join('\t')
    for (let i = 0; i < tailCount; i += 1) {
      result[targetLen - tailCount + i] = values[values.length - tailCount + i] ?? ''
    }
    return result
  }

  result[targetLen - 1] = values.slice(targetLen - 1).join('\t')
  return result
}

/**
 * 按列数累积物理行：单元格内换行不会拆成新记录。
 * 一行完整数据 = split('\t') 后达到 header 列数（或超出时走 normalize）。
 */
function parseDelimitedPhysicalLines(
  physicalLines: string[],
  delimiter: '\t' | ',',
): { columns: string[]; rawRows: string[][] } {
  const firstLine = physicalLines.find((line) => line.trim())
  if (!firstLine) {
    return { columns: [], rawRows: [] }
  }

  const columns = splitLine(firstLine, delimiter).map((col) => col.trim())
  const colCount = columns.length
  const jsonColumnIndices = findJsonColumnIndices(columns)
  const rawRows: string[][] = []
  let buffer = ''
  let headerConsumed = false

  for (const physicalLine of physicalLines) {
    if (!headerConsumed) {
      headerConsumed = true
      continue
    }

    if (!physicalLine.trim() && !buffer) continue

    buffer = buffer ? `${buffer}\n${physicalLine}` : physicalLine
    const parts = splitLine(buffer, delimiter)

    if (parts.length < colCount) continue

    rawRows.push(
      normalizeRowValues(
        parts.map((value) => String(value ?? '')),
        columns,
        jsonColumnIndices,
      ),
    )
    buffer = ''
  }

  if (buffer.trim()) {
    rawRows.push(
      normalizeRowValues(
        splitLine(buffer, delimiter).map((value) => String(value ?? '')),
        columns,
        jsonColumnIndices,
      ),
    )
  }

  return { columns, rawRows }
}

function buildRows(columns: string[], rawRows: string[][]): Record<string, string>[] {
  return rawRows
    .filter((values) => values.some((value) => String(value ?? '').trim()))
    .map((values, index) => {
      const row: Record<string, string> = { _rowIndex: String(index + 1) }
      columns.forEach((col, i) => {
        row[col] = values[i] ?? ''
      })
      return row
    })
}

/** 解析 Tab/CSV 文本（PGSQL、Excel 另存为） */
export function parseDelimitedText(text: string): PgsqlDumpResult {
  const physicalLines = text.replace(/^\uFEFF/, '').split(/\r?\n/)
  const firstLine = physicalLines.find((line) => line.trim())
  if (!firstLine) {
    return { columns: [], rows: [], sourceType: 'tsv' }
  }

  const delimiter = detectDelimiter(firstLine)
  const { columns, rawRows } = parseDelimitedPhysicalLines(physicalLines, delimiter)

  return {
    columns,
    rows: buildRows(columns, rawRows),
    sourceType: delimiter === '\t' ? 'tsv' : 'csv',
  }
}

/** @deprecated 兼容旧调用 */
export function parsePgsqlDump(text: string): PgsqlDumpResult {
  return parseDelimitedText(text)
}

function isRealExcel(buffer: ArrayBuffer): boolean {
  const bytes = new Uint8Array(buffer)
  return bytes.length >= 2 && bytes[0] === 0x50 && bytes[1] === 0x4b
}

function decodeTextBuffer(buffer: ArrayBuffer): string {
  const bytes = new Uint8Array(buffer)
  if (bytes.length >= 3 && bytes[0] === 0xef && bytes[1] === 0xbb && bytes[2] === 0xbf) {
    return new TextDecoder('utf-8').decode(bytes)
  }
  const utf8 = new TextDecoder('utf-8', { fatal: false }).decode(bytes)
  if (utf8.includes('\t') || utf8.includes('\n')) return utf8.replace(/^\uFEFF/, '')
  return new TextDecoder('utf-16le').decode(bytes).replace(/^\uFEFF/, '')
}

/** 解析真实 Excel（.xlsx / .xls） */
export function parseExcelBuffer(buffer: ArrayBuffer): PgsqlDumpResult {
  const workbook = XLSX.read(buffer, { type: 'array', cellDates: true })
  const sheetName = workbook.SheetNames[0]
  const sheet = workbook.Sheets[sheetName]
  const matrix = XLSX.utils.sheet_to_json<(string | number | boolean | null)[]>(sheet, {
    header: 1,
    defval: '',
    raw: false,
  })

  if (!matrix.length) {
    return { columns: [], rows: [], sourceType: 'excel' }
  }

  const columns = matrix[0].map((cell) => String(cell ?? '').trim())
  const rawRows = matrix.slice(1).map((row) => columns.map((_, i) => String(row[i] ?? '')))

  return {
    columns,
    rows: buildRows(columns, rawRows),
    sourceType: 'excel',
  }
}

/** 自动识别：真实 Excel 或 Tab/CSV 文本（含误命名为 .xlsx 的导出） */
export function parseDataBuffer(buffer: ArrayBuffer): PgsqlDumpResult {
  if (!isRealExcel(buffer)) {
    return parseDelimitedText(decodeTextBuffer(buffer))
  }
  return parseExcelBuffer(buffer)
}

export function isJsonValue(value: string | undefined | null): boolean {
  if (!value) return false
  const trimmed = value.trim()
  if (!trimmed.startsWith('{') && !trimmed.startsWith('[')) return false
  try {
    JSON.parse(trimmed)
    return true
  } catch {
    return false
  }
}

export function formatCellPreview(value: string | undefined, maxLen = 80): string {
  const text = value?.trim() ?? ''
  if (!text) return '—'
  if (isJsonValue(text)) return '{…}'
  const singleLine = text.replace(/\s+/g, ' ')
  if (singleLine.length <= maxLen) return singleLine
  return `${singleLine.slice(0, maxLen)}…`
}

export function columnWidth(col: string): number {
  if (/json/i.test(col)) return 110
  if (col === '会话link') return 90
  if (col === '提问时间') return 100
  if (col === '对话编号' || col === '问题编号' || col === 'requestId') return 180
  if (col === '对话内容' || col === '回答内容' || col === '业务分析') return 260
  if (col === '点踩原因' || col === '初步分析结果' || col === '修复结果') return 160
  if (col.length <= 4) return 90
  return 130
}

export function columnsMatchExpected(columns: string[]): boolean {
  if (columns.length !== FEEDBACK_EXPORT_COLUMNS.length) return false
  return columns.every((col, index) => col === FEEDBACK_EXPORT_COLUMNS[index])
}
