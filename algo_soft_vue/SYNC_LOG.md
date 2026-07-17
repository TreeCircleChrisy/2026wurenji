# 项目同步日志 — 动态态势智能感知大屏软件

> 最后更新：**2026-07-17**
> 当前阶段：**第 1 周完成，进入第 2 周**

---

## 一、当前进度总览

### 人员 A（可视化大屏前端）— 第 1 周 ✅ 完成

| 任务 | 状态 | 产出文件 |
|------|------|----------|
| Vue 3 + Vite 项目初始化 | ✅ | `package.json` `vite.config.ts` `tsconfig.json` |
| CSS Grid 全屏布局 | ✅ | [src/views/LayoutView.vue](algo_soft_vue/frontend/src/views/LayoutView.vue) |
| Canvas 2D 底图加载 + 基础绘制框架 | ✅ | [src/components/SarCanvas.vue](algo_soft_vue/frontend/src/components/SarCanvas.vue) |
| 全局 TypeScript 类型定义 | ✅ | [src/types/index.ts](algo_soft_vue/frontend/src/types/index.ts) |
| Pinia Store（基础版） | ✅ | [src/stores/situation.ts](algo_soft_vue/frontend/src/stores/situation.ts) |
| WebSocket 连接管理 + 断线重连 | ✅ | [src/composables/useWebSocket.ts](algo_soft_vue/frontend/src/composables/useWebSocket.ts) |
| Canvas 渲染器（坐标映射+绘制方法） | ✅ | [src/composables/useCanvasRenderer.ts](algo_soft_vue/frontend/src/composables/useCanvasRenderer.ts) |

### 人员 B（数据面板 + 后端）— 第 1 周 🔧 骨架已搭，待 B 接手

| 任务 | 状态 | 产出文件 |
|------|------|----------|
| FastAPI 项目搭建 | 🔧 骨架 | [server/main.py](algo_soft_vue/server/main.py) |
| WebSocket 协议实现 | 🔧 骨架 | [server/ws_handler.py](algo_soft_vue/server/ws_handler.py) |
| DataAggregator 数据采集器 | 🔧 假数据 | [server/engine.py](algo_soft_vue/server/engine.py) |
| Pinia Store 设计 | 🔧 基础版 | [src/stores/situation.ts](algo_soft_vue/frontend/src/stores/situation.ts) |
| TargetPanels / DroneCards / StatsCharts | ❌ 未开始 | — |

---

## 二、项目目录结构快照

```
algo_soft_vue/
├── frontend/                              # Vue 3 前端
│   ├── index.html
│   ├── package.json                       # vue3, pinia, three, echarts
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── tsconfig.node.json
│   └── src/
│       ├── main.ts                        # 入口 → Pinia → App
│       ├── App.vue                        # 根组件
│       ├── env.d.ts                       # TS 类型声明
│       ├── types/index.ts                 # ⭐ 共用类型：DroneState, TargetState, DataFrame
│       ├── stores/situation.ts            # 🔧 Pinia Store（B 后续接管）
│       ├── composables/
│       │   ├── useWebSocket.ts            # WS 连接 + 自动重连（3s间隔）
│       │   └── useCanvasRenderer.ts       # Canvas 引擎（domain→pixel, 网格, 无人机, 目标）
│       ├── views/LayoutView.vue           # ★ 第1周：CSS Grid 全屏布局
│       ├── components/
│       │   ├── SarCanvas.vue              # ★ 第1周：SAR 态势图 Canvas
│       │   └── ReconGridStandin.vue       # 侦察6宫格占位（第2周替换）
│       └── assets/styles/global.css       # 深色大屏主题
│
├── server/                                # FastAPI 后端
│   ├── main.py                            # 🔧 入口 /ws 端点
│   ├── engine.py                          # 🔧 DataAggregator（当前为假数据）
│   ├── ws_handler.py                      # 🔧 WS 广播推送（50ms间隔）
│   └── requirements.txt
│
├── algo_soft（挑战杯）/                    # 现有算法（不变）
│   ├── modules.py                         # 态势感知 + 无人机全生命周期
│   ├── navigation.py                      # 飞行器物理引擎 + Dubin路径规划
│   ├── task.py                            # 遗传算法弹目匹配
│   ├── detect_self.py                     # YOLOv5 目标检测
│   ├── data_models.py                     # 双缓冲区数据模型
│   ├── config.py                          # 全局配置（40km域）
│   └── ui.py                              # 原版 PyQt5 界面（1141行）
│
└── 动态态势智能感知大屏软件-重构方案.md      # 重构总方案
```

