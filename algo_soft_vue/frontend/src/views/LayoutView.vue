<template>
  <!-- ============================================================
  LayoutView.vue — 主布局（人员A 第1周 任务2）
  尺寸：1920×1080 全屏 CSS Grid 网格
  ============================================================ -->
  <div class="layout-container">
    <!-- ===== 标题栏 (40px) ===== -->
    <header class="title-bar">
      <span class="title-text">动态态势智能感知大屏系统</span>
      <div class="title-actions">
        <button
          v-for="btn in toolbarButtons"
          :key="btn.key"
          :class="['toolbar-btn', { active: activePanel === btn.key }]"
          @click="togglePanel(btn.key)"
        >
          {{ btn.label }}
        </button>
        <span class="connection-status" :class="{ connected: wsConnected }">
          {{ wsConnected ? '● 已连接' : '○ 未连接' }}
        </span>
      </div>
    </header>

    <!-- ===== 主内容区 ===== -->
    <main class="main-content">
      <!-- ---------- 左上：SAR 态势图 (60%) ---------- -->
      <section class="panel sar-panel">
        <Suspense>
          <SarCanvas :drones="store.drones" :targets="store.aliveTargets" />
        </Suspense>
      </section>

      <!-- ---------- 右上：侦察6宫格 (40%) ---------- -->
      <section class="panel recon-panel">
        <div class="panel-header">侦察画面</div>
        <ReconGridStandin />
      </section>

      <!-- ---------- 左下达1：目标面板 ---------- -->
      <section class="panel targets-panel">
        <div class="panel-header">目标列表</div>
        <div class="placeholder-content">
          <p v-if="store.aliveTargets.length === 0" class="empty-hint">暂无目标</p>
          <div
            v-for="t in store.aliveTargets.slice(0, 5)"
            :key="t.id"
            class="target-row"
          >
            <span :class="`badge badge-${t.dangerLevel.toLowerCase()}`">{{ t.dangerLevel }}</span>
            <span>{{ t.id }}</span>
            <span>{{ (t.confidence * 100).toFixed(0) }}%</span>
            <span>{{ t.category }}</span>
          </div>
        </div>
      </section>

      <!-- ---------- 左下达2：无人机状态卡片 ×8 ---------- -->
      <section class="panel drones-panel">
        <div class="panel-header">无人机状态</div>
        <div class="drone-cards-grid">
          <div
            v-for="drone in store.drones"
            :key="drone.id"
            :class="['drone-mini-card', drone.type, drone.status === '坠毁' ? 'crashed' : '']"
          >
            <div class="drone-id">{{ drone.type === 'mother' ? '母' : '子' }}{{ drone.id }}</div>
            <div class="drone-speed">{{ drone.speed }}m/s</div>
            <div class="drone-status">{{ drone.status }}</div>
          </div>
          <div v-if="store.drones.length === 0" class="empty-hint" style="grid-column:1/-1">等待数据…</div>
        </div>
      </section>

      <!-- ---------- 右下1：统计图表 ---------- -->
      <section class="panel charts-panel">
        <div class="panel-header">统计图表</div>
        <div class="placeholder-content">
          <p class="empty-hint">ECharts 组件将在后续集成</p>
        </div>
      </section>

      <!-- ---------- 右下2：系统日志 ---------- -->
      <section class="panel log-panel">
        <div class="panel-header">系统日志</div>
        <div class="log-list">
          <p
            v-for="(log, i) in store.logs.slice(-30)"
            :key="i"
            class="log-line"
          >{{ log }}</p>
          <p v-if="store.logs.length === 0" class="empty-hint">暂无日志</p>
        </div>
      </section>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useSituationStore } from '@/stores/situation'
import { useWebSocket } from '@/composables/useWebSocket'
import SarCanvas from '@/components/SarCanvas.vue'
import ReconGridStandin from '@/components/ReconGridStandin.vue'

const store = useSituationStore()

// ---- WebSocket 连接 ----
const { isConnected, connect } = useWebSocket()
const wsConnected = isConnected

onMounted(() => {
  connect()
  console.log('[LayoutView] 已挂载，正在连接 WebSocket...')
})

// ---- 工具栏按钮 ----
const toolbarButtons = [
  { key: 'battlefield3d', label: '3D视图' },
  { key: 'log', label: '日志' },
  { key: 'settings', label: '设置' },
]
const activePanel = ref<string | null>(null)

function togglePanel(key: string) {
  activePanel.value = activePanel.value === key ? null : key
  // 后续可扩展：切换 Battlefield3D.vue 视图
}
</script>

