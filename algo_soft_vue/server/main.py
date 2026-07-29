"""
============================================================
server/main.py — FastAPI 入口（人员B 第1周 任务1）
职责：HTTP + WebSocket 双协议服务
============================================================

启动方式：
    cd server
    uvicorn main:app --host 0.0.0.0 --port 8080 --reload
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from engine import DataAggregator
from ws_handler import WSHandler
from api import router as api_router


# ---- 全局单例 ----
ws_handler = WSHandler()
aggregator = DataAggregator()


# ---- 应用生命周期 ----
@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用启动/关闭"""
    # 启动 WebSocket 推送任务
    import asyncio
    task = asyncio.create_task(ws_handler.start_push_loop(aggregator))
    yield
    # 关闭
    ws_handler.stop()
    task.cancel()


app = FastAPI(
    title="动态态势智能感知大屏 — 后端服务",
    version="1.0.0",
    lifespan=lifespan,
)

# ---- CORS（允许前端开发服务器跨域）----
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---- REST 接口 ----
app.include_router(api_router)

@app.get("/")
async def root():
    return {"service": "SituationalAwarenessBackend", "status": "running"}


@app.get("/health")
async def health():
    return {"status": "ok", "clients": len(ws_handler._clients)}


# ---- WebSocket 端点 ----
@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws_handler.connect(ws)
    try:
        while True:
            # 保持连接，可以接收前端发来的控制指令
            data = await ws.receive_text()
            # 后续扩展：处理前端控制指令
            print(f"[WS] 收到客户端消息: {data}")
    except WebSocketDisconnect:
        await ws_handler.disconnect(ws)
    except Exception:
        await ws_handler.disconnect(ws)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8080, reload=True)
