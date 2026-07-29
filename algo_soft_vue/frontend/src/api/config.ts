// ============================================================
// api/config.ts — 配置 API（人员B）
// ============================================================

import api from './index'

export interface SystemConfig {
  domain_size_km: number
  sar_image_width: number
  sar_image_height: number
  ws_push_interval_ms: number
  yolo_conf_threshold: number
}

export async function fetchConfig() {
  const { data } = await api.get('/config')
  return data as SystemConfig
}

export async function updateConfig(updates: Partial<SystemConfig>) {
  const { data } = await api.patch('/config', updates)
  return data as { status: string }
}

export async function uploadSarImage(file: File) {
  const form = new FormData()
  form.append('file', file)
  const { data } = await api.post('/sar/upload', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data as { status: string; path: string; size: number }
}
