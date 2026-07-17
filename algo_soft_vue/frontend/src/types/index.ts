// ============================================================
// types/index.ts — 全局 TypeScript 类型定义（人员A/B 共用）
// ============================================================

// --- 无人机状态 ---
export interface DroneState {
  id: number
  position: [number, number, number] // [x, y, z] km
  speed: number                      // m/s
  status: '默认扫描' | '抵近探查' | '正在打击' | '坠毁'
  trajectory: [number, number][]     // 最近 100 个轨迹点
  type: 'mother' | 'child'
}

// --- 目标状态 ---
export interface TargetState {
  id: string
  position: [number, number, number] // [x, y, z] km
  speed: number                      // m/s
  type: string
  confidence: number                 // 0–1
  dangerLevel: 'Low' | 'Medium' | 'High'
  category: string                   // 行为类别
  alive: boolean
  assignedDrones: number[]
  attackProgress: {
    required: number
    completed: number
  }
}

// --- 总体态势汇总 ---
export interface OverallState {
  suspected: string[]
  strike: string[]
  highRisk: string[]
  destroyed: string[]
}

// --- WebSocket 下行数据帧 ---
export interface DataFrame {
  type: 'frame'
  timestamp: number
  drones: DroneState[]
  targets: TargetState[]
  overall: OverallState
  log: string
}

// --- 侦察画面图像帧（Base64） ---
export interface ImageFrame {
  type: 'image'
  droneId: number
  imageBase64: string
}

// --- 域坐标常量 ---
export const DOMAIN_SIZE_KM = 40
export const SAR_IMAGE_WIDTH = 1000
export const SAR_IMAGE_HEIGHT = 1000
