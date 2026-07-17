// ============================================================
// composables/useWebSocket.ts — WebSocket 连接管理
// 职责：建立/断线重连、接收 JSON 帧、分发给 Store
// ============================================================

import { ref, onUnmounted } from 'vue'
import { useSituationStore } from '@/stores/situation'
import type { DataFrame } from '@/types'

const DEFAULT_URL = 'ws://localhost:8080/ws'
const RECONNECT_DELAY = 3000 // ms

export function useWebSocket(url: string = DEFAULT_URL) {
  const ws = ref<WebSocket | null>(null)
  const isConnected = ref(false)
  const reconnectAttempts = ref(0)

  let reconnectTimer: ReturnType<typeof setTimeout> | null = null

  function connect() {
    try {
      ws.value = new WebSocket(url)
    } catch (e) {
      console.error('[WS] 连接失败:', e)
      scheduleReconnect()
      return
    }

    ws.value.onopen = () => {
      console.log('[WS] 已连接:', url)
      isConnected.value = true
      reconnectAttempts.value = 0
      useSituationStore().connected = true
    }

    ws.value.onmessage = (event: MessageEvent) => {
      try {
        const frame: DataFrame = JSON.parse(event.data)
        if (frame.type === 'frame') {
          useSituationStore().updateFromFrame(frame)
        }
      } catch (e) {
        console.warn('[WS] 帧解析失败:', e)
      }
    }

    ws.value.onclose = (event: CloseEvent) => {
      console.warn(`[WS] 断开 (code=${event.code})`)
      isConnected.value = false
      useSituationStore().connected = false
      scheduleReconnect()
    }

    ws.value.onerror = () => {
      // onclose 会自动触发，这里不做额外处理
    }
  }

  function scheduleReconnect() {
    if (reconnectTimer) return
    reconnectAttempts.value++
    console.log(
      `[WS] ${RECONNECT_DELAY / 1000}s 后第 ${reconnectAttempts.value} 次重连...`
    )
    reconnectTimer = setTimeout(() => {
      reconnectTimer = null
      connect()
    }, RECONNECT_DELAY)
  }

  function disconnect() {
    if (reconnectTimer) {
      clearTimeout(reconnectTimer)
      reconnectTimer = null
    }
    ws.value?.close()
    ws.value = null
    isConnected.value = false
    useSituationStore().connected = false
  }

  onUnmounted(() => {
    disconnect()
  })

  return {
    ws,
    isConnected,
    reconnectAttempts,
    connect,
    disconnect,
  }
}
