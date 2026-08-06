export interface WorkbenchMeta {
  statuses: Record<string, string>
  assignees: Record<string, string>
  root_causes: Record<string, string>
  domains: string[]
}

export interface CaseItem {
  id: number
  external_key: string
  source_type: string
  status: string
  assignee: string
  root_cause: string | null
  domain: string | null
  ask_content: string | null
  answer_content: string | null
  diss_reason: string | null
  analysis_result: string | null
  owner_note: string | null
  fix_result: string | null
  faq_draft: string | null
  workflow_note: string | null
  chat_link: string | null
  batch_passed: boolean | null
  updated_at: string
}

export interface CaseTransition {
  id: number
  action: string
  from_status: string
  to_status: string
  from_assignee: string | null
  to_assignee: string | null
  operator: string
  note: string | null
  created_at: string
}

export interface CaseDetail extends CaseItem {
  raw_json: string | null
  transitions: CaseTransition[]
  available_actions: string[]
}

export interface WorkbenchStats {
  total: number
  open: number
  closed: number
  by_status: Record<string, number>
  by_source: Record<string, number>
  by_assignee: Record<string, number>
  by_root_cause: Record<string, number>
}

export const ACTION_LABELS: Record<string, string> = {
  to_gaoju: '转 gaoju 研判',
  to_jinjing: '转 jinjing 意图',
  to_owner: '转领域 Owner 补 FAQ',
  to_shiyu: '转 shiyu 入库',
  to_agent_lead: 'Agent 负责人处理',
  to_batch: '进入跑批',
  to_acceptance: '跑批通过 · 转业务验收',
  close: '验收通过 · 关闭',
  batch_fail: '跑批失败 · 回流 gaoju',
}
