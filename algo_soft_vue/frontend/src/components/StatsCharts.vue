<!-- ============================================================
  StatsCharts.vue — 统计图表（人员B 第2周 任务3）
  功能：威胁等级分布饼图 / 无人机续航柱状图 / 打击进度甘特图
  使用 ECharts 5，每 1 秒刷新
  ============================================================ -->
<template>
  <div class="stats-charts">
    <div class="panel-header">
      统计图表
      <span class="header-badge">{{ refreshLabel }}</span>
    </div>

    <div class="charts-grid">
      <!-- 威胁分布饼图 -->
      <div class="chart-item">
        <div class="chart-title">威胁分布</div>
        <div ref="pieRef" class="chart-box"></div>
      </div>

      <!-- 无人机状态柱状图 -->
      <div class="chart-item">
        <div class="chart-title">无人机状态</div>
        <div ref="barRef" class="chart-box"></div>
      </div>

      <!-- 打击进度甘特图 -->
      <div class="chart-item gantt-full">
        <div class="chart-title">打击进度</div>
        <div ref="ganttRef" class="chart-box"></div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import * as echarts from 'echarts'
import { useSituationStore } from '@/stores/situation'
import { useConfigStore } from '@/stores/config'

const store = useSituationStore()
const configStore = useConfigStore()

// ---- 图表 DOM ----
const pieRef = ref<HTMLDivElement | null>(null)
const barRef = ref<HTMLDivElement | null>(null)
const ganttRef = ref<HTMLDivElement | null>(null)

// ---- ECharts 实例 ----
let pieChart: echarts.ECharts | null = null
let barChart: echarts.ECharts | null = null
let ganttChart: echarts.ECharts | null = null

let timer: ReturnType<typeof setInterval> | null = null

const refreshLabel = computed(() => `每${configStore.chartRefreshInterval / 1000}s刷新`)

// ---- 初始化 ----
onMounted(() => {
  initCharts()
  timer = setInterval(updateCharts, configStore.chartRefreshInterval)
})

onUnmounted(() => {
  pieChart?.dispose()
  barChart?.dispose()
  ganttChart?.dispose()
  if (timer) clearInterval(timer)
})

function initCharts() {
  if (pieRef.value) {
    pieChart = echarts.init(pieRef.value)
  }
  if (barRef.value) {
    barChart = echarts.init(barRef.value)
  }
  if (ganttRef.value) {
    ganttChart = echarts.init(ganttRef.value)
  }
  updateCharts()
}

function updateCharts() {
  updatePie()
  updateBar()
  updateGantt()
}

// ---- 1. 威胁分布饼图 ----
function updatePie() {
  if (!pieChart) return
  const counts = { High: 0, Medium: 0, Low: 0 }
  for (const t of store.targets) {
    if (t.alive) counts[t.dangerLevel]++
  }
  pieChart.setOption({
    tooltip: { trigger: 'item' },
    series: [{
      type: 'pie',
      radius: ['55%', '80%'],
      center: ['50%', '55%'],
      avoidLabelOverlap: false,
      itemStyle: { borderRadius: 3, borderColor: 'rgba(0,0,0,0.6)', borderWidth: 1 },
      label: { show: false },
      emphasis: { label: { show: true, fontSize: 14, fontWeight: 'bold' } },
      data: [
        { value: counts.High,   name: '高危', itemStyle: { color: '#ff4d4d' } },
        { value: counts.Medium, name: '中危', itemStyle: { color: '#ffa500' } },
        { value: counts.Low,    name: '低危', itemStyle: { color: '#ff0' } },
      ],
    }],
  }, true)
}

// ---- 2. 无人机状态柱状图 ----
function updateBar() {
  if (!barChart) return
  const statusMap: Record<string, number> = { '默认扫描': 0, '抵近探查': 0, '正在打击': 0, '坠毁': 0 }
  for (const d of store.drones) {
    statusMap[d.status] = (statusMap[d.status] || 0) + 1
  }
  barChart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: 8, right: 8, top: 8, bottom: 20 },
    xAxis: {
      type: 'category',
      data: ['扫描', '探查', '打击', '坠毁'],
      axisLabel: { color: '#5a7a9a', fontSize: 9 },
      axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } },
    },
    yAxis: {
      type: 'value',
      max: 8,
      minInterval: 1,
      axisLabel: { color: '#5a7a9a', fontSize: 9 },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } },
    },
    series: [{
      type: 'bar',
      data: [
        { value: statusMap['默认扫描'], itemStyle: { color: '#51cf66', borderRadius: [2,2,0,0] } },
        { value: statusMap['抵近探查'], itemStyle: { color: '#ffa500', borderRadius: [2,2,0,0] } },
        { value: statusMap['正在打击'], itemStyle: { color: '#ff4d4d', borderRadius: [2,2,0,0] } },
        { value: statusMap['坠毁'],     itemStyle: { color: '#555',     borderRadius: [2,2,0,0] } },
      ],
      barWidth: '50%',
    }],
  }, true)
}

// ---- 3. 打击进度甘特图 ----
function updateGantt() {
  if (!ganttChart) return
  const strikingTargets = store.targets.filter(
    t => t.alive && t.attackProgress.required > 0
  )

  if (strikingTargets.length === 0) {
    ganttChart.setOption({
      title: { text: '暂无打击任务', left: 'center', top: 'center', textStyle: { color: '#3a5a7a', fontSize: 13 } },
      xAxis: { show: false },
      yAxis: { show: false },
      series: [],
    }, true)
    return
  }

  ganttChart.setOption({
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      formatter: (params: any) => {
        const p = Array.isArray(params) ? params[0] : params
        return `${p.name}<br/>进度: ${p.value} / ${p._total || '?'}`
      },
    },
    grid: { left: 70, right: 16, top: 8, bottom: 8 },
    xAxis: {
      type: 'value',
      max: 100,
      axisLabel: { color: '#5a7a9a', fontSize: 9, formatter: '{value}%' },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.05)' } },
    },
    yAxis: {
      type: 'category',
      data: strikingTargets.map(t => t.id),
      axisLabel: { color: '#c0d0e0', fontSize: 10 },
      axisLine: { lineStyle: { color: 'rgba(255,255,255,0.1)' } },
    },
    series: [{
      type: 'bar',
      data: strikingTargets.map(t => ({
        value: t.attackProgress.required > 0
          ? (t.attackProgress.completed / t.attackProgress.required) * 100
          : 0,
        _total: t.attackProgress.required,
        itemStyle: {
          color: t.attackProgress.completed >= t.attackProgress.required ? '#51cf66' : '#1e90ff',
          borderRadius: [0, 2, 2, 0],
        },
      })),
      barWidth: '40%',
      label: {
        show: true,
        position: 'right',
        color: '#89c2f0',
        fontSize: 10,
        formatter: (p: any) => `${p.data._total || '?'}架`,
      },
    }],
  }, true)
}
</script>

<style scoped>
.stats-charts {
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
  font-size: 10px;
  color: var(--text-muted);
}

/* ---- 图表网格 ---- */
.charts-grid {
  flex: 1;
  display: grid;
  grid-template-columns: 1fr 1fr;
  grid-template-rows: 1fr 1fr;
  gap: 4px;
  padding: 4px;
  min-height: 0;
}

.chart-item {
  display: flex;
  flex-direction: column;
  min-height: 0;
}
.chart-item.gantt-full { grid-column: 1 / -1; }

.chart-title {
  font-size: 10px;
  color: var(--text-muted);
  padding: 2px 8px;
}

.chart-box {
  flex: 1;
  min-height: 0;
}
</style>