<style scoped>
/* ============================================================
   CSS Grid 全屏布局
   ============================================================ */

.layout-container {
  width: 100vw;
  height: 100vh;
  display: grid;
  grid-template-rows: 40px 1fr;
  overflow: hidden;
  background: var(--bg-primary);
}

/* ---- 标题栏 ---- */
.title-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
  background: linear-gradient(90deg, #0d1b2a 0%, #1b2838 50%, #0d1b2a 100%);
  border-bottom: 1px solid rgba(30, 144, 255, 0.3);
  z-index: 10;
}

.title-text {
  font-size: 18px;
  font-weight: 700;
  letter-spacing: 4px;
  color: #fff;
  text-shadow: 0 0 12px rgba(30, 144, 255, 0.6);
}

.title-actions {
  display: flex;
  gap: 8px;
  align-items: center;
}

.toolbar-btn {
  padding: 4px 14px;
  border: 1px solid rgba(30, 144, 255, 0.4);
  border-radius: 3px;
  background: transparent;
  color: #89c2f0;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s;
}
.toolbar-btn:hover { background: rgba(30, 144, 255, 0.15); }
.toolbar-btn.active { background: rgba(30, 144, 255, 0.3); color: #fff; }

.connection-status {
  margin-left: 12px;
  font-size: 12px;
  color: #ff6b6b;
}
.connection-status.connected { color: #51cf66; }

/* ---- 主内容网格 ---- */
.main-content {
  display: grid;
  grid-template-columns: 3fr 2fr;
  grid-template-rows: 5fr 3fr 2fr;
  gap: 4px;
  padding: 4px;
  min-height: 0;
}

/* 区域定位 */
.sar-panel     { grid-row: 1 / 2; grid-column: 1 / 2; }
.recon-panel   { grid-row: 1 / 2; grid-column: 2 / 3; }
.targets-panel { grid-row: 2 / 3; grid-column: 1 / 2; }
.drones-panel  { grid-row: 3 / 4; grid-column: 1 / 2; }
.charts-panel  { grid-row: 2 / 3; grid-column: 2 / 3; }
.log-panel     { grid-row: 3 / 4; grid-column: 2 / 3; }

/* ---- 通用面板 ---- */
.panel {
  background: rgba(10, 22, 40, 0.85);
  border: 1px solid rgba(30, 144, 255, 0.2);
  border-radius: 4px;
  overflow: hidden;
  min-height: 0;
}

.panel-header {
  padding: 6px 12px;
  font-size: 13px;
  font-weight: 600;
  color: #89c2f0;
  background: rgba(30, 144, 255, 0.1);
  border-bottom: 1px solid rgba(30, 144, 255, 0.15);
}

.placeholder-content {
  padding: 12px;
  color: #5a7a9a;
  font-size: 12px;
}

/* ---- 目标行 ---- */
.target-row {
  display: flex;
  gap: 12px;
  padding: 4px 0;
  font-size: 12px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
}

.badge {
  padding: 0 6px;
  border-radius: 2px;
  font-size: 10px;
  font-weight: 600;
}
.badge-high    { background: rgba(255, 50, 50, 0.3);   color: #ff4d4d; }
.badge-medium  { background: rgba(255, 165, 0, 0.3);   color: #ffa500; }
.badge-low     { background: rgba(255, 255, 0, 0.3);   color: #ff0;     }

/* ---- 无人机卡片网格 ---- */
.drone-cards-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  grid-template-rows: 1fr 1fr;
  gap: 4px;
  padding: 6px;
}

.drone-mini-card {
  padding: 6px 8px;
  border-radius: 3px;
  font-size: 11px;
  border: 1px solid transparent;
}
.drone-mini-card.mother  { border-color: rgba(255, 215, 0, 0.5);  background: rgba(255, 215, 0, 0.06); }
.drone-mini-card.child   { border-color: rgba(30, 144, 255, 0.5); background: rgba(30, 144, 255, 0.06); }
.drone-mini-card.crashed { opacity: 0.4; text-decoration: line-through; }

.drone-id     { color: #fff; font-weight: 600; }
.drone-speed  { color: #89c2f0; margin: 2px 0; }
.drone-status { color: #5a7a9a; }

/* ---- 日志列表 ---- */
.log-list {
  padding: 6px 8px;
  overflow-y: auto;
  max-height: 100%;
  font-size: 11px;
  font-family: 'Consolas', monospace;
  color: #5a7a9a;
}

.log-line {
  padding: 1px 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.03);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.empty-hint {
  color: #3a5a7a;
  font-style: italic;
}
</style>
