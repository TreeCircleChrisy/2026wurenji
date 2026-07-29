// ============================================================
// stores/config.ts — UI 配置 Store（人员B）
// ============================================================

import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useConfigStore = defineStore('config', () => {
  // --- 底图 ---
  const sarImagePath = ref<string>('')
  const sarImageLoaded = ref(false)

  // --- 显示选项 ---
  const show3DView = ref(false)
  const showLegend = ref(true)
  const showTrajectory = ref(true)
  const showGrid = ref(true)

  // --- 日志过滤 ---
  const logLevelFilter = ref<'ALL' | 'INFO' | 'WARNING' | 'ERROR'>('ALL')

  // --- 刷新率 ---
  const chartRefreshInterval = ref(1000) // ms

  // --- 方法 ---
  function toggle3DView() {
    show3DView.value = !show3DView.value
  }

  function setLogLevel(level: 'ALL' | 'INFO' | 'WARNING' | 'ERROR') {
    logLevelFilter.value = level
  }

  return {
    sarImagePath,
    sarImageLoaded,
    show3DView,
    showLegend,
    showTrajectory,
    showGrid,
    logLevelFilter,
    chartRefreshInterval,
    toggle3DView,
    setLogLevel,
  }
})
