from PyQt5.QtCore import Qt, QTimer, QSize, QPointF
from PyQt5.QtWidgets import (QApplication, QMainWindow, QLabel, QPushButton, 
                            QListWidget, QVBoxLayout, QHBoxLayout, QWidget, 
                            QSplitter, QTextEdit, QScrollArea, QGridLayout,
                            QFrame, QListWidgetItem, QFileDialog, QSizePolicy,
                            QGroupBox, QMessageBox)
from PyQt5.QtGui import (QPixmap, QTextCursor, QPainter, QPen, QImage, 
                         QFont, QColor, QIcon, QBrush, QLinearGradient)
import time
import logging
import os
import cv2
import tempfile
from collections import defaultdict

from config import config
from detect_self import detect_self_once

# 全局样式配置
class StyleConfig:
    # 主色调 - 深蓝色系（专业、可靠）
    PRIMARY_COLOR = "#1A365D"
    SECONDARY_COLOR = "#2C5282"
    ACCENT_COLOR = "#3182CE"
    
    # 功能色
    DANGER_COLOR = "#E53E3E"
    WARNING_COLOR = "#ED8936"
    SUCCESS_COLOR = "#38A169"
    INFO_COLOR = "#4299E1"
    
    # 中性色
    DARK_BACKGROUND = "#171923"
    CARD_BACKGROUND = "rgba(30, 41, 59, 180)"
    TEXT_PRIMARY = "#E2E8F0"
    TEXT_SECONDARY = "#A0AEC0"
    BORDER_COLOR = "rgba(79, 209, 197, 100)"
    
    # 字体
    FONT_FAMILY = "'SimHei', 'Microsoft YaHei', sans-serif"
    FONT_SIZE_SMALL = "14px"
    FONT_SIZE_MEDIUM = "16px"
    FONT_SIZE_LARGE = "18px"
    FONT_SIZE_XLARGE = "22px"

def cv2_to_qpixmap(cv_img):
    """将OpenCV格式的图片转换为QPixmap"""
    cv_img = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)  # 转换为 RGB 格式
    height, width, channel = cv_img.shape
    bytes_per_line = 3 * width
    q_image = QImage(cv_img.data, width, height, bytes_per_line, QImage.Format_RGB888).rgbSwapped()
    return q_image


class CanvasLabel(QLabel):
    """自定义图像标签，用于绘制无人机轨迹和目标框"""
    def __init__(self, text=""):
        super().__init__(text)
        self.drone_points = {}  # 当前无人机位置点 {drone_id: (x,y)}
        self.trajectory_lines = defaultdict(list)  # 轨迹线 {drone_id: [(x1,y1), (x2,y2)...]}
        self.boxes = []  # 存储目标框的坐标信息
        self.actual_size = QSize(0, 0)  # 记录实际显示尺寸
        self.setAlignment(Qt.AlignCenter)

    def update_drone_positions(self, situation_data):
        """更新无人机位置和轨迹数据"""
        self.drone_points.clear()
        
        for drone_id in situation_data.drone_positions:
            x, y = situation_data.drone_positions.get(drone_id)[0], situation_data.drone_positions.get(drone_id)[1]
            self.drone_points[drone_id] = (x, y)
            
            # 限制轨迹长度，保持性能
            self.trajectory_lines[drone_id].append((x, y))
            # if len(self.trajectory_lines[drone_id]) > 100:  # 只保留最近100个点
            #     self.trajectory_lines[drone_id].pop(0)
        
        self.update()

    def set_boxes(self, boxes):
        self.boxes = boxes
        self.update()

    def resizeEvent(self, event):
        self.actual_size = self.size()
        super().resizeEvent(event)    

    def paintEvent(self, event):
        super().paintEvent(event)
        if self.pixmap() and not self.pixmap().isNull():
            painter = QPainter(self)
            painter.setRenderHint(QPainter.Antialiasing)  # 抗锯齿
            
            # 绘制轨迹线
            for drone_id, points in self.trajectory_lines.items():
                if len(points) > 1:
                    # 母弹和子弹用不同颜色轨迹
                    if drone_id in [1, 8]:  # 母弹
                        pen = QPen(QColor("#FFD700"), 2, Qt.DashLine)
                    else:  # 子弹
                        pen = QPen(QColor("#4FC3F7"), 2, Qt.DashLine)
                    
                    painter.setPen(pen)
                    qpoints = [QPointF(x, y) for x, y in points]
                    painter.drawPolyline(qpoints)

            # 绘制目标框
            target_pen = QPen(QColor(StyleConfig.DANGER_COLOR), 2)
            target_pen.setStyle(Qt.SolidLine)
            painter.setPen(target_pen)
            for x, y, width, height in self.boxes:
                # 添加半透明填充
                brush = QBrush(QColor(229, 62, 62, 30))  # 红色半透明
                painter.setBrush(brush)
                painter.drawRect(int(x), int(y), int(width), int(height))

            # 绘制无人机位置
            for drone_id, (x, y) in self.drone_points.items():
                if drone_id in [1, 8]:  # 母弹
                    painter.setPen(QPen(QColor("#FFD700"), 4))
                    painter.setBrush(QBrush(QColor("#FFD700")))
                    painter.drawEllipse(int(x-5), int(y-5), 10, 10)  # 稍大一些
                else:  # 子弹
                    painter.setPen(QPen(QColor("#4FC3F7"), 3))
                    painter.setBrush(QBrush(QColor("#4FC3F7")))
                    painter.drawEllipse(int(x-4), int(y-4), 8, 8)


