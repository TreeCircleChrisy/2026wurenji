<!-- ============================================================
  DroneCards.vue — 8 架无人机状态卡片（人员B 第2周 任务2）
  布局：4×2 网格，母弹金色边框，子弹蓝色边框，坠毁异常闪烁
  ============================================================ -->
<template>
  <div class="drone-cards">
    <div class="panel-header">
      无人机状态
      <span class="header-badge">{{ activeCount }}/{{ totalCount }}</span>
    </div>

    <div class="cards-grid">
      <div
        v-for="drone in sortedDrones"
        :key="drone.id"
        :class="cardClass(drone)"
      >
        <!-- 顶部条 -->
        <div :class="['card-header', drone.type]">
          <span class="drone-number">{{ label(drone) }} {{ drone.id }}</span>
          <span :class="['status-text', statusClass(drone.status)]">{{ drone.status }}</span>
        </div>

        <!-- 内容 -->
        <div class="card-body">
          <div class="info-row">
            <span class="label">速度</span>
            <span class="value">{{ drone.speed }} <small>m/s</small></span>
          </div>
          <div class="info-row">
            <span class="label">位置</span>
            <span class="value">
              {{ drone.position[0].toFixed(1) }}, {{ drone.position[1].toFixed(1) }}
            </span>
          </div>
          <div class="info-row">
            <span class="label">高度</span>
            <span class="value">{{ drone.position[2].toFixed(0) }} <small>m</small></span>
          </div>
        </div>

        <!-- 坠毁遮罩 -->
        <div v-if="drone.status === '坠毁'" class="crashed-overlay">
          <span>CRASH</span>
        </div>

        <!-- 异常闪烁 -->
        <div v-if="drone.status === '正在打击'" class="strike-flash"></div>
      </div>

      <div v-if="store.drones.length === 0" class="empty-hint" style="grid-column:1/-1">
        等待数据…
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useSituationStore } from '@/stores/situation'
import type { DroneState } from '@/types'

const store = useSituationStore()

const totalCount = computed(() => store.drones.length)
const activeCount = computed(() => store.drones.filter(d => d.status !== '坠毁').length)

// 排序：母弹在前，按 ID
const sortedDrones = computed(() => {
  return [...store.drones].sort((a, b) => {
    if (a.type === 'mother' && b.type !== 'mother') return -1
    if (a.type !== 'mother' && b.type === 'mother') return 1
    return a.id - b.id
  })
})

function label(d: DroneState): string {
  return d.type === 'mother' ? '母' : '子'
}

function cardClass(d: DroneState): string {
  const parts = ['drone-card', d.type]
  if (d.status === '坠毁') parts.push('crashed')
  if (d.status === '正在打击') parts.push('striking')
  return parts.join(' ')
}

function statusClass(status: string): string {
  const map: Record<string, string> = {
    '默认扫描': 'scanning',
    '抵近探查': 'investigating',
    '正在打击': 'attacking',
    '坠毁': 'crashed',
  }
  return map[status] || ''
}
</script>

<style scoped>
.drone-cards {
  display: flex;
  flex-direction: column;
  height: 100%;
}

.panel-header {
  padding: 6px 12px;
  font-size: 13px;
  font-weight: 600;
  color: var(--text-secondary);
  background: rgba(30, 144, 255, 0.1);
  border-bottom: 1px solid var(--border-color);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-badge {
  font-size: 11px;
  background: rgba(30, 144, 255, 0.25);
  color: #89c2f0;
  padding: 1px 8px;
  border-radius: 10px;
}

/* ---- 4×2 网格 ---- */
.cards-grid {
  flex: 1;
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  grid-template-rows: 1fr 1fr;
  gap: 4px;
  padding: 6px;
}

/* ---- 卡片 ---- */
.drone-card {
  border-radius: 4px;
  border: 1px solid transparent;
  overflow: hidden;
  position: relative;
  transition: all 0.2s;
}
.drone-card.mother  { border-color: rgba(255, 215, 0, 0.5);  background: rgba(255, 215, 0, 0.04); }
.drone-card.child   { border-color: rgba(30, 144, 255, 0.5); background: rgba(30, 144, 255, 0.04); }
.drone-card.crashed { opacity: 0.45; }
.drone-card.striking { border-color: rgba(255, 50, 50, 0.7); box-shadow: 0 0 8px rgba(255,50,50,0.15); }

/* 卡片头部 */
.card-header {
  padding: 4px 8px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.card-header.mother { border-bottom: 1px solid rgba(255,215,0,0.3); }
.card-header.child  { border-bottom: 1px solid rgba(30,144,255,0.3); }

.drone-number {
  font-size: 12px;
  font-weight: 700;
  color: #fff;
}

.status-text {
  font-size: 10px;
  padding: 1px 6px;
  border-radius: 8px;
}
.status-text.scanning       { color: #51cf66; background: rgba(81,207,102,0.15); }
.status-text.investigating  { color: #ffa500; background: rgba(255,165,0,0.15); }
.status-text.attacking      { color: #ff4d4d; background: rgba(255,50,50,0.2); }
.status-text.crashed        { color: #888;    background: rgba(136,136,136,0.15); }

/* 卡片内容 */
.card-body {
  padding: 6px 8px;
}

.info-row {
  display: flex;
  justify-content: space-between;
  font-size: 10px;
  margin-bottom: 2px;
}
.info-row .label { color: var(--text-muted); }
.info-row .value { color: #c0d0e0; }
.info-row small { color: var(--text-muted); font-size: 9px; }

/* 坠毁遮罩 */
.crashed-overlay {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(0,0,0,0.5);
}
.crashed-overlay span {
  font-size: 14px;
  font-weight: 900;
  color: #ff4d4d;
  letter-spacing: 3px;
  transform: rotate(-15deg);
}

/* 打击闪烁动画 */
.strike-flash {
  position: absolute;
  inset: 0;
  border: 2px solid transparent;
  border-radius: 4px;
  animation: strike-blink 0.6s ease-in-out infinite alternate;
  pointer-events: none;
}
@keyframes strike-blink {
  0%   { border-color: rgba(255, 50, 50, 0); }
  100% { border-color: rgba(255, 50, 50, 0.6); }
}

.empty-hint { color: #3a5a7a; font-style: italic; font-size: 12px; padding: 12px; text-align: center; }
</style>
