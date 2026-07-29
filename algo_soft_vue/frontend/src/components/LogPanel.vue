<!-- ============================================================
  LogPanel.vue — 实时日志组件（人员B 第3周 任务1）
  功能：级别过滤 + ERROR 红色高亮 + WARNING 橙色高亮 + 自动滚动
  ============================================================ -->
<template>
  <div class="log-panel">
    <div class="panel-header">
      系统日志
      <div class="header-right">
        <span class="log-count">{{ filteredLogs.length }}/{{ store.logs.length }}</span>
        <div class="filter-btns">
          <button
            v-for="lvl in levels"
            :key="lvl"
            :class="['filter-btn', { active: activeFilter === lvl }]"
            @click="activeFilter = lvl"
          >
            {{ lvl === 'ALL' ? '全部' : lvl }}
          </button>
        </div>
        <button class="auto-scroll-btn" :class="{ on: autoScroll }" @click="toggleAutoScroll">
          ↓
        </button>
      </div>
    </div>

    <div class="log-list" ref="listRef" @wheel="onWheel">
      <div
        v-for="(log, i) in filteredLogs"
        :key="i"
        :class="['log-line', levelClass(log)]"
      >
        <span class="log-index">{{ i + 1 }}</span>
        <span class="log-text">{{ log }}</span>
      </div>
      <p v-if="filteredLogs.length === 0" class="empty-hint">暂无日志</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, nextTick, watch } from 'vue'
import { useSituationStore } from '@/stores/situation'

const store = useSituationStore()

// ---- 过滤 ----
const levels = ['ALL', 'INFO', 'WARNING', 'ERROR'] as const
const activeFilter = ref<'ALL' | 'INFO' | 'WARNING' | 'ERROR'>('ALL')

const filteredLogs = computed(() => {
  if (activeFilter.value === 'ALL') return store.logs
  return store.logs.filter(l => l.toUpperCase().includes(activeFilter.value))
})

// ---- 自动滚动 ----
const listRef = ref<HTMLDivElement | null>(null)
const autoScroll = ref(true)

function scrollToBottom() {
  nextTick(() => {
    const el = listRef.value
    if (el) el.scrollTop = el.scrollHeight
  })
}

// 新日志到达时自动滚到底部
watch(
  () => store.logs.length,
  () => { if (autoScroll.value) scrollToBottom() }
)

// 用户手动滚动时暂停自动滚动
function onWheel() {
  // 只要用户往上滚，就暂停；滚到底部自动恢复
}

function toggleAutoScroll() {
  autoScroll.value = !autoScroll.value
  if (autoScroll.value) scrollToBottom()
}

// ---- 高亮 ----
function levelClass(log: string): string {
  const upper = log.toUpperCase()
  if (upper.includes('ERROR') || upper.includes('ERR')) return 'log-error'
  if (upper.includes('WARNING') || upper.includes('WARN')) return 'log-warn'
  if (upper.includes('打击') || upper.includes('击毁') || upper.includes('坠毁')) return 'log-critical'
  return ''
}
</script>

<style scoped>
.log-panel {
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

.header-right {
  display: flex;
  gap: 6px;
  align-items: center;
}

.log-count {
  font-size: 10px;
  color: var(--text-muted);
}

.filter-btns {
  display: flex;
  gap: 2px;
}
.filter-btn {
  padding: 1px 8px;
  border: 1px solid rgba(30,144,255,0.3);
  border-radius: 3px;
  background: transparent;
  color: var(--text-muted);
  font-size: 10px;
  cursor: pointer;
  transition: all 0.15s;
}
.filter-btn:hover { background: rgba(30,144,255,0.1); }
.filter-btn.active { background: rgba(30,144,255,0.25); color: #fff; }

.auto-scroll-btn {
  width: 22px; height: 22px;
  border: 1px solid rgba(255,255,255,0.15);
  border-radius: 3px;
  background: transparent;
  color: var(--text-muted);
  font-size: 12px;
  cursor: pointer;
  line-height: 1;
  transition: all 0.15s;
}
.auto-scroll-btn.on { color: #51cf66; border-color: rgba(81,207,102,0.5); }

/* ---- 日志列表 ---- */
.log-list {
  flex: 1;
  overflow-y: auto;
  padding: 4px 8px;
  font-family: 'Consolas', 'Courier New', monospace;
  font-size: 11px;
  line-height: 1.5;
}

.log-line {
  display: flex;
  gap: 8px;
  padding: 1px 4px;
  border-radius: 2px;
  white-space: nowrap;
}
.log-line:hover { background: rgba(255,255,255,0.03); }

.log-index {
  color: #2a4a6a;
  flex-shrink: 0;
  text-align: right;
  min-width: 28px;
  font-size: 10px;
  user-select: none;
}

.log-text {
  color: #5a7a9a;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* 高亮 */
.log-error    { background: rgba(255, 50, 50, 0.08);  } .log-error .log-text    { color: #ff6b6b; }
.log-warn     { background: rgba(255, 165, 0, 0.05);  } .log-warn .log-text     { color: #ffb347; }
.log-critical { background: rgba(255, 255, 0, 0.05);  } .log-critical .log-text { color: #ffe066; }

.empty-hint { color: #3a5a7a; font-style: italic; font-size: 12px; padding: 12px; text-align: center; }
</style>
