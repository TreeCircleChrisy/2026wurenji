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
        <TargetPanels />
      </section>

      <!-- ---------- 左下达2：无人机状态卡片 ×8 ---------- -->
      <section class="panel drones-panel">
        <DroneCards />
      </section>

      <!-- ---------- 右下1：统计图表 ---------- -->
      <section class="panel charts-panel">
        <StatsCharts />
      </section>

      <!-- ---------- 右下2：系统日志 ---------- -->
      <section class="panel log-panel">
        <LogPanel />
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
import TargetPanels from '@/components/TargetPanels.vue'
import DroneCards from '@/components/DroneCards.vue'
import StatsCharts from '@/components/StatsCharts.vue'
import LogPanel from '@/components/LogPanel.vue'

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

.empty-hint {
  color: #3a5a7a;
  font-style: italic;
}
</style>