class HistoryWindow(QWidget):
    """历史记录窗口"""
    def __init__(self, overall_history, situation_history):
        super().__init__()
        self.setWindowTitle("历史记录")
        self.setGeometry(200, 200, 800, 600)
        self.setup_ui(overall_history, situation_history)
        
    def setup_ui(self, overall_history, situation_history):
        main_layout = QVBoxLayout(self)
        
        # 标题
        title_label = QLabel("系统历史记录")
        title_label.setStyleSheet(f"""
            font-size: 20px;
            font-weight: bold;
            color: {StyleConfig.TEXT_PRIMARY};
            margin: 10px 0;
        """)
        main_layout.addWidget(title_label)
        
        # 分割面板
        splitter = QSplitter(Qt.Vertical)
        
        # 总体数据历史
        overall_frame = QFrame()
        overall_frame.setStyleSheet(f"background-color: {StyleConfig.CARD_BACKGROUND}; border-radius: 8px;")
        overall_layout = QVBoxLayout(overall_frame)
        
        overall_title = QLabel("总体数据历史")
        overall_title.setStyleSheet(f"color: {StyleConfig.ACCENT_COLOR}; font-weight: bold; padding: 5px;")
        overall_layout.addWidget(overall_title)
        
        self.overall_list = QListWidget()
        self.overall_list.setStyleSheet(f"""
            background-color: rgba(0, 0, 0, 30);
            color: {StyleConfig.TEXT_SECONDARY};
            border: 1px solid {StyleConfig.BORDER_COLOR};
            border-radius: 5px;
            padding: 5px;
        """)
        overall_layout.addWidget(self.overall_list)
        
        # 态势数据历史
        situation_frame = QFrame()
        situation_frame.setStyleSheet(f"background-color: {StyleConfig.CARD_BACKGROUND}; border-radius: 8px;")
        situation_layout = QVBoxLayout(situation_frame)
        
        situation_title = QLabel("态势数据历史")
        situation_title.setStyleSheet(f"color: {StyleConfig.ACCENT_COLOR}; font-weight: bold; padding: 5px;")
        situation_layout.addWidget(situation_title)
        
        self.situation_list = QListWidget()
        self.situation_list.setStyleSheet(f"""
            background-color: rgba(0, 0, 0, 30);
            color: {StyleConfig.TEXT_SECONDARY};
            border: 1px solid {StyleConfig.BORDER_COLOR};
            border-radius: 5px;
            padding: 5px;
        """)
        situation_layout.addWidget(self.situation_list)
        
        splitter.addWidget(overall_frame)
        splitter.addWidget(situation_frame)
        splitter.setSizes([300, 300])
        
        main_layout.addWidget(splitter)
        
        # 填充数据
        for snapshot in overall_history:
            self.overall_list.addItem(str(snapshot))
        for snapshot in situation_history:
            self.situation_list.addItem(str(snapshot))


