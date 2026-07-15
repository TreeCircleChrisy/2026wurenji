# data_models.py
# 含总体数据缓冲区与态势数据缓冲区及历史记录，存放各类目标清单、目标与无人机的状态
from PyQt5.QtCore import QObject, pyqtSignal
from collections import defaultdict

class DataUpdateSignal(QObject):
    update_signal = pyqtSignal()  # 数据更新信号
    history_signal = pyqtSignal()  # 历史记录显示信号

# 总体数据缓冲区，记录各类目标及子弹属性
class OverallDataBuffer:
    def __init__(self):
        self.current_targets = []  # 当前目标清单
        self.suspected_targets = []  # 可疑目标清单
        self.strike_targets = []  # 普通打击目标清单
        self.high_risk_targets = []  # 高危目标清单
        self.destroyed_targets = []  # 已击毁目标清单
        self.all_targets = []  # 所有目标清单
        self.history = []  # 历史记录
        self.target_states = {}  # 用于存储目标的移除状态

    def add_target(self, target, target_list):
        # 初始化目标状态
        if target not in self.target_states:
            self.target_states[target] = "suspected"  # 初始为可疑目标
        if target not in target_list:
            target_list.append(target)

    def mark_target_state(self, target, new_state):
        # 更新目标状态
        if target in self.target_states:
            self.target_states[target] = new_state


    # 将当前状态添加到历史记录中
    def add_to_history(self):
        snapshot = {
            'current_targets': self.current_targets.copy(),
            'suspected_targets': self.suspected_targets.copy(),
            'strike_targets': self.strike_targets.copy(),
            'high_risk_targets': self.high_risk_targets.copy(),
            'destroyed_targets': self.destroyed_targets.copy(),
            
        }
        self.history.append(snapshot)
        return snapshot

# 态势数据缓冲区，记录目标及无人机的状态
class SituationDataBuffer:
    def __init__(self):
        self.target_positions = {}  # 多个目标的位置
        self.target_directions = {}  # 多个目标的移动方向
        self.danger_levels = {}  # 多个目标的危险等级

        self.target_confidences = {} 
        self.target_values = {}
        self.target_threat_levels = {}
        self.target_types = {}  # 存储目标的类型
        self.target_speeds = {}

        self.target_alive = {}
        self.target_category = {}
        self.drone_status = {}  # 无人机状态
        self.drone_positions = {}  # 存储每个无人机的位置信息
        self.drone_speeds = {}  # 存储每个无人机的速度
        self.drone_flight_time = {}  # 存储每个无人机的剩余飞行时间
        self.drone_trajectories = {}  # 新增：存储无人机轨迹历史
        self.history = []  # 历史记录
        self.target_assigned_drones = {}  # 存储目标与无人机的对应关系
        self.target_attack_progress = {}  # 存储目标是否被攻击的状态
        self.drone_attack_status= {}  # 存储无人机的攻击状态


    # 将当前状态添加到历史记录中
    def add_to_history(self):
        snapshot = {
            'drone_status': self.drone_status.copy(),
            'drone_positions': self.drone_positions.copy(),
            'drone_speeds': self.drone_speeds.copy(),
            'drone_flight_time': self.drone_flight_time.copy(),
            'target_positions': self.target_positions.copy(),
            'target_confidences': self.target_confidences.copy(),
            'target_speeds': self.target_speeds.copy(),
            'target_types': self.target_types.copy(),
            'target_values': self.target_values.copy(),
            'target_threat_levels': self.target_threat_levels.copy(),
        }
        self.history.append(snapshot)
        return snapshot