---

## 三、环境信息

| 项目 | 版本/路径 |
|------|----------|
| **Node.js** | v22.23.1（2026-07-17 新装） |
| **npm** | 随 Node.js |
| **Python** | 3.14.4 |
| **关键包** | numpy 2.4.6, PyQt5 5.15.11, pygame-ce 2.5.7, fastapi 0.139.2, uvicorn 0.51.0, easydubins 1.3.1, ultralytics 8.4.95, opencv-python 5.0.0.93 |
| **工作目录** | `d:\hhy中二梦想时刻\2026挑战杯\` |

---

## 四、如何启动

### 后端（模拟数据）
```bash
cd algo_soft_vue/server
python -m uvicorn main:app --host 0.0.0.0 --port 8080
# 看到 "[WS] 推送循环启动 (间隔 50ms)" 即成功
```

### 前端
```bash
cd algo_soft_vue/frontend
npm install        # 首次
npm run dev        # → http://localhost:5173
```

### 两个都启动后
- 前端右上角显示 "● 已连接"（绿色）
- SAR 地图出现 3 个目标框 + 8 架无人机运动 + 尾迹
- 左侧面板出现目标列表和无人机卡片
- 右下日志区滚动输出

---

## 五、当前问题 & 待办

| # | 问题 | 负责 | 状态 |
|---|------|------|------|
| 1 | `engine.py` 为假数据，需接入真实 `modules.py` | 人员 B | 🔧 待做 |
| 2 | `stores/situation.ts` 需人员 B 确认并完善 | 人员 B | 🔧 待确认 |
| 3 | YOLOv5 子模块导入缺少 `setuptools`（已解决） | — | ✅ |
| 4 | 原版 `pygame` 不兼容 Python 3.14，改用 `pygame-ce`（API 一致） | — | ✅ |
| 5 | `ReconGridStandin.vue` 是占位，第 2 周替换为真实组件 | 人员 A | 📅 第2周 |
| 6 | `Battlefield3D.vue` Three.js 3D 战场 | 人员 A | 📅 第2周 |

---

## 六、WebSocket 数据帧格式（已约定）

```json
{
  "type": "frame",
  "timestamp": 1704067200.123,
  "drones": [{
    "id": 1,
    "position": [x, y, z],
    "speed": 120.0,
    "status": "默认扫描|抵近探查|正在打击|坠毁",
    "trajectory": [[x,y], ...],
    "type": "mother|child"
  }],
  "targets": [{
    "id": "Target_1",
    "position": [x, y, z],
    "speed": 45.0,
    "type": "Aircraft",
    "confidence": 0.85,
    "dangerLevel": "Low|Medium|High",
    "category": "攻击准备",
    "alive": true,
    "assignedDrones": [6, 7],
    "attackProgress": {"required": 2, "completed": 1}
  }],
  "overall": {
    "suspected": [],
    "strike": [],
    "highRisk": [],
    "destroyed": []
  },
  "log": "时间 - 级别 - 消息"
}
```

发送频率：**50ms/帧**

---

## 七、下一步计划

### 人员 A — 第 2 周
- [ ] `Battlefield3D.vue` — Three.js 3D 战场
- [ ] `ReconGrid.vue` — 替换占位，6 宫格真实侦察画面
- [ ] 无人机轨迹动画与目标框实时更新

### 人员 B — 第 2 周
- [ ] `TargetPanels.vue` — 5 类目标列表
- [ ] `DroneCards.vue` — 8 架无人机状态卡片
- [ ] `StatsCharts.vue` — ECharts 图表集成

---

*此文件在每次工作后更新，用于下次快速恢复上下文。*