class ControlPanelUI(QMainWindow):
    """全屏控制面板主界面类"""
    def __init__(self, overall_data, situation_data, signal):
        super().__init__()
        self.set_background()
        self.overall_data = overall_data
        self.situation_data = situation_data
        self.signal = signal
        self.setWindowTitle("全屏控制面板")

        # 日志相关属性
        self.log_file_position = 0
        self.log_file_last_modified = 0
        
        # 初始化定时器
        self.setup_refresh_timer()
        
        # 侦察区域图片路径存储
        self.recon_image_paths = {'A': "", 'B': "", 'C': "", 'D': "", 'E': "", 'F': ""}
        
        # 初始化UI
        self.init_ui()
        self.showFullScreen()
        
    def paintEvent(self, event):
        super().paintEvent(event)
        # 绘制背景图，添加渐变遮罩增强文字可读性
        bg_pixmap = QPixmap("D:/刘天驰/750项目/代码/algo_soft/images/e2AX3x4JYn.jpg")
        painter = QPainter(self)
        
        # 绘制原始背景
        painter.drawPixmap(self.rect(), bg_pixmap)
        
        # 添加渐变遮罩
        gradient = QLinearGradient(0, 0, 0, self.height())
        gradient.setColorAt(0, QColor(0, 0, 0, 40))   # 顶部透明度低
        gradient.setColorAt(1, QColor(0, 0, 0, 80))   # 底部透明度高
        painter.fillRect(self.rect(), QBrush(gradient))

    def set_background(self):
        self.setStyleSheet(f"""
            QMainWindow {{
                border: none;
                background-color: {StyleConfig.DARK_BACKGROUND};
            }}
        """)

    def setup_refresh_timer(self):
        """设置刷新定时器"""
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.refresh_drone_display)
        self.refresh_timer.start(1000)  # 1秒刷新一次
        
        self.log_refresh_timer = QTimer()
        self.log_refresh_timer.timeout.connect(self.update_log_display)
        self.log_refresh_timer.start(1000)  # 1秒刷新一次日志

    def refresh_drone_display(self):
        """更新无人机位置显示"""
        if hasattr(self, 'sar_label'):
            self.sar_label.update_drone_positions(self.situation_data)
            self.sar_label.update()

    def create_floating_legend(self):
        """创建浮动图例，增强用户理解"""
        legend = QGroupBox(self.sar_label)
        legend.setTitle("图例说明")
        legend.setGeometry(20, 20, 220, 200)
        legend.setStyleSheet(f"""
            QGroupBox {{
                background-color: rgba(26, 54, 93, 180);
                color: {StyleConfig.TEXT_PRIMARY};
                border: 1px solid {StyleConfig.ACCENT_COLOR};
                border-radius: 8px;
                font-size: 16px;
                margin-top: 25px;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                subcontrol-position: top center;
                padding: 4px 10px;
                font-family: "SimSun";
                font-size: 18px;
                font-weight: bold;
                color: {StyleConfig.TEXT_PRIMARY};
            }}
        """)

        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        # 无人机图例
        drone_layout = QHBoxLayout()
        drone_dot = QLabel("🔵 🟡")
        drone_dot.setFixedWidth(100)
        drone_dot.setAlignment(Qt.AlignCenter)
        drone_label = QLabel("无人机位置")
        drone_label.setStyleSheet(f"color: {StyleConfig.TEXT_PRIMARY}; font-size: 14px;")
        drone_layout.addWidget(drone_dot)
        drone_layout.addWidget(drone_label)
        layout.addLayout(drone_layout)

        # 目标边框图例
        box_pixmap = QPixmap(24, 24)
        box_pixmap.fill(Qt.transparent)
        painter = QPainter(box_pixmap)
        pen = QPen(QColor(StyleConfig.DANGER_COLOR), 2)
        painter.setPen(pen)
        painter.drawRect(2, 2, 20, 20)
        painter.end()

        box_label = QLabel()
        box_label.setPixmap(box_pixmap)
        box_label.setFixedWidth(100)
        box_label.setAlignment(Qt.AlignCenter)
        
        box_caption = QLabel("目标锁定框")
        box_caption.setStyleSheet(f"color: {StyleConfig.TEXT_PRIMARY}; font-size: 14px;")
        
        box_layout = QHBoxLayout()
        box_layout.addWidget(box_label)
        box_layout.addWidget(box_caption)
        layout.addLayout(box_layout)

        # 母弹轨迹图例
        line_pixmap = QPixmap(80, 6)
        line_pixmap.fill(Qt.transparent)
        painter = QPainter(line_pixmap)
        pen = QPen(QColor("#FFD700"), 2, Qt.DashLine)
        painter.setPen(pen)
        painter.drawLine(0, 3, 80, 3)
        painter.end()

        line_label = QLabel()
        line_label.setPixmap(line_pixmap)
        line_label.setFixedWidth(100)
        line_label.setAlignment(Qt.AlignCenter)
        
        line_caption = QLabel("母弹轨迹")
        line_caption.setStyleSheet(f"color: {StyleConfig.TEXT_PRIMARY}; font-size: 14px;")
        
        line_layout = QHBoxLayout()
        line_layout.addWidget(line_label)
        line_layout.addWidget(line_caption)
        layout.addLayout(line_layout)

        # 子弹轨迹图例
        blue_pixmap = QPixmap(80, 6)
        blue_pixmap.fill(Qt.transparent)
        painter = QPainter(blue_pixmap)
        pen = QPen(QColor("#4FC3F7"), 2, Qt.DashLine)
        painter.setPen(pen)
        painter.drawLine(0, 3, 80, 3)
        painter.end()

        blue_label = QLabel()
        blue_label.setPixmap(blue_pixmap)
        blue_label.setFixedWidth(100)
        blue_label.setAlignment(Qt.AlignCenter)
        
        blue_caption = QLabel("子弹轨迹")
        blue_caption.setStyleSheet(f"color: {StyleConfig.TEXT_PRIMARY}; font-size: 14px;")
        
        blue_layout = QHBoxLayout()
        blue_layout.addWidget(blue_label)
        blue_layout.addWidget(blue_caption)
        layout.addLayout(blue_layout)

        legend.setLayout(layout)
        self.legend_overlay = legend
        legend.show()

    def init_ui(self):
        # 主布局
        main_splitter = QSplitter(Qt.Vertical)
        main_splitter.setStyleSheet("QSplitter::handle { background-color: rgba(79, 195, 247, 50); }")
        
        # 上半部分：图像显示区
        upper_splitter = QSplitter(Qt.Horizontal)
        upper_splitter.setStyleSheet("QSplitter::handle { background-color: rgba(79, 195, 247, 50); }")

        # 左侧：SAR图像
        sar_frame = QFrame()
        sar_frame.setFrameShape(QFrame.Box)
        sar_frame.setStyleSheet(f"border: 1px solid {StyleConfig.BORDER_COLOR}; border-radius: 8px;")
        sar_layout = QVBoxLayout()

        # SAR图像标签
        self.sar_label = CanvasLabel("双击加载SAR图像")
        self.sar_label.setAlignment(Qt.AlignCenter)
        self.sar_label.setStyleSheet(f"""
            border: 2px solid {StyleConfig.SECONDARY_COLOR};
            border-radius: 8px;
            font-size: 20px;
            color: {StyleConfig.TEXT_PRIMARY};
            background-color: rgba(0, 0, 0, 40);
        """)
        sar_frame.setFixedHeight(config.IMAGE_Y)
        sar_frame.setFixedWidth(config.IMAGE_X)
        self.sar_label.mouseDoubleClickEvent = self.load_sar_image  # 绑定双击事件

        sar_layout.addWidget(self.sar_label)
        sar_frame.setLayout(sar_layout)
        
        # 创建图例
        self.create_floating_legend()

        # 右侧：侦察区域
        recon_frame = QFrame()
        recon_frame.setFrameShape(QFrame.Box)
        recon_frame.setStyleSheet(f"border: 1px solid {StyleConfig.BORDER_COLOR}; border-radius: 8px;")
        
        # 侦察区域布局
        recon_layout = QGridLayout()
        recon_layout.setSpacing(10)
        recon_layout.setContentsMargins(10, 10, 10, 10)
        
        # 初始化侦察区域标签
        self.recon_labels = {}
        self.recon_title_labels = {}
        self.recon_status_labels = {}
        self.zone_drone_map = {'A': 2, 'B': 3, 'C': 4, 'D': 5, 'E': 6, 'F': 7}

        for zone in ['A', 'B', 'C', 'D', 'E', 'F']:
            # 区域标题
            title_label = QLabel(f"探查子弹画面{1 + ord(zone) - ord('A')}")
            title_label.setFixedHeight(30)
            title_label.setAlignment(Qt.AlignCenter)
            title_label.setStyleSheet(f"""
                font-family: 'SimSun', '宋体', serif;
                font-weight: bold;
                font-size: 16px;
                color: #4FC3F7;
                background-color: rgba(26, 54, 93, 100);
                border-radius: 5px;
                padding: 3px;
            """)
            self.recon_title_labels[zone] = title_label

            # 无人机状态
            status = self.situation_data.drone_status.get(self.zone_drone_map[zone], "未知")
            status_label = QLabel(f"状态：{status}")
            status_label.setFixedHeight(25)
            status_label.setAlignment(Qt.AlignCenter)
            status_label.setStyleSheet(f"""
                font-family: 'SimSun', '宋体', serif;
                font-size: 14px;
                color: {StyleConfig.TEXT_SECONDARY};
                background-color: rgba(26, 54, 93, 80);
                border-radius: 5px;
                padding: 2px;
            """)
            self.recon_status_labels[zone] = status_label

            # 图像显示
            img_label = QLabel(f"侦察区域{zone}\n(双击加载图像)")
            img_label.setFixedSize(400, 400)
            
            img_label.setFrameStyle(QFrame.Box)
            img_label.setAlignment(Qt.AlignCenter)
            img_label.setStyleSheet(f"""
                border: 2px solid {StyleConfig.SECONDARY_COLOR};
                border-radius: 8px;
                color: {StyleConfig.TEXT_PRIMARY};
                background-color: rgba(0, 0, 0, 40);
                font-size: 16px;
            """)
            img_label.mouseDoubleClickEvent = lambda event, z=zone: self.load_recon_image(z)
            img_label.setToolTip(f"双击加载{zone}区域图像")
            self.recon_labels[zone] = img_label

            
            # 垂直布局组合：添加拉伸项让部件居中
            vbox = QVBoxLayout()
            vbox.setSpacing(5)
            vbox.addStretch()  # 顶部拉伸
            vbox.addWidget(title_label)
            vbox.addWidget(status_label)
            vbox.addWidget(img_label)
            vbox.addStretch()  # 底部拉伸
            
            # 包裹布局
            wrapper = QWidget()
            wrapper.setLayout(vbox)
            # 设置尺寸策略：水平方向扩展以填充单元格
            wrapper.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

            # 放入网格（原有逻辑不变）
            row = 0 if zone in ['A', 'B', 'C'] else 1
            col = ['A', 'B', 'C', 'D', 'E', 'F'].index(zone) % 3
            recon_layout.addWidget(wrapper, row, col, alignment=Qt.AlignCenter)

        recon_frame.setLayout(recon_layout)

        # 添加到上半部分割器
        upper_splitter.addWidget(sar_frame)
        upper_splitter.addWidget(recon_frame)
        upper_splitter.setSizes([int(self.width()*0.6), int(self.width()*0.4)])

        # 下半部分：数据展示区
        lower_widget = QWidget()
        lower_layout = QHBoxLayout()
        lower_widget.setStyleSheet(f"background-color: rgba(26, 54, 93, 60); border-radius: 8px;")

        # 左侧：数据列表
        # list_scroll = QScrollArea()
        # list_scroll.setStyleSheet("background-color: transparent;")
        list_container = QWidget()
        list_container.setStyleSheet("background-color: transparent;")
        list_layout = QGridLayout(list_container)  # 直接将布局设为list_container的布局
        list_layout.setVerticalSpacing(10)
        list_layout.setHorizontalSpacing(10)
        list_layout.setContentsMargins(10, 10, 10, 10)

        

        # 设置列表样式
        list_style = f"""
            QListWidget {{
                background-color: rgba(0, 0, 0, 40);
                color: {StyleConfig.TEXT_PRIMARY};
                border: 1px solid {StyleConfig.BORDER_COLOR};
                border-radius: 6px;
                padding: 5px;
                font-size: 14px;
            }}
            QListWidget::item {{
                padding: 3px;
                border-bottom: 1px solid rgba(79, 195, 247, 20);
            }}
            QListWidget::item:selected {{
                background-color: rgba(49, 130, 206, 50);
                color: white;
            }}
        """
        
        def init_list_widget():
            list_widget = QListWidget()
            # 垂直方向：最小高度自适应内容，最大高度限制为200（可根据需求调整）
            list_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.MinimumExpanding)
            list_widget.setMaximumHeight(200)  # 限制最大高度，避免内容过多时挤占其他区域
            list_widget.setStyleSheet(list_style)
            return list_widget

        # 初始化列表部件
        self.suspected_list_widget = init_list_widget()
        self.strike_list_widget = init_list_widget()
        self.high_risk_list_widget = init_list_widget()
        # self.destroyed_list_widget = init_list_widget()
        self.category_list_widget = init_list_widget()
        # self.drone_status_list_widget = init_list_widget()
        self.position_list_widget = init_list_widget()

        # 设置标签样式
        label_style = f"""
            color: {StyleConfig.TEXT_PRIMARY};
            font-weight: bold;
            font-size: 16px;
            padding: 5px;
            background-color: rgba(26, 54, 93, 100);
            border-radius: 5px;
        """

        # 应用样式
        self.suspected_list_widget.setStyleSheet(list_style)
        self.strike_list_widget.setStyleSheet(list_style)
        self.high_risk_list_widget.setStyleSheet(list_style)
        # self.destroyed_list_widget.setStyleSheet(list_style)
        self.category_list_widget.setStyleSheet(list_style)
        # self.drone_status_list_widget.setStyleSheet(list_style)
        self.position_list_widget.setStyleSheet(list_style)

        # 布局分配
        # 修改布局：目标位置与上方目标栏同层，无人机状态跨列填充
        list_layout.addWidget(QLabel("可疑目标"), 0, 0)
        list_layout.itemAtPosition(0, 0).widget().setStyleSheet(label_style)
        list_layout.addWidget(self.suspected_list_widget, 1, 0)

        list_layout.addWidget(QLabel("待探查目标"), 0, 1)
        list_layout.itemAtPosition(0, 1).widget().setStyleSheet(label_style)
        list_layout.addWidget(self.strike_list_widget, 1, 1)

        list_layout.addWidget(QLabel("持续跟踪目标"), 0, 2)
        list_layout.itemAtPosition(0, 2).widget().setStyleSheet(label_style)
        list_layout.addWidget(self.high_risk_list_widget, 1, 2)

        # list_layout.addWidget(QLabel("危险目标"), 0, 3)
        # list_layout.itemAtPosition(0, 3).widget().setStyleSheet(label_style)
        # list_layout.addWidget(self.destroyed_list_widget, 1, 3)

        list_layout.addWidget(QLabel("目标行为类别"), 0, 3)
        list_layout.itemAtPosition(0, 3).widget().setStyleSheet(label_style)
        list_layout.addWidget(self.category_list_widget, 1, 3)
        

        # ========== 目标位置栏上移 ==========
        list_layout.addWidget(QLabel("目标状态"), 0, 4)  # 标签与上方目标同属第0行
        list_layout.itemAtPosition(0, 4).widget().setStyleSheet(label_style)
        list_layout.addWidget(self.position_list_widget, 1, 4)  # 列表与上方目标同属第1行
        # 取消固定宽度，让布局自动分配
        # self.position_list_widget.setFixedWidth(400)

        # ========== 无人机状态栏下移并跨列 ==========
        # 无人机状态卡片容器
        self.drone_cards = {}  # drone_id -> card QFrame
        self.drone_status_layout = QGridLayout()
        self.drone_status_layout.setSpacing(10)
        self.drone_status_layout.setContentsMargins(5, 5, 5, 5)

        self.drone_status_grid = QWidget()
        self.drone_status_grid.setLayout(self.drone_status_layout)

        # 放入主布局
        list_layout.addWidget(QLabel("无人机状态"), 2, 0, 1, 5)
        list_layout.addWidget(self.drone_status_grid, 3, 0, 1, 5)
        self.position_list_widget.setFixedWidth(600)
        self.drone_cards = {}  # drone_id -> QFrame

        for drone_id in [1, 2, 3, 4, 5, 6, 7, 8]:
            card = QFrame()
            card.setFixedSize(400, 40)

            layout = QHBoxLayout(card)
            layout.setContentsMargins(10, 5, 10, 5)
            layout.setSpacing(15)

            name = QLabel()
            status = QLabel()
            pos = QLabel()

            layout.addWidget(name)
            layout.addWidget(status)
            layout.addWidget(pos)

            # 存储组件引用用于后续刷新
            card._label_name = name
            card._label_status = status
            card._label_pos = pos

            self.drone_cards[drone_id] = card

        list_container.setLayout(list_layout)
        # list_scroll.setWidget(list_container)
        # lower_layout.addWidget(list_scroll, 70)
        lower_layout.addWidget(list_container, 60)

        # 右侧：状态面板和操作按钮
        right_panel = QFrame()
        right_panel.setStyleSheet(f"background-color: rgba(26, 54, 93, 80); border-radius: 8px;")
        right_layout = QVBoxLayout()
        right_layout.setContentsMargins(10, 10, 10, 10)
        right_layout.setSpacing(10)
        
        # 状态文本框
        status_label = QLabel("系统日志")
        status_label.setStyleSheet(f"color: {StyleConfig.TEXT_PRIMARY}; font-weight: bold; font-size: 16px;")
        right_layout.addWidget(status_label)
        
        self.status_text = QTextEdit()
        self.status_text.setReadOnly(True)
        self.status_text.setStyleSheet(f"""
            background-color: rgba(0, 0, 0, 40);
            color: {StyleConfig.TEXT_SECONDARY};
            border: 1px solid {StyleConfig.BORDER_COLOR};
            border-radius: 6px;
            padding: 5px;
            font-family: Consolas, monospace;
            font-size: 14px;
        """)
        right_layout.addWidget(self.status_text, 75)
        
        # 按钮区域
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        
        self.log_btn = QPushButton("刷新日志")
        self.exit_btn = QPushButton("退出系统")
        
        # 按钮样式
        button_style = f"""
            QPushButton {{
                padding: 8px;
                font-size: 14px;
                font-weight: bold;
                border-radius: 6px;
                background-color: {StyleConfig.SECONDARY_COLOR};
                color: {StyleConfig.TEXT_PRIMARY};
            }}
            QPushButton:hover {{
                background-color: {StyleConfig.ACCENT_COLOR};
            }}
            QPushButton:pressed {{
                background-color: {StyleConfig.PRIMARY_COLOR};
            }}
        """
        
        self.log_btn.setStyleSheet(button_style)
        self.exit_btn.setStyleSheet(button_style + f"background-color: {StyleConfig.DANGER_COLOR};")
        
        # 信号连接
        self.log_btn.clicked.connect(self.load_log_to_status)
        self.exit_btn.clicked.connect(self.close_application)
        
        btn_layout.addWidget(self.log_btn)
        btn_layout.addWidget(self.exit_btn)
        right_layout.addLayout(btn_layout, 15)
        
        right_panel.setLayout(right_layout)
        lower_layout.addWidget(right_panel, 30)
        
        lower_widget.setLayout(lower_layout)

        # 组合主布局
        main_splitter.addWidget(upper_splitter)
        main_splitter.addWidget(lower_widget)
        main_splitter.setSizes([int(self.height()*0.65), int(self.height()*0.35)])
        self.setCentralWidget(main_splitter)

        # 数据更新定时器
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_all_data)
        self.timer.start(200)
        
        self.signal.update_signal.connect(self.update_all_data, Qt.QueuedConnection)

    def load_sar_image(self, event):
        """加载SAR图像"""
        filename, _ = QFileDialog.getOpenFileName(
            self, 
            "选择SAR图像", 
            "", 
            "图像文件 (*.png *.jpg *.bmp)"
        )
        if filename:
            try:
                pixmap = QPixmap(filename)
                scaled_pixmap = pixmap.scaled(
                    self.sar_label.size(), 
                    Qt.KeepAspectRatio, 
                    Qt.SmoothTransformation
                )
                self.sar_label.setPixmap(scaled_pixmap)
                self.sar_label.setText("")
                
                # 初始化所有未加载的侦察区域
                for zone in ['A', 'B', 'C', 'D', 'E', 'F']:
                    if not self.recon_image_paths[zone]:
                        self.recon_image_paths[zone] = filename
                        self.start_realtime_refresh(zone)
                
                logging.info(f"已加载地图图像: {filename}")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"无法加载图像:\n{str(e)}")

    def load_recon_image(self, zone: str):
        """加载侦察区域图像"""
        filename, _ = QFileDialog.getOpenFileName(
            self,
            f"选择{zone}区域图像",
            self.recon_image_paths[zone],
            "图像文件 (*.png *.jpg *.bmp)"
        )
        if filename:
            self.recon_image_paths[zone] = filename
            self.start_realtime_refresh(zone)

    def start_realtime_refresh(self, zone: str):
        """启动实时刷新线程"""
        def refresh_images():
            try:
                image_path = self.recon_image_paths[zone]
                img = cv2.imread(image_path)
                
                if img is None:
                    logging.error(f"无法读取图像: {image_path}")
                    return

                while True:
                    drone_id = self.zone_drone_map[zone]
                    if drone_id not in self.situation_data.drone_positions:
                        time.sleep(0.5)
                        continue
                    
                    # 获取无人机位置并计算裁剪区域
                    x, y = self.situation_data.drone_positions[drone_id][0], self.situation_data.drone_positions[drone_id][1]
                    x = x * 10000 / 1000
                    y = y * 10000 / 1000
                    
                    h, w = img.shape[:2]
                    crop_w, crop_h = 500, 500

                    # 计算裁剪坐标，确保在图像范围内
                    x1 = max(0, int(x - crop_w // 2))
                    y1 = max(0, int(y - crop_h // 2))
                    x2 = min(w, x1 + crop_w)
                    y2 = min(h, y1 + crop_h)
                    
                    # 调整边缘情况
                    if x2 - x1 < crop_w:
                        x1 = max(0, x2 - crop_w)
                    if y2 - y1 < crop_h:
                        y1 = max(0, y2 - crop_h)
                    
                    crop_img = img[y1:y2, x1:x2]
                    
                    # 临时文件处理
                    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp_file:
                        temp_crop_path = tmp_file.name
                        cv2.imwrite(temp_crop_path, crop_img)

                    # 目标检测
                    _, _, _, _, _, _, im0 = detect_self_once(temp_crop_path)

                    # 清理临时文件
                    try:
                        os.remove(temp_crop_path)
                    except Exception as e:
                        logging.warning(f"临时文件删除失败: {e}")
                    
                    # 显示结果
                    q_image = cv2_to_qpixmap(im0)
                    pixmap = QPixmap.fromImage(q_image)
                    scaled_pixmap = pixmap.scaled(
                        self.recon_labels[zone].size(),
                        Qt.KeepAspectRatio,
                        Qt.SmoothTransformation
                    )
                    
                    # 在主线程中更新UI
                    self.recon_labels[zone].setPixmap(scaled_pixmap)
                    self.recon_labels[zone].setText("")
                    
                    time.sleep(0.01)
                    
            except Exception as e:
                logging.error(f"{zone}区域图像刷新失败: {str(e)}")

        # 启动线程
        from threading import Thread
        refresh_thread = Thread(target=refresh_images, daemon=True)
        refresh_thread.start()

    def close_application(self):
        """安全关闭程序"""
        reply = QMessageBox.question(
            self,
            "确认退出",
            "确定要关闭系统吗？",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.timer.stop()
            QApplication.quit()

    # 日志功能
    def load_log_to_status(self):
        """加载日志到状态框"""
        try:
            log_path = os.path.abspath('system_log')
            with open(log_path, 'r', encoding='utf-8') as f:
                content = f.read()
                self.status_text.setPlainText(content)
                self.status_text.moveCursor(QTextCursor.End)
        except FileNotFoundError:
            self.status_text.setPlainText(f"日志文件不存在：\n{log_path}")
        except Exception as e:
            self.status_text.setPlainText(f"读取日志失败：\n{str(e)}")

    def update_log_display(self):
        """实时更新日志显示"""
        try:
            log_path = os.path.abspath('system_log')
            if not os.path.exists(log_path):
                return
                
            current_modified = os.path.getmtime(log_path)
            current_size = os.path.getsize(log_path)

            # 处理日志文件被截断的情况
            if current_size < self.log_file_position:
                self.log_file_position = 0
                
            # 无修改则跳过
            if current_modified == self.log_file_last_modified and current_size == self.log_file_position:
                return
            
            with open(log_path, 'r', encoding='utf-8') as f:
                f.seek(self.log_file_position)
                new_content = f.read()
                self.log_file_position = f.tell()
                self.log_file_last_modified = current_modified

                if new_content:
                    self.status_text.moveCursor(QTextCursor.End)
                    self.status_text.insertPlainText(new_content)
                    self.status_text.moveCursor(QTextCursor.End)
                    
        except Exception as e:
            logging.error(f"日志更新失败: {e}")

    # 数据更新
    def update_all_data(self):
        """更新所有数据显示"""
        # 清空列表
        self.suspected_list_widget.clear()
        self.strike_list_widget.clear()
        self.high_risk_list_widget.clear()
        # self.destroyed_list_widget.clear()
        self.category_list_widget.clear()
        # self.drone_status_list_widget.clear()
        self.position_list_widget.clear()

        # 目标优先级映射
        priority_mapping = {
            "destroyed_targets": 1,
            "strike_targets": 2,
            "high_risk_targets": 3,
            "suspected_targets": 4,
        }
        
        # 构建目标优先级
        target_priorities = {}
        for target in self.overall_data.destroyed_targets:
            target_priorities[target] = "destroyed_targets"
        for target in self.overall_data.strike_targets:
            target_priorities[target] = target_priorities.get(target, "strike_targets")
        for target in self.overall_data.high_risk_targets:
            target_priorities[target] = target_priorities.get(target, "high_risk_targets")
        for target in self.overall_data.suspected_targets:
            target_priorities[target] = target_priorities.get(target, "suspected_targets")

        # 更新目标列表
        def add_target_item(list_widget, targets, priority_key):
            for target in targets:
                if target_priorities.get(target) == priority_key:
                    item = QListWidgetItem(target)
                    # 根据优先级设置不同颜色
                    if priority_key == "high_risk_targets":
                        item.setForeground(QColor(StyleConfig.DANGER_COLOR))
                    elif priority_key == "strike_targets":
                        item.setForeground(QColor(StyleConfig.WARNING_COLOR))
                    elif priority_key == "suspected_targets":
                        item.setForeground(QColor(StyleConfig.INFO_COLOR))
                    else:
                        item.setForeground(QColor(StyleConfig.TEXT_SECONDARY))
                    
                    list_widget.addItem(item)

        add_target_item(self.suspected_list_widget, self.overall_data.suspected_targets, "suspected_targets")
        add_target_item(self.strike_list_widget, self.overall_data.strike_targets, "strike_targets")
        add_target_item(self.high_risk_list_widget, self.overall_data.high_risk_targets, "high_risk_targets")
        # add_target_item(self.destroyed_list_widget, self.overall_data.destroyed_targets, "destroyed_targets")

        for target, position in self.situation_data.target_positions.items():
            category = self.situation_data.target_category.get(target, "未知")
            item_text = (f"{target}: 行为类别 {category}")
            list_item = QListWidgetItem(item_text)
            # 根据目标类型设置颜色
            if target in self.overall_data.high_risk_targets:
                list_item.setForeground(QColor(StyleConfig.DANGER_COLOR))
            elif target in self.overall_data.strike_targets:
                list_item.setForeground(QColor(StyleConfig.WARNING_COLOR))
            else:
                list_item.setForeground(QColor(StyleConfig.TEXT_PRIMARY))

            self.category_list_widget.addItem(list_item)

        # 更新目标状态列表
        for target, position in self.situation_data.target_positions.items():
            speed = self.situation_data.target_speeds.get(target, "未知")
            type_ = self.situation_data.target_types.get(target, "未知")
            confidence = self.situation_data.target_confidences.get(target, "未知")
            # category = self.situation_data.target_category.get(target, "未知")
            value = self.situation_data.target_values.get(target, "未知")
            
            item_text = (f"{target}: 类型 {type_}, 位置 "
                        f"{position[0]:.1f},{position[1]:.1f}, ")
                        #f"行为类别 {category}"#)
            
            item = QListWidgetItem(item_text)
            
            # 根据目标类型设置颜色
            if target in self.overall_data.high_risk_targets:
                item.setForeground(QColor(StyleConfig.DANGER_COLOR))
            elif target in self.overall_data.strike_targets:
                item.setForeground(QColor(StyleConfig.WARNING_COLOR))
                
            self.position_list_widget.addItem(item)

        # 更新目标框
        self.update_target_boxes()
        self.sar_label.update_drone_positions(self.situation_data)

        mother_ids = [1, 8]
        child_ids = [i for i in range(2, 8)]  # 子弹2~7

        # 统一排列顺序（两个母弹 + 六个子弹）
        ordered_ids = [1, 2, 3, 4, 8, 5, 6, 7]

        # 一行显示 4 个（1 母 + 3 子）
        col_limit = 4
        row = 0
        col = 0

        for drone_id in ordered_ids:
            if drone_id not in self.situation_data.drone_status:
                continue

            # 获取卡片，没有就创建
            if drone_id not in self.drone_cards:
                card = QFrame()
                card.setFixedSize(400, 40)

                layout = QHBoxLayout(card)
                layout.setContentsMargins(10, 5, 10, 5)
                layout.setSpacing(15)

                name = QLabel()
                status = QLabel()
                pos = QLabel()

                layout.addWidget(name)
                layout.addWidget(status)
                layout.addWidget(pos)

                card._label_name = name
                card._label_status = status
                card._label_pos = pos

                self.drone_cards[drone_id] = card
            else:
                card = self.drone_cards[drone_id]

            # 获取数据并更新
            drone_type = "母弹" if drone_id in mother_ids else "子弹"
            drone_num = 1 if drone_id == 1 else (2 if drone_id == 8 else drone_id - 1)
            status = self.situation_data.drone_status[drone_id]
            speed = self.situation_data.drone_speeds[drone_id]
            position = self.situation_data.drone_positions[drone_id]

            card._label_name.setText(f"{drone_type}{drone_num}")
            card._label_status.setText(f"{speed:.1f} m/s")
            card._label_pos.setText(f"位置: ({position[0]:.1f}, {position[1]:.1f})")
            # 设置居中对齐
            card._label_name.setAlignment(Qt.AlignCenter)
            card._label_status.setAlignment(Qt.AlignCenter)
            card._label_pos.setAlignment(Qt.AlignCenter)

            # 设置字体颜色为白色（通过样式表）
            white_style = "color: white;"
            card._label_name.setStyleSheet(white_style)
            card._label_status.setStyleSheet(white_style)
            card._label_pos.setStyleSheet(white_style)

            # 设置颜色
            if drone_type == "母弹":
                border_color = "#ffd700"
            else:
                border_color = "#00bfff"

            if "异常" in status:
                border_color = "#ff4d4d"
            elif "警告" in status:
                border_color = "#ffa500"

            card.setStyleSheet(f"""
                QFrame {{
                    background-color: rgba(30, 41, 59, 180);
                    border: 2px solid {border_color};
                    border-radius: 6px;
                }}
            """)

            # 只添加一次
            if self.drone_status_layout.indexOf(card) == -1:
                self.drone_status_layout.addWidget(card, row, col)

            # 自动换行
            col += 1
            if col >= col_limit:
                row += 1
                col = 0

        
        # 更新侦察区域状态
        for zone in ['A', 'B', 'C', 'D', 'E', 'F']:
            drone_id = self.zone_drone_map[zone]
            status = self.situation_data.drone_status.get(drone_id, "未知")
            self.recon_status_labels[zone].setText(f"无人机状态：{status}")
            
            # 根据状态设置颜色
            if "扫描" or "默认扫描" in status:
                self.recon_status_labels[zone].setStyleSheet(f"""
                    font-family: 'SimSun', '宋体', serif;
                    font-size: 16px;
                    color: {StyleConfig.SUCCESS_COLOR};
                    background-color: rgba(26, 54, 93, 80);
                    border-radius: 5px;
                """)
            elif "抵近探查" in status:
                self.recon_status_labels[zone].setStyleSheet(f"""
                    font-family: 'SimSun', '宋体', serif;
                    font-size: 16px;
                    color: {StyleConfig.WARNING_COLOR};
                    background-color: rgba(26, 54, 93, 80);
                    border-radius: 5px;
                """)
            elif "正在打击" in status:
                self.recon_status_labels[zone].setStyleSheet(f"""
                    font-family: 'SimSun', '宋体', serif;
                    font-size: 16px;
                    color: {StyleConfig.DANGER_COLOR};
                    background-color: rgba(26, 54, 93, 80);
                    border-radius: 5px;
                """)
        # 自动滚动到最新项（所有列表）
        self.suspected_list_widget.scrollToBottom()
        self.strike_list_widget.scrollToBottom()
        self.high_risk_list_widget.scrollToBottom()
        # self.destroyed_list_widget.scrollToBottom()
        self.category_list_widget.scrollToBottom()
        # self.drone_status_list_widget.scrollToBottom()
        self.position_list_widget.scrollToBottom()

    def update_target_boxes(self):
        """更新目标框显示"""
        if not self.sar_label.pixmap():
            return
        
        boxes = []
        for target in self.overall_data.all_targets:
            if target in self.situation_data.target_positions:
                x, y = self.situation_data.target_positions[target][0], self.situation_data.target_positions[target][1]
                # 添加目标框（30x30像素）
                boxes.append((x-15, y-15, 30, 30))
        
        self.sar_label.set_boxes(boxes)