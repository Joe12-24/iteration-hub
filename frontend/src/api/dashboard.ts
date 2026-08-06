import http from '@/api/http'

export interface DimensionSlice {
  key: string
  label: string
  count: number
  percentage: number
}

export interface DashboardSummary {
  total: number
  open: number
  closed: number
  diss_count: number
  subscribe_count: number
  closed_this_week: number
  closed_this_month: number
  pending_batch: number
}

export interface DimensionOption {
  key: string
  label: string
  chart_types: string[]
}

export interface DashboardAnalytics {
  summary: DashboardSummary
  dimension: string
  dimension_label: string
  slices: DimensionSlice[]
  available_dimensions: DimensionOption[]
}

export async function fetchDashboardAnalytics(dimension: string) {
  const { data } = await http.get<DashboardAnalytics>('/dashboard/analytics', {
    params: { dimension },
  })
  return data
}

export async function fetchDashboardExportCsv() {
  const { data } = await http.get('/dashboard/export', {
    params: { format: 'csv' },
    responseType: 'blob',
  })
  return data as Blob
}

export async function fetchDashboardExportJson() {
  const { data } = await http.get('/dashboard/export', {
    params: { format: 'json' },
    responseType: 'blob',
  })
  return data as Blob
}
