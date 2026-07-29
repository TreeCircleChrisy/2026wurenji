"""
============================================================
server/api.py — REST API 接口（人员B 第3周）
职责：历史记录查询、SAR 图像上传/获取、系统配置读写
============================================================
"""

import json
import time
import os
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, Query
from fastapi.responses import JSONResponse, FileResponse
from typing import Optional
from config import server_config

router = APIRouter(prefix="/api", tags=["api"])

# ---- 模拟历史记录存储 ----
_history_store: list[dict] = []
_upload_dir = Path(__file__).parent / "uploads"
_upload_dir.mkdir(exist_ok=True)


# ==============================================================
# 历史记录
# ==============================================================

@router.get("/history")
async def get_history(
    limit: int = Query(default=100, le=500),
    offset: int = Query(default=0, ge=0),
    target_id: Optional[str] = None,
):
    """查询态势历史记录，支持按目标 ID 过滤"""
    records = _history_store
    if target_id:
        records = [r for r in records if r.get("target_id") == target_id]
    records = records[offset : offset + limit]
    return {"total": len(_history_store), "limit": limit, "offset": offset, "records": records}


@router.post("/history/snapshot")
async def save_snapshot():
    """保存当前态势快照（供前端手动触发）"""
    snapshot = {
        "id": f"snap_{int(time.time() * 1000)}",
        "timestamp": time.time(),
        "targets": [],
        "drones": [],
    }
    _history_store.append(snapshot)
    return {"status": "ok", "snapshot_id": snapshot["id"]}


# ==============================================================
# SAR 图像
# ==============================================================

@router.post("/sar/upload")
async def upload_sar_image(file: UploadFile = File(...)):
    """上传 SAR 底图（前端设置页面）"""
    allowed = {".png", ".jpg", ".jpeg", ".bmp", ".tiff"}
    ext = Path(file.filename or "image.png").suffix.lower()
    if ext not in allowed:
        return JSONResponse(status_code=400, content={"error": f"不支持的文件格式: {ext}"})

    filepath = _upload_dir / f"sar_background{ext}"
    content = await file.read()
    filepath.write_bytes(content)
    return {"status": "ok", "path": str(filepath), "size": len(content)}


@router.get("/sar/image")
async def get_sar_image():
    """获取当前 SAR 底图"""
    for ext in (".png", ".jpg", ".jpeg", ".bmp"):
        fp = _upload_dir / f"sar_background{ext}"
        if fp.exists():
            return FileResponse(fp)
    return JSONResponse(status_code=404, content={"error": "未上传 SAR 底图"})


# ==============================================================
# 系统配置
# ==============================================================

@router.get("/config")
async def get_config():
    """获取当前系统配置"""
    return {
        "domain_size_km": server_config.DOMAIN_SIZE_KM,
        "sar_image_width": server_config.SAR_IMAGE_WIDTH,
        "sar_image_height": server_config.SAR_IMAGE_HEIGHT,
        "ws_push_interval_ms": int(server_config.WS_PUSH_INTERVAL * 1000),
        "yolo_conf_threshold": server_config.YOLO_CONF_THRESHOLD,
    }


@router.patch("/config")
async def update_config(updates: dict):
    """部分更新系统配置（运行时生效）"""
    allowed_keys = {"YOLO_CONF_THRESHOLD", "WS_PUSH_INTERVAL"}
    for key, value in updates.items():
        if key in allowed_keys and hasattr(server_config, key):
            setattr(server_config, key, value)
    return {"status": "ok"}


# ==============================================================
# 统计摘要
# ==============================================================

@router.get("/stats/summary")
async def get_summary():
    """获取当前态势统计摘要"""
    return {
        "total_targets": 0,
        "high_risk": 0,
        "destroyed": 0,
        "active_drones": 8,
        "crashed_drones": 0,
        "scan_progress_pct": 0,
    }
