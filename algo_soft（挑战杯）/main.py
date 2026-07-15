import threading
import time
import os
from PyQt5.QtWidgets import QApplication, QGraphicsView, QGraphicsScene, QGraphicsProxyWidget
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPainter
from data_models import OverallDataBuffer, SituationDataBuffer, DataUpdateSignal
from modules import SituationalAwarenessModule, DroneModule
from ui import ControlPanelUI
from navigation import initialize_targets_from_temporaryversion
from modules import navi_modules
from config import config

# 主程序入口
def main():
    global global_situation_data  # 全局变量

    # 启动 QApplication
    app = QApplication([])

    # 数据模型初始化
    overall_data = OverallDataBuffer()
    situation_data = SituationDataBuffer()
    global_situation_data = situation_data
    signal = DataUpdateSignal()

    # 初始化态势感知模块
    situational_awareness = SituationalAwarenessModule(overall_data, situation_data, signal)
    situational_awareness.target_count = 0
    situational_awareness.max_targets = 3

    # 初始化无人机模块
    drones = [
        DroneModule(i, overall_data, situation_data, signal, config.JING_TARGET, config.DONG_TARGET)
        for i in range(1, 9)
    ]

    # 启动多线程任务
    threading.Thread(target=situational_awareness.detect_objects, daemon=True).start()
    for drone in drones:
        if drone.drone_id == 1:
            threading.Thread(target=drone.investigate_target, daemon=True).start()
        threading.Thread(target=drone.investigate, daemon=True).start()
        if drone.drone_id not in [1, 8]:
            threading.Thread(target=drone.fire_planning, daemon=True).start()

    time.sleep(8)

    # 启动 UI，并使用 QGraphicsView 缩放以适配 1920x1080 屏幕
    control_panel = ControlPanelUI(overall_data, situation_data, signal)
    control_panel.setFixedSize(2560, 1440)  # 保持设计分辨率

    scene = QGraphicsScene()
    proxy = QGraphicsProxyWidget()
    proxy.setWidget(control_panel)
    scene.addItem(proxy)

    view = QGraphicsView(scene)
    view.setRenderHint(QPainter.Antialiasing)
    view.setAlignment(Qt.AlignLeft | Qt.AlignTop)

    # 自动缩放至 1920x1080 屏幕适配
    # scale_factor = min(1920 / 2560, 1080 / 1440)
    # view.setTransform(view.transform().scale(scale_factor, scale_factor))

    view.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    view.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    view.setFrameShape(view.NoFrame)
    view.setWindowFlags(view.windowFlags() | Qt.FramelessWindowHint)
    view.setWindowState(Qt.WindowFullScreen)

    view.show()
    app.exec_()

if __name__ == "__main__":
    main()
