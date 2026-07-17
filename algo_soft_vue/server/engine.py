"""
============================================================
server/engine.py — 数据聚合器（人员B 第1周 任务3）
职责：每 50ms 采集所有模块状态，序列化为 JSON 推送给前端
============================================================

当前版本：第 1 周占位实现（返回模拟数据帧）
后续将集成现有的 modules.py / navigation.py / task.py
"""

import time
import random
import math
from typing import Any


class DataAggregator:
    """
    数据聚合器 — 每 50ms 采集一次所有模块状态

    最终版本将直接读取：
    - SituationDataBuffer (data_models.py)
    - OverallDataBuffer (data_models.py)
    - Config (config.py)
    - DroneModule 各实例状态
    - logging 流
    """

    def __init__(self):
        self._last_collect = 0.0
        self._frame_count = 0

    def collect_frame(self) -> dict[str, Any]:
        """
        采集一帧完整态势数据。
        此处为第 1 周占位：返回 3 个模拟目标 + 8 架模拟无人机。
        """
        self._frame_count += 1
        t = time.time()

        # 模拟角度（让无人机/目标动起来）
        angle = self._frame_count * 0.02
        angle2 = self._frame_count * 0.03 + math.pi / 3

        return {
            "type": "frame",
            "timestamp": t,
            "drones": self._mock_drones(angle),
            "targets": self._mock_targets(angle2),
            "overall": {
                "suspected": ["Target_A"],
                "strike": ["Target_B"],
                "highRisk": ["Target_B"],
                "destroyed": [],
            },
            "log": f"{time.strftime('%H:%M:%S', time.localtime(t))} - INFO - 模拟帧 #{self._frame_count}",
        }

    def _mock_drones(self, angle: float) -> list[dict[str, Any]]:
        drones = []
        for i in range(1, 9):
            is_mother = i in (1, 8)
            base_x = 5 if i <= 4 else 25
            base_y = 10 if i in (1, 2, 5, 6) else 30
            x = base_x + 8 * math.cos(angle + i * 0.8)
            y = base_y + 6 * math.sin(angle + i * 0.8)

            # 生成最近 30 个轨迹点
            traj = []
            for j in range(30):
                aj = angle - (29 - j) * 0.02
                traj.append([
                    round(base_x + 8 * math.cos(aj + i * 0.8), 2),
                    round(base_y + 6 * math.sin(aj + i * 0.8), 2),
                ])

            drones.append({
                "id": i,
                "position": [round(x, 2), round(y, 2), 0.0],
                "speed": round(random.uniform(80, 150), 1),
                "status": "默认扫描" if i != 3 else "抵近探查",
                "trajectory": traj,
                "type": "mother" if is_mother else "child",
            })
        return drones

    def _mock_targets(self, angle: float) -> list[dict[str, Any]]:
        return [
            {
                "id": "Target_A",
                "position": [20 + 3 * math.cos(angle), 25 + 4 * math.sin(angle), 0.0],
                "speed": 45.0,
                "type": "Aircraft",
                "confidence": 0.42,
                "dangerLevel": "Low",
                "category": "侦察巡逻",
                "alive": True,
                "assignedDrones": [],
                "attackProgress": {"required": 2, "completed": 0},
            },
            {
                "id": "Target_B",
                "position": [10 + 5 * math.cos(angle + 1), 15 + 3 * math.sin(angle + 1), 0.0],
                "speed": 82.0,
                "type": "Aircraft",
                "confidence": 0.88,
                "dangerLevel": "High",
                "category": "攻击准备",
                "alive": True,
                "assignedDrones": [6, 7],
                "attackProgress": {"required": 3, "completed": 1},
            },
            {
                "id": "Target_C",
                "position": [30 + 4 * math.cos(angle + 2), 10 + 5 * math.sin(angle + 2), 0.0],
                "speed": 55.0,
                "type": "Aircraft",
                "confidence": 0.65,
                "dangerLevel": "Medium",
                "category": "电子干扰",
                "alive": True,
                "assignedDrones": [],
                "attackProgress": {"required": 2, "completed": 0},
            },
        ]
