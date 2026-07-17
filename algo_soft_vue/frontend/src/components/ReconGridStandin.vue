<!-- ============================================================
  ReconGridStandin.vue — 侦察6宫格占位组件
  第2周将由完整的 ReconGrid.vue 替换
  ============================================================ -->
<template>
  <div class="recon-grid">
    <div
      v-for="cell in 6"
      :key="cell"
      class="recon-cell"
    >
      <div class="cell-label">{{ ['A', 'B', 'C', 'D', 'E', 'F'][cell - 1] }}</div>
      <div class="cell-placeholder">待接入侦察画面</div>
    </div>
  </div>
</template>

<style scoped>
.recon-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  grid-template-rows: repeat(2, 1fr);
  gap: 3px;
  padding: 3px;
  height: 100%;
}

.recon-cell {
  background: rgba(10, 22, 40, 0.6);
  border: 1px solid rgba(30, 144, 255, 0.15);
  border-radius: 2px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  position: relative;
}

.cell-label {
  position: absolute;
  top: 4px;
  left: 6px;
  font-size: 12px;
  font-weight: 600;
  color: rgba(30, 144, 255, 0.6);
}

.cell-placeholder {
  font-size: 11px;
  color: #3a5a7a;
}
</style>
