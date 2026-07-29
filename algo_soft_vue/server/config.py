"""
============================================================
server/config.py — 服务端配置（人员B）
============================================================
"""

import os

class ServerConfig:
    """FastAPI 服务端全局配置"""

    # --- 服务 ---
    HOST: str = os.getenv("SERVE_HOST", "0.0.0.0")
    PORT: int = int(os.getenv("SERVE_PORT", "8080"))

    # --- WebSocket ---
    WS_PUSH_INTERVAL: float = 0.05  # 50ms/帧
    WS_MAX_CLIENTS: int = 10

    # --- 仿真 ---
    DOMAIN_SIZE_KM: int = 40
    SAR_IMAGE_WIDTH: int = 1000
    SAR_IMAGE_HEIGHT: int = 1000
    SIM_DELTA_TIME: float = 0.1

    # --- 算法目录 ---
    @property
    def algo_dir(self) -> str:
        return os.path.abspath(
            os.path.join(os.path.dirname(__file__), '..', '..', 'algo_soft（挑战杯）')
        )

    # --- YOLOv5 ---
    YOLO_WEIGHTS: str = os.getenv("YOLO_WEIGHTS", "dota.pt")
    YOLO_CONF_THRESHOLD: float = 0.5


server_config = ServerConfig()
