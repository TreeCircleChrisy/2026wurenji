// ============================================================
// api/index.ts — Axios 实例（人员B）
// ============================================================

import axios from 'axios'

const API_BASE = 'http://localhost:8080/api'

const api = axios.create({
  baseURL: API_BASE,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// 响应拦截器
api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('[API] 请求失败:', error.message)
    return Promise.reject(error)
  }
)

export default api
