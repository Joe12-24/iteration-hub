import http from '@/api/http'
import type { CaseDetail, CaseItem, WorkbenchMeta, WorkbenchStats } from '@/types/workbench'

export async function fetchWorkbenchMeta() {
  const { data } = await http.get<WorkbenchMeta>('/workbench/meta')
  return data
}

export async function fetchWorkbenchStats() {
  const { data } = await http.get<WorkbenchStats>('/workbench/stats')
  return data
}

export async function importWorkbenchCases(replace = false) {
  const { data } = await http.post('/workbench/import', null, { params: { replace } })
  return data
}

export async function fetchMyCases(params: Record<string, string | number | undefined>) {
  const { data } = await http.get<{ items: CaseItem[]; total: number }>('/workbench/mine', { params })
  return data
}

export async function fetchCases(params: Record<string, string | number | undefined>) {
  const { data } = await http.get<{ items: CaseItem[]; total: number }>('/workbench/cases', { params })
  return data
}

export async function fetchCaseDetail(id: number) {
  const { data } = await http.get<CaseDetail>(`/workbench/cases/${id}`)
  return data
}

export async function saveCase(id: number, payload: Record<string, string | null | undefined>) {
  const { data } = await http.put<CaseDetail>(`/workbench/cases/${id}`, payload)
  return data
}

export async function transitionCase(
  id: number,
  payload: {
    action: string
    operator: string
    note?: string
    domain?: string
    root_cause?: string
    batch_passed?: boolean
  },
) {
  const { data } = await http.post<CaseDetail>(`/workbench/cases/${id}/transition`, payload)
  return data
}
