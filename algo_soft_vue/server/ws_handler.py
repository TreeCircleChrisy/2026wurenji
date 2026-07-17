"""
============================================================
server/ws_handler.py — WebSocket 推送处理器（人员B 第1周）
职责：按 50ms 间隔推送数据帧给所有连接的 WebSocket 客户端
============================================================
"""

import asyncio
import json
import time
from fastapi import WebSocket, WebSocketDisconnect


class WSHandler:
    """管理所有 WebSocket 连接，广播推送数据帧"""

    def __init__(self):
        self._clients: set[WebSocket] = set()
        self._running = False
        self._task: asyncio.Task | None = None  # type: ignore[valid-type]

    async def connect(self, ws: WebSocket) -> None:
        await ws.accept()
        self._clients.add(ws)
        print(f"[WS] 客户端连接 (共 {len(self._clients)} 个)")

    async def disconnect(self, ws: WebSocket) -> None:
        self._clients.discard(ws)
        print(f"[WS] 客户端断开 (共 {len(self._clients)} 个)")

    async def broadcast(self, data: dict) -> None:
        """向所有连接客户端广播 JSON 数据"""
        if not self._clients:
            return

        payload = json.dumps(data, ensure_ascii=False)
        dead: list[WebSocket] = []
        for ws in self._clients:
            try:
                await ws.send_text(payload)
            except Exception:
                dead.append(ws)

        for ws in dead:
            await self.disconnect(ws)

    async def start_push_loop(self, aggregator, interval: float = 0.05) -> None:
        """
        启动推送循环
        每 interval 秒从 aggregator 采集一帧 → 广播给所有客户端
        """
        self._running = True
        print(f"[WS] 推送循环启动 (间隔 {int(interval * 1000)}ms)")

        while self._running:
            try:
                frame = aggregator.collect_frame()
                await self.broadcast(frame)
            except Exception as e:
                print(f"[WS] 推送异常: {e}")

            await asyncio.sleep(interval)

    def stop(self) -> None:
        self._running = False
