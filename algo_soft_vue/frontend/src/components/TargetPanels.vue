<!-- ============================================================
  TargetPanels.vue — 5 类目标面板（人员B 第2周 任务1）
  功能：可疑目标 / 待探查 / 跟踪中 / 行为类别 / 目标状态详情
  ============================================================ -->
<template>
  <div class="target-panels">
    <div class="panel-header">
      目标列表
      <span class="header-badge">{{ totalCount }}</span>
    </div>

    <!-- 分类标签 -->
    <div class="tabs">
      <button
        v-for="tab in tabs"
        :key="tab.key"
        :class="['tab-btn', { active: activeTab === tab.key }]"
        @click="activeTab = tab.key"
      >
        {{ tab.label }}
        <span class="tab-count">{{ tab.count }}</span>
      </button>
    </div>

    <!-- 目标列表 -->
    <div class="target-list" ref="listRef">
      <div
        v-for="target in filteredTargets"
        :key="target.id"
        :class="['target-item', { selected: selectedId === target.id }]"
        @click="selectTarget(target.id)"
      >
        <!-- 状态标识灯 -->
        <div :class="['status-dot', statusColor(target)]" :title="targetStatus(target)">
          <span class="pulse" v-if="target.dangerLevel === 'High' && target.alive"></span>
        </div>

        <!-- 信息 -->
        <div class="target-info">
          <div class="target-id">
            {{ target.id }}
            <span :class="['badge', `badge-${target.dangerLevel.toLowerCase()}`]">
              {{ target.dangerLevel }}
            </span>
          </div>
          <div class="target-meta">
            <span>{{ target.category }}</span>
            <span>·</span>
            <span>置信 {{ (target.confidence * 100).toFixed(0) }}%</span>
            <span>·</span>
            <span>{{ target.speed }}m/s</span>
          </div>
        </div>

        <!-- 分配无人机 -->
        <div class="assigned-drones" v-if="target.assignedDrones.length">
          <span
            v-for="did in target.assignedDrones"
            :key="did"
            :class="['drone-tag', did === 1 || did === 8 ? 'mother' : 'child']"
          >
            {{ did }}
          </span>
        </div>

        <!-- 进度条 -->
        <div class="progress-bar" v-if="target.attackProgress.required > 0">
          <div
            class="progress-fill"
            :style="{ width: progressPct(target) + '%' }"
            :class="progressPct(target) >= 100 ? 'done' : ''"
          ></div>
        </div>
      </div>

      <p v-if="filteredTargets.length === 0" class="empty-hint">
        {{ emptyMessage }}
      </p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useSituationStore } from '@/stores/situation'
import type { TargetState } from '@/types'

const store = useSituationStore()

// ---- 标签页 ----
const activeTab = ref('all')
const selectedId = ref<string | null>(null)

const tabs = computed(() => [
  { key: 'all',       label: '全部',    count: store.targets.length },
  { key: 'suspected', label: '可疑',    count: store.overall.suspected.length },
  { key: 'tracking',  label: '跟踪中',   count: store.targets.filter(t => t.confidence < 1 && t.alive).length },
  { key: 'strike',    label: '打击中',   count: store.overall.strike.length },
  { key: 'highRisk',  label: '高危',    count: store.overall.highRisk.length },
  { key: 'destroyed', label: '已击毁',   count: store.overall.destroyed.length },
])

const totalCount = computed(() => store.targets.length)

// ---- 过滤 ----
const filteredTargets = computed(() => {
  switch (activeTab.value) {
    case 'suspected':
      return store.targets.filter(t => store.overall.suspected.includes(t.id))
    case 'tracking':
      return store.targets.filter(t => t.confidence < 1 && t.alive)
    case 'strike':
      return store.targets.filter(t => store.overall.strike.includes(t.id))
    case 'highRisk':
      return store.targets.filter(t => store.overall.highRisk.includes(t.id))
    case 'destroyed':
      return store.targets.filter(t => store.overall.destroyed.includes(t.id))
    default:
      return store.targets
  }
})

const emptyMessage = computed(() => {
  const map: Record<string, string> = {
    all: '暂无目标',
    suspected: '无可疑目标',
    tracking: '无跟踪中目标',
    strike: '无打击中目标',
    highRisk: '无高危目标',
    destroyed: '无已击毁目标',
  }
  return map[activeTab.value] || '暂无数据'
})

