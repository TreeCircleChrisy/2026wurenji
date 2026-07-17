<!-- ============================================================
  SarCanvas.vue — SAR 态势图 Canvas 组件（人员A 第1周 任务3）
  职责：加载底图 → 域坐标映射 → 渲染无人机轨迹与目标框
  ============================================================ -->
<template>
  <div class="sar-wrapper" ref="wrapperRef">
    <canvas ref="canvasRef" class="sar-canvas" />

    <!-- 图例浮层（基础占位） -->
    <div class="legend-overlay">
      <div class="legend-item"><span class="dot mother"></span> 母弹</div>
      <div class="legend-item"><span class="dot child"></span> 子弹</div>
      <div class="legend-item"><span class="box high"></span> 高危目标</div>
      <div class="legend-item"><span class="box medium"></span> 中危目标</div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch } from 'vue'
import { useCanvasRenderer, type RenderContext } from '@/composables/useCanvasRenderer'
import type { DroneState, TargetState } from '@/types'

// ---- Props ----
const props = defineProps<{
  drones: DroneState[]
  targets: TargetState[]
}>()

// ---- Refs ----
const wrapperRef = ref<HTMLDivElement | null>(null)
const canvasRef = ref<HTMLCanvasElement | null>(null)

const {
  initCanvas,
  startLoop,
  stopLoop,
  drawBackgroundGrid,
  drawDrone,
  drawTarget,
} = useCanvasRenderer(canvasRef)

// ---- 模拟测试数据 ----
let testAngle = 0

// ---- 生命周期 ----
onMounted(() => {
  initCanvas()
  startLoop((rc: RenderContext, dt: number) => {
    renderFrame(rc, dt)
  })
})

onUnmounted(() => {
  stopLoop()
})

// ---- 渲染帧 ----
function renderFrame(rc: RenderContext, _dt: number) {
  // 1. 背景
  drawBackgroundGrid(rc)

  // 2. 目标
  for (const t of props.targets) {
    drawTarget(rc, t.position[0], t.position[1], t.dangerLevel, t.alive)
  }

  // 3. 无人机
  for (const d of props.drones) {
    drawDrone(rc, d.position[0], d.position[1], d.type, d.trajectory)
  }

  // 4. 无数据时的占位动画：一个蓝色圆点绕圈
  if (props.drones.length === 0 && props.targets.length === 0) {
    testAngle += 0.02
    const xKm = 20 + 10 * Math.cos(testAngle)
    const yKm = 20 + 10 * Math.sin(testAngle)
    const { ctx: c, width, height } = rc
    const px = (xKm / 40) * width
    const py = height - (yKm / 40) * height

    c.beginPath()
    c.arc(px, py, 8, 0, Math.PI * 2)
    c.fillStyle = 'rgba(30, 144, 255, 0.8)'
    c.fill()
    c.strokeStyle = '#fff'
    c.lineWidth = 1.5
    c.stroke()

    // 提示文字
    c.fillStyle = 'rgba(255, 255, 255, 0.4)'
    c.font = '14px sans-serif'
    c.textAlign = 'center'
    c.fillText('等待 WebSocket 数据…', width / 2, height / 2 - 30)
    c.textAlign = 'start'
  }
}
</script>

<style scoped>
.sar-wrapper {
  width: 100%;
  height: 100%;
  position: relative;
}

.sar-canvas {
  display: block;
  width: 100%;
  height: 100%;
}

/* ---- 图例 ---- */
.legend-overlay {
  position: absolute;
  bottom: 12px;
  left: 12px;
  display: flex;
  gap: 14px;
  padding: 6px 12px;
  background: rgba(0, 0, 0, 0.6);
  border: 1px solid rgba(30, 144, 255, 0.3);
  border-radius: 4px;
  font-size: 11px;
  color: #89c2f0;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

.dot {
  width: 8px; height: 8px;
  border-radius: 50%;
  display: inline-block;
}
.dot.mother { background: #FFD700; }
.dot.child  { background: #1E90FF; }

.box {
  width: 10px; height: 10px;
  display: inline-block;
  border: 1px solid;
}
.box.high   { background: rgba(255, 50, 50, 0.5);   border-color: #ff3232; }
.box.medium { background: rgba(255, 165, 0, 0.5);   border-color: #ffa500; }
</style>
