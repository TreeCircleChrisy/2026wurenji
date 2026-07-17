// ============================================================
// composables/useCanvasRenderer.ts — Canvas 2D 渲染器
// 职责：requestAnimationFrame 渲染循环 + 坐标映射 + 基础绘制方法
// ============================================================

import { ref, type Ref } from 'vue'
import { DOMAIN_SIZE_KM } from '@/types'

export interface RenderContext {
  ctx: CanvasRenderingContext2D
  width: number
  height: number
  dpr: number
}

export function useCanvasRenderer(canvasRef: Ref<HTMLCanvasElement | null>) {
  const ctx = ref<CanvasRenderingContext2D | null>(null)
  const canvasWidth = ref(0)
  const canvasHeight = ref(0)

  let rafId = 0
  let drawCallback: ((rc: RenderContext, dt: number) => void) | null = null

  /** 初始化 Canvas 尺寸 + Retina 适配 */
  function initCanvas() {
    const canvas = canvasRef.value
    if (!canvas) return

    const dpr = window.devicePixelRatio || 1
    const parent = canvas.parentElement
    if (!parent) return

    const w = parent.clientWidth
    const h = parent.clientHeight

    canvasWidth.value = w
    canvasHeight.value = h

    canvas.width = w * dpr
    canvas.height = h * dpr
    canvas.style.width = `${w}px`
    canvas.style.height = `${h}px`

    const c = canvas.getContext('2d')
    if (c) {
      c.scale(dpr, dpr)
      ctx.value = c
    }
  }

  /** 启动渲染循环 */
  function startLoop(cb: (rc: RenderContext, dt: number) => void) {
    drawCallback = cb

    let lastTime = performance.now()
    function loop(now: number) {
      const dt = (now - lastTime) / 1000
      lastTime = now

      const c = ctx.value
      const canvas = canvasRef.value
      if (!c || !canvas) {
        rafId = requestAnimationFrame(loop)
        return
      }

      const parent = canvas.parentElement
      if (parent && (parent.clientWidth !== canvasWidth.value || parent.clientHeight !== canvasHeight.value)) {
        initCanvas()
      }

      const dpr = window.devicePixelRatio || 1
      c.clearRect(0, 0, canvasWidth.value, canvasHeight.value)
      drawCallback!({ ctx: c, width: canvasWidth.value, height: canvasHeight.value, dpr }, dt)

      rafId = requestAnimationFrame(loop)
    }

    rafId = requestAnimationFrame(loop)
  }

  /** 停止渲染循环 */
  function stopLoop() {
    if (rafId) {
      cancelAnimationFrame(rafId)
      rafId = 0
    }
  }

  /**
   * 域坐标系 → Canvas 像素坐标系
   * 域坐标: (0,0) 左下角，40km × 40km
   * Canvas: (0,0) 左上角
   */
  function domainToPixel(
    xKm: number,
    yKm: number,
    canvasW: number,
    canvasH: number
  ): [number, number] {
    const px = (xKm / DOMAIN_SIZE_KM) * canvasW
    const py = canvasH - (yKm / DOMAIN_SIZE_KM) * canvasH
    return [px, py]
  }

  /**
   * 绘制无人机（带尾迹）
   */
  function drawDrone(
    rc: RenderContext,
    xKm: number,
    yKm: number,
    type: 'mother' | 'child',
    trajectory: [number, number][]
  ) {
    const { ctx: c, width, height } = rc
    const [px, py] = domainToPixel(xKm, yKm, width, height)

    // 尾迹
    if (trajectory.length > 1) {
      c.beginPath()
      const [tx0, ty0] = domainToPixel(trajectory[0][0], trajectory[0][1], width, height)
      c.moveTo(tx0, ty0)
      for (let i = 1; i < trajectory.length; i++) {
        const [tx, ty] = domainToPixel(trajectory[i][0], trajectory[i][1], width, height)
        c.lineTo(tx, ty)
      }
      c.strokeStyle = type === 'mother' ? 'rgba(255, 215, 0, 0.6)' : 'rgba(30, 144, 255, 0.6)'
      c.lineWidth = 1.5
      c.setLineDash(type === 'mother' ? [8, 4] : [4, 4])
      c.stroke()
      c.setLineDash([])
    }

    // 机身圆点
    c.beginPath()
    c.arc(px, py, 6, 0, Math.PI * 2)
    c.fillStyle = type === 'mother' ? '#FFD700' : '#1E90FF'
    c.fill()
    c.strokeStyle = '#fff'
    c.lineWidth = 1
    c.stroke()
  }

  /**
   * 绘制目标检测框
   */
  function drawTarget(
    rc: RenderContext,
    xKm: number,
    yKm: number,
    dangerLevel: 'Low' | 'Medium' | 'High',
    alive: boolean
  ) {
    const { ctx: c, width, height } = rc
    const [px, py] = domainToPixel(xKm, yKm, width, height)

    const color =
      dangerLevel === 'High' ? 'rgba(255, 50, 50, 0.5)' :
      dangerLevel === 'Medium' ? 'rgba(255, 165, 0, 0.5)' :
      'rgba(255, 255, 0, 0.5)'

    const size = 16
    c.fillStyle = color
    c.fillRect(px - size / 2, py - size / 2, size, size)
    c.strokeStyle = color.replace('0.5', '1')
    c.lineWidth = 1.5
    c.strokeRect(px - size / 2, py - size / 2, size, size)

    if (!alive) {
      c.beginPath()
      c.moveTo(px - size / 2, py - size / 2)
      c.lineTo(px + size / 2, py + size / 2)
      c.moveTo(px + size / 2, py - size / 2)
      c.lineTo(px - size / 2, py + size / 2)
      c.strokeStyle = 'red'
      c.lineWidth = 2
      c.stroke()
    }
  }

  /**
   * 绘制背景底图（占位网格）
   */
  function drawBackgroundGrid(rc: RenderContext) {
    const { ctx: c, width, height } = rc

    // 深色背景
    c.fillStyle = '#0a1628'
    c.fillRect(0, 0, width, height)

    // 网格线
    c.strokeStyle = 'rgba(30, 144, 255, 0.15)'
    c.lineWidth = 0.5
    const gridStep = width / 10
    for (let i = 0; i <= 10; i++) {
      c.beginPath()
      c.moveTo(i * gridStep, 0)
      c.lineTo(i * gridStep, height)
      c.stroke()
      c.beginPath()
      c.moveTo(0, i * gridStep)
      c.lineTo(width, i * gridStep)
      c.stroke()
    }

    // 坐标轴标签
    c.fillStyle = 'rgba(255, 255, 255, 0.4)'
    c.font = '10px monospace'
    for (let i = 0; i <= 10; i++) {
      c.fillText(`${i * 4}km`, i * gridStep + 2, height - 4)
      c.fillText(`${i * 4}km`, 4, height - i * gridStep - 4)
    }
  }

  return {
    ctx,
    canvasWidth,
    canvasHeight,
    initCanvas,
    startLoop,
    stopLoop,
    domainToPixel,
    drawDrone,
    drawTarget,
    drawBackgroundGrid,
  }
}