// ---- 工具方法 ----
function statusColor(t: TargetState): string {
  if (!t.alive) return 'destroyed'
  if (store.overall.strike.includes(t.id)) return 'striking'
  if (t.dangerLevel === 'High') return 'danger'
  if (t.dangerLevel === 'Medium') return 'warning'
  return 'normal'
}

function targetStatus(t: TargetState): string {
  if (!t.alive) return '已击毁'
  if (store.overall.strike.includes(t.id)) return '打击中'
  if (t.confidence === 1) return '已确认'
  if (t.confidence > 0) return '探查中'
  return '可疑'
}

function progressPct(t: TargetState): number {
  if (!t.attackProgress.required) return 0
  return Math.round((t.attackProgress.completed / t.attackProgress.required) * 100)
}

function selectTarget(id: string) {
  selectedId.value = selectedId.value === id ? null : id
  // 后续可 emit 事件联动 SAR 图定位
}
</script>

<style scoped>
.target-panels {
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

/* ---- 标签 ---- */
.tabs {
  display: flex;
  gap: 2px;
  padding: 4px 6px;
  overflow-x: auto;
  border-bottom: 1px solid var(--border-color);
}

.tab-btn {
  padding: 3px 10px;
  border: none;
  border-radius: 3px;
  background: transparent;
  color: var(--text-muted);
  font-size: 11px;
  cursor: pointer;
  white-space: nowrap;
  transition: all 0.15s;
}
.tab-btn:hover { background: rgba(30, 144, 255, 0.1); }
.tab-btn.active { background: rgba(30, 144, 255, 0.2); color: #fff; }

.tab-count {
  margin-left: 4px;
  font-size: 10px;
  opacity: 0.6;
}

/* ---- 列表 ---- */
.target-list {
  flex: 1;
  overflow-y: auto;
  padding: 4px 6px;
}

.target-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 8px;
  border-radius: 4px;
  border: 1px solid transparent;
  cursor: pointer;
  transition: all 0.15s;
  margin-bottom: 2px;
}
.target-item:hover { background: rgba(30, 144, 255, 0.08); }
.target-item.selected { border-color: rgba(30, 144, 255, 0.5); background: rgba(30, 144, 255, 0.12); }

/* 状态灯 */
.status-dot {
  width: 8px; height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
  position: relative;
}
.status-dot.normal    { background: #51cf66; }
.status-dot.warning   { background: #ffa500; }
.status-dot.danger    { background: #ff4d4d; }
.status-dot.striking  { background: #ff0; }
.status-dot.destroyed { background: #555; }

.pulse {
  position: absolute;
  inset: -3px;
  border-radius: 50%;
  border: 1px solid #ff4d4d;
  animation: pulse-ring 1.2s ease-out infinite;
}
@keyframes pulse-ring {
  0% { transform: scale(1); opacity: 1; }
  100% { transform: scale(2.5); opacity: 0; }
}

/* 信息 */
.target-info { flex: 1; min-width: 0; }
.target-id { font-size: 12px; font-weight: 600; color: #fff; display: flex; align-items: center; gap: 6px; }
.target-meta { font-size: 10px; color: var(--text-muted); margin-top: 1px; display: flex; gap: 4px; }

/* 徽章 */
.badge {
  padding: 0 5px; border-radius: 2px; font-size: 9px; font-weight: 600; line-height: 16px;
}
.badge-high   { background: rgba(255,50,50,0.25);   color: #ff4d4d; }
.badge-medium { background: rgba(255,165,0,0.25);   color: #ffa500; }
.badge-low    { background: rgba(255,255,0,0.2);    color: #ff0;    }

/* 分配无人机标签 */
.assigned-drones {
  display: flex;
  gap: 3px;
}
.drone-tag {
  width: 20px; height: 18px;
  font-size: 10px; line-height: 18px; text-align: center;
  border-radius: 3px;
}
.drone-tag.mother { background: rgba(255,215,0,0.3); color: #ffd700; }
.drone-tag.child  { background: rgba(30,144,255,0.3); color: #1e90ff; }

/* 进度条 */
.progress-bar {
  width: 50px; height: 4px;
  background: rgba(255,255,255,0.1);
  border-radius: 2px;
  overflow: hidden;
  flex-shrink: 0;
}
.progress-fill {
  height: 100%;
  background: #1e90ff;
  border-radius: 2px;
  transition: width 0.3s;
}
.progress-fill.done { background: #51cf66; }

.empty-hint { color: #3a5a7a; font-style: italic; font-size: 12px; padding: 12px; text-align: center; }
</style>
