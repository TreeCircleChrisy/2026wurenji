// ============================================================
// stores/situation.ts — 态势数据 Store（Pinia）
// 职责：接收 WebSocket 数据帧，更新所有响应式状态
// ============================================================

import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { DroneState, TargetState, OverallState, DataFrame } from '@/types'

export const useSituationStore = defineStore('situation', () => {
  // ---------- 核心状态 ----------
  const drones = ref<DroneState[]>([])
  const targets = ref<TargetState[]>([])
  const overall = ref<OverallState>({
    suspected: [],
    strike: [],
    highRisk: [],
    destroyed: [],
  })
  const logs = ref<string[]>([])
  const connected = ref(false)
  const timestamp = ref(0)

  // ---------- 计算属性 ----------
  const aliveTargets = computed(() => targets.value.filter(t => t.alive))
  const motherDrones = computed(() => drones.value.filter(d => d.type === 'mother'))
  const childDrones = computed(() => drones.value.filter(d => d.type === 'child'))

  // ---------- 方法 ----------
  /**
   * 从 WebSocket JSON 帧解析并更新所有响应式数据
   */
  function updateFromFrame(frame: DataFrame) {
    timestamp.value = frame.timestamp
    drones.value = frame.drones
    targets.value = frame.targets
    overall.value = frame.overall

    // 日志追加（最多保留 500 条）
    if (frame.log) {
      logs.value.push(frame.log)
      if (logs.value.length > 500) {
        logs.value.shift()
      }
    }
  }

  /**
   * 重置所有数据（断线重连时使用）
   */
  function reset() {
    drones.value = []
    targets.value = []
    overall.value = { suspected: [], strike: [], highRisk: [], destroyed: [] }
    logs.value = []
    timestamp.value = 0
  }

  return {
    drones,
    targets,
    overall,
    logs,
    connected,
    timestamp,
    aliveTargets,
    motherDrones,
    childDrones,
    updateFromFrame,
    reset,
  }
})
