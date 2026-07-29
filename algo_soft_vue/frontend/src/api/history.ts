// ============================================================
// api/history.ts — 历史记录 API（人员B）
// ============================================================

import api from './index'

export interface HistoryRecord {
  id: string
  timestamp: number
  targets: any[]
  drones: any[]
}

export async function fetchHistory(params: {
  limit?: number
  offset?: number
  targetId?: string
} = {}) {
  const { data } = await api.get('/history', { params })
  return data as { total: number; records: HistoryRecord[] }
}

export async function saveSnapshot() {
  const { data } = await api.post('/history/snapshot')
  return data as { status: string; snapshot_id: string }
}
