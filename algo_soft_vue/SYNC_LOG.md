# 项目同步日志 — 动态态势智能感知大屏软件

> 最后更新：**2026-07-29**
> 当前阶段：**人员 B 全部任务完成，可整体提测**

---

## 一、当前进度总览

### 人员 A（可视化大屏前端）
| 周次 | 状态 | 产出 |
|------|------|------|
| 第 1 周 — 项目初始化 + LayoutView + SarCanvas | ✅ 完成 | `LayoutView.vue` `SarCanvas.vue` |
| 第 2 周 — Battlefield3D + ReconGrid + 轨迹动画 | 📅 待做 | `Battlefield3D.vue` `ReconGrid.vue` |
| 第 3 周 — 图例交互 + 组件联动 + 性能优化 | 📅 待做 | — |
| 第 4 周 — 多分辨率适配 + 联调 | 📅 待做 | — |

### 人员 B（数据面板 + 后端）
| 周次 | 状态 | 产出 |
|------|------|------|
| 第 1 周 — FastAPI + WebSocket + DataAggregator + Pinia Store | ✅ 完成 | `server/main.py` `server/engine.py` `server/ws_handler.py` `stores/situation.ts` |
| 第 2 周 — TargetPanels + DroneCards + StatsCharts | ✅ 完成 | `TargetPanels.vue` `DroneCards.vue` `StatsCharts.vue` |
| 第 3 周 — LogPanel + REST API + 后端配置 | ✅ 完成 | `LogPanel.vue` `server/api.py` `server/config.py` |
| 第 4 周 — 全局联调 + 断线重连 + 部署文档 | ✅ 完成 | `README.md` 本文档 |

---

## 二、新增/变更文件（2026-07-29）

### 前端新增
| 文件 | 说明 |
|------|------|
| `components/TargetPanels.vue` | 5 类目标面板（全部/可疑/跟踪中/打击中/高危/已击毁），含状态灯、进度条、脉冲动画 |
| `components/DroneCards.vue` | 8 架无人机状态卡片（4×2网格），母弹金框、子弹蓝框、坠毁遮罩、打击闪烁 |
| `components/StatsCharts.vue` | ECharts 实时图表：威胁分布饼图、无人机状态柱状图、打击进度甘特图 |
| `components/LogPanel.vue` | 实时日志终端：INFO/WARNING/ERROR 级别过滤 + 颜色高亮 + 自动滚动 |
| `stores/config.ts` | UI 配置 Store：3D 切换、图例开关、日志级别、刷新间隔 |
| `api/index.ts` | Axios 实例（baseURL: localhost:8080/api） |
| `api/history.ts` | 历史记录 API 封装 |
| `api/config.ts` | 配置/上传 API 封装 |

### 前端修改
| 文件 | 变更 |
|------|------|
| `views/LayoutView.vue` | 替换内联占位为真实组件 `<TargetPanels>` `<DroneCards>` `<StatsCharts>` `<LogPanel>` |
| `package.json` | 添加 `axios` 依赖 |

### 后端新增
| 文件 | 说明 |
|------|------|
| `server/api.py` | REST API：历史记录 CRUD、SAR 图像上传/获取、系统配置读写、统计摘要 |
| `server/config.py` | 服务端配置单例：主机/端口/WS 间隔/域大小/YOLO 参数 |

### 后端修改
| 文件 | 变更 |
|------|------|
| `server/main.py` | 注册 API 路由 `app.include_router(api_router)` |
| `server/requirements.txt` | 添加 `python-multipart` `setuptools` |

---

## 三、完整项目文件清单

```
algo_soft_vue/
├── frontend/
│   ├── index.html
│   ├── package.json                       # vue3, pinia, three, echarts, axios
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── tsconfig.node.json
│   └── src/
│       ├── main.ts
│       ├── App.vue
│       ├── env.d.ts
│       ├── types/index.ts                 # ⭐ 共用类型
│       ├── stores/
│       │   ├── situation.ts               # 态势数据 Store
│       │   └── config.ts                  # UI 配置 Store
│       ├── composables/
│       │   ├── useWebSocket.ts            # WS 连接 + 断线重连
│       │   └── useCanvasRenderer.ts       # Canvas 渲染引擎
│       ├── api/
│       │   ├── index.ts                   # Axios 实例
│       │   ├── history.ts                 # 历史记录 API
│       │   └── config.ts                  # 配置 API
│       ├── views/LayoutView.vue           # 主布局
│       ├── components/
│       │   ├── SarCanvas.vue              # SAR 态势图
│       │   ├── ReconGridStandin.vue       # 侦察宫格占位
│       │   ├── TargetPanels.vue           # 目标面板 ⭐
│       │   ├── DroneCards.vue             # 无人机卡片 ⭐
│       │   ├── StatsCharts.vue            # 统计图表 ⭐
│       │   └── LogPanel.vue              # 系统日志 ⭐
│       └── assets/styles/global.css
│
├── server/
│   ├── main.py                            # FastAPI 入口 + /ws
│   ├── engine.py                          # DataAggregator（当前为假数据）
│   ├── ws_handler.py                      # WebSocket 广播推送
│   ├── api.py                             # REST API ⭐
│   ├── config.py                          # 服务端配置 ⭐
│   └── requirements.txt
│
├── SYNC_LOG.md                            # 本文件
└── 给B的运行说明.md
```

---

## 四、运行方式

```bash
# 终端 1 — 后端
cd algo_soft_vue/server
pip install -r requirements.txt
python -m uvicorn main:app --host 0.0.0.0 --port 8080

# 终端 2 — 前端
cd algo_soft_vue/frontend
npm install
npm run dev
# → http://localhost:5173
```

---

## 五、待办 & 下一步

### 人员 A 剩余
- [ ] `Battlefield3D.vue` — Three.js 3D 战场（第 2 周）
- [ ] `ReconGrid.vue` — 替换占位（第 2 周）
- [ ] 图例交互 + 组件联动（第 3 周）
- [ ] 多分辨率适配 + 联调（第 4 周）

### 人员 B — 全部完成 ✅
