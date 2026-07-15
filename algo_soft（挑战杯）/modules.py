# modules.py
import threading
import time
import random
import logging
from navigation import fly_to_target,initialize_targets_from_temporaryversion,saomiao,attack,saomiao1
from config import config

def sim_to_sar_coords(sim_x_km, sim_y_km, sar_width=config.IMAGE_X, sar_height=config.IMAGE_Y):
    """将仿真域坐标(km)转换为SAR图像像素坐标"""
    x_pixel = int((sim_x_km / config.DOMAIN_SIZE_KM) * sar_width)
    y_pixel = sar_height - int((sim_y_km / config.DOMAIN_SIZE_KM) * sar_height)
    return (x_pixel, y_pixel)


# 配置日志
logging.basicConfig(
    filename='system_log',  # 日志文件名
    level=logging.INFO,  # 设置日志级别
    format='%(asctime)s - %(levelname)s - %(message)s',  # 日志格式
    encoding='utf-8'  # 指定文件编码为UTF-8
)

# 态势感知模块，生成随机目标并初始化状态
class SituationalAwarenessModule:
    def __init__(self, overall_data, situation_data, signal):
        self.overall_data = overall_data
        self.situation_data = situation_data
        self.is_leader = True  # 是否为领弹
        self.signal = signal
        self.target_count = 0  # 计数器，用于生成唯一目标编号
        self.max_targets = 5  # 最大目标数量

        self.initial_positions = [
            (1.476,-7.542),
            (-24.732,-6.606),# 目标1初始位置 (经度, 纬度)
            (10.322,14.004),
            (-41.654, -56.703),# 目标2初始位置          
            (-72.294, -40.454),   # 目标3初始位置
            (-127.385, -3.366),   # 目标4初始位置
            (151.629, 24.773)   # 目标5初始位置
        ]
        self.position_index = 0  # 初始位置索引
        # 预设分配方案（示例：目标0->无人机{0,1,3}等）
    TARGET_ASSIGNMENTS = {
        "Target_1": {6, 7},
        "Target_2": {4, 5},
        "Target_3": {2, 3}
    }
    # 定期生成随机目标
    def detect_objects(self):
        danger_levels = ["Low", "Medium", "High"]
        directions = ["North", "South", "East", "West"]
        #types = ["Vehicle", "Aircraft", "Ship"]
        types = ["Aircraft"]
        while True:
            time.sleep(1)
            if self.position_index < len(self.initial_positions):
                if len(self.situation_data.drone_positions[1])<=0:
                    logging.warning("无人机位置数据为空，无法生成目标")
                    continue
                # print(self.situation_data.drone_positions[1][1], config.IMAGE_Y-float((self.initial_positions[i][1]+ 90)*config.IMAGE_Y/(180)))
                if abs(self.situation_data.drone_positions[1][1]-(config.IMAGE_Y-float((self.initial_positions[self.position_index][1]+ 90)*config.IMAGE_Y/(180))))<10:
                    if self.is_leader and self.target_count < self.max_targets:
                        # 使用递增的target_count生成目标ID
                        self.target_count += 1
                        target_id = f"Target_{self.target_count}"
                        # 检查是否超过最大目标数
                        if target_id in self.TARGET_ASSIGNMENTS:
                            assigned_drones = self.TARGET_ASSIGNMENTS[target_id]
                            self.situation_data.target_assigned_drones[target_id] = assigned_drones
                            self.situation_data.target_attack_progress[target_id] = {
                                "required": len(assigned_drones),
                                "completed": 0
                            }   
                        
                            # 初始化无人机状态
                            for drone_id in assigned_drones:
                                self.situation_data.drone_attack_status[drone_id] = {
                                    "target": target_id,
                                    "completed": False
                                }
                        # 随机生成目标的属性
                        # 使用预设位置
                        if self.position_index < len(self.initial_positions):
                            longitude, latitude = self.initial_positions[self.position_index]
                            self.position_index += 1
                        else:
                            # 如果超过四个目标，恢复随机生成
                            longitude = random.randint(-180, 180)
                            latitude = random.randint(-90, 90)
                    
                        # 其他属性保持随机生成  
                        altitude = random.randint(0, 10000)
                        speed = random.randint(0, 200)
                        type_ = random.choice(types)
                        confidence = random.uniform(0, 1)
                        category0 = ["静止", "移动", "受损","隐蔽","攻击准备","携带装备","聚集"] 
                        category = random.choice(category0)
                        value = random.randint(1, 100)
                        threat_level = random.choice(danger_levels)
                        target_alive = 0
                    
                        self.overall_data.add_target(target_id, self.overall_data.suspected_targets)
                        self.overall_data.add_target(target_id, self.overall_data.all_targets)
                        self.situation_data.danger_levels[target_id] = threat_level
                        self.situation_data.target_directions[target_id] = random.choice(directions)
                        self.situation_data.target_positions[target_id] = (float((longitude+ 180)*config.IMAGE_X/(360)), config.IMAGE_Y-float((latitude + 90)*config.IMAGE_Y/(180)), altitude)
                        self.situation_data.target_speeds[target_id] = speed
                        self.situation_data.target_types[target_id] = type_
                        self.situation_data.target_confidences[target_id] = 0
                        self.situation_data.target_values[target_id] = value
                        self.situation_data.target_threat_levels[target_id] = threat_level
                        self.situation_data.target_alive[target_id]=target_alive
                        self.situation_data.target_category[target_id]=category  #修改
                        navi_modules(self.overall_data, self.situation_data)

                        logging.info(f"生成目标 {target_id} - 危险等级: {threat_level}")
                        
                        # 保存历史记录
                        self.overall_data.add_to_history()
                        self.situation_data.add_to_history()

                        # 发出UI更新信号
                        self.signal.update_signal.emit()

# 无人机模块，模拟探查、打击和击毁任务
class DroneModule:
    def __init__(self, drone_id, overall_data, situation_data, signal, jing_target, dong_target):
        self.drone_id = drone_id  # 无人机ID
        self.jing_target = jing_target
        self.dong_target = dong_target
        self.overall_data = overall_data
        self.situation_data = situation_data
        self.signal = signal
        self.lock = threading.Lock()  # 添加线程锁，保护共享数据
        self.target_index1 = 0  # 目标索引1
        self.target_index2 = 0  # 目标索引2
        self.target_index3 = 0  # 目标索引3
        self.situation_data.drone_trajectories[self.drone_id] = []  # 初始化轨迹列表
        self.situation_data.drone_status[self.drone_id] = "默认扫描"  # 初始化无人机状态为待机
        self.situation_data.drone_positions[self.drone_id] = (
           1,2,3
        )  # 默认位置
        self.situation_data.drone_speeds[self.drone_id] = random.randint(0, 100)  # 默认速度
        self.situation_data.drone_flight_time[self.drone_id] = random.randint(30, 120)  # 默认剩余飞行时间
        
    def update_position(self, new_position):
        """更新位置并记录轨迹（线程安全）"""
        with threading.Lock():  # 加锁保证线程安全
            self.situation_data.drone_positions[self.drone_id] = new_position
            self.situation_data.drone_trajectories[self.drone_id].append(new_position)

    def investigate_target(self):
        randomx=random.uniform(-0.002,0.002)
        randomy=random.uniform(-0.002,0.002)
        j=0
        saomiao_finish=0
        while True:
            time.sleep(0.1)
            saomiao_drone=[]
            for i in range(1, 9):
                if self.situation_data.drone_status.get(i) == "默认扫描":
                    saomiao_drone.append(i-1) 
            # print(saomiao_drone,"saomiao_drone")
            # saomiao_drone=[0,7]
            fly=saomiao1(saomiao_drone)
            
            for i in range(len(saomiao_drone)):
                # print(fly[i].x,fly[i].y,fly[i].speed)
                self.situation_data.drone_positions[saomiao_drone[i]+1]=(fly[i].x*config.IMAGE_X/config.DOMAIN_SIZE_KM, config.IMAGE_Y-fly[i].y*config.IMAGE_Y/config.DOMAIN_SIZE_KM,0)
                self.situation_data.drone_speeds[saomiao_drone[i]+1]=fly[i].speed
            # print(self.drone_id,"执行target探查")
            # print(self.situation_data.drone_positions[1][1])
            if self.situation_data.drone_positions[1][1] <=0 :
                saomiao_finish=1
            if len(config.JING_TARGET)!=0 :#and saomiao_finish==1:
                # print(self.drone_id,"执行target探查")
                strike_drone=[] 
                for i in range(2, 8):
                    if self.situation_data.drone_status.get(i) == "扫描" or self.situation_data.drone_status.get(i) == "抵近探查":
                        # print(i,"strike")
                        strike_drone.append(i-1)
                        
                # print(strike_drone,"strike_drone")
                if j==0:
                    for i in range(2, 8):
                        self.situation_data.drone_status[i]="抵近探查"
                        # print(self.situation_data.drone_status.get(i))
                j+=1
                strike_drone1=[]
                saomiao_drone1=[]
                for i in range(2, 8):
                    if self.situation_data.drone_status.get(i) == "抵近探查":
                        # print(i,"strike")
                        strike_drone1.append(i-1)
                    if self.situation_data.drone_status.get(i) == "扫描":
                        saomiao_drone1.append(i-1)
                # print(len(strike_drone1),len(config.JING_TARGET))
                finish_target=0
                for i in range(len(config.JING_TARGET)):
                    finish_target+=self.situation_data.target_confidences[f"Target_{i+1}"]
                if len(strike_drone1)>=(len(config.JING_TARGET)-finish_target):
                    # print(1,len(strike_drone1),len(config.JING_TARGET),finish_target)
                    for i in range(len(config.JING_TARGET)):
                        if self.situation_data.target_confidences[f"Target_{i+1}"]==1:                         
                            config.JING_TARGET[i].finish=1

                    fly1, config.JING_TARGET_rec,_=fly_to_target(strike_drone1,config.JING_TARGET,config.DONG_TARGET)
                    for i in range(len(config.JING_TARGET_rec)):
                        if self.situation_data.target_confidences[f"Target_{i+1}"]==1:
                            config.JING_TARGET_rec[i].finish=1
                    fly2=saomiao(saomiao_drone1)
                    for i in range(len(strike_drone1)):
                        # print(fly1[i].dis,"fly1[i].dis",i)
                        if fly1[i].dis!=1:
                            self.situation_data.drone_status[strike_drone1[i]+1]="抵近探查"
                        else:   
                            self.situation_data.drone_status[strike_drone1[i]+1]="扫描"
                        self.situation_data.drone_positions[strike_drone1[i]+1]=(fly1[i].x*config.IMAGE_X/config.DOMAIN_SIZE_KM, config.IMAGE_Y-fly1[i].y*config.IMAGE_Y/config.DOMAIN_SIZE_KM,0)
                        self.situation_data.drone_speeds[strike_drone1[i]+1]=fly1[i].speed
                    for i in range(len(saomiao_drone1)):
                        self.situation_data.drone_positions[saomiao_drone1[i]+1]=(fly2[i].x*config.IMAGE_X/config.DOMAIN_SIZE_KM, config.IMAGE_Y-fly2[i].y*config.IMAGE_Y/config.DOMAIN_SIZE_KM,0)
                        self.situation_data.drone_speeds[saomiao_drone1[i]+1]=fly2[i].speed
                    for i in range(len(config.JING_TARGET_rec)):
                        self.situation_data.target_positions[f"Target_{i+1}"]=(config.JING_TARGET_rec[i].x*config.IMAGE_X/config.DOMAIN_SIZE_KM, config.IMAGE_Y-config.JING_TARGET_rec[i].y*config.IMAGE_Y/config.DOMAIN_SIZE_KM,0)
                        if config.JING_TARGET_rec[i].finish==1:
                            self.situation_data.target_confidences[f"Target_{i+1}"]= 1
                else:
                    # print(2,len(strike_drone1),len(config.JING_TARGET),finish_target)
                    fly1, config.JING_TARGET_rec,_=fly_to_target(strike_drone,config.JING_TARGET,config.DONG_TARGET)
                    
                    for i in range(len(strike_drone)):
                        # print(fly1[i].dis,"fly1[i].dis",i)
                        if fly1[i].dis!=1:
                            self.situation_data.drone_status[strike_drone[i]+1]="抵近探查"
                        else:   
                            self.situation_data.drone_status[strike_drone[i]+1]="扫描"
                        self.situation_data.drone_positions[strike_drone[i]+1]=(fly1[i].x*config.IMAGE_X/config.DOMAIN_SIZE_KM, config.IMAGE_Y-fly1[i].y*config.IMAGE_Y/config.DOMAIN_SIZE_KM,0)
                        self.situation_data.drone_speeds[strike_drone[i]+1]=fly1[i].speed
                    
                    for i in range(len(config.JING_TARGET_rec)):
                        self.situation_data.target_positions[f"Target_{i+1}"]=(config.JING_TARGET_rec[i].x*config.IMAGE_X/config.DOMAIN_SIZE_KM, config.IMAGE_Y-config.JING_TARGET_rec[i].y*config.IMAGE_Y/config.DOMAIN_SIZE_KM,0)
                        if config.JING_TARGET_rec[i].finish==1:
                            self.situation_data.target_confidences[f"Target_{i+1}"]= 1
                        
                        
    # 模拟探查可疑目标
    def investigate(self):
        
        tancha_ok=0
        while True:
            # print('test')
            
            time.sleep(0.1)
            if not self.overall_data.suspected_targets:
                # logging.info(f"无人机 {self.drone_id} 无可疑目标，进入待机状态。")
                time.sleep(3)  # 等待后重新检查
                continue
            
              
            # print(len(config.JING_TARGET_rec),"len")
            tancha_finish=0
            for i in range(len(config.JING_TARGET_rec)):
                
                if self.situation_data.target_confidences[f"Target_{i+1}"]==1 :
                    tancha_finish+=1
                    # self._destroy_target(f"Target_{i+1}")  # 执行目标击毁
                    # logging.info(self.drone_id,"执行打击",f"Target_{i+1}")
            if tancha_finish==len(config.JING_TARGET_rec):
                tancha_ok=tancha_finish
            
            for i in range(tancha_ok):
                # print(self.drone_id,"执行打击",f"Target_{i+1}")
                # logging.info(tancha_ok)
                self._handle_high_risk_target(f"Target_{i+1}")#执行打击
                # self.situation_data.target_alive[JING_TARGET_rec[i].id]=JING_TARGET_rec[i].finish
            # print(self.situation_data.target_positions["Target_1"])
            # print(self.situation_data.drone_positions,"无人机位置")
            if self.situation_data.drone_status.get(self.drone_id) == "坠毁":
                print(f"无人机 {self.drone_id} 已坠毁，停止探查任务。")
                return  # 如果无人机已坠毁，则不再执行任务
            
            for target in self.overall_data.suspected_targets.copy():
                # 检查目标是否已经处理过
                if self.overall_data.target_states.get(target) != "suspected":
                    continue  # 跳过已处理的目标

                danger_level = self.situation_data.danger_levels.get(target)
                target_alive = self.situation_data.target_alive.get(target)
                # 根据危险等级标记目标
                # if danger_level == "High" and target_alive == 1:
                #     # 直接由当前无人机执行打击
                #     # self._destroy_target(f"Target_{i+1}")
                #     # self._handle_high_risk_target(target)
                #     break    # 每次只处理一个目标
                # else:
                if self.situation_data.target_confidences.get(target) == 1:
                    self.overall_data.add_target(target, self.overall_data.current_targets)
                    self.overall_data.mark_target_state(target, "current")  # 更新目标状态为 "current"
                # self.situation_data.drone_status[self.drone_id] = "探查中"
                # logging.info(f"无人机 {self.drone_id} 确认目标 {target} 为威胁，标记为当前目标。")
                
                self.signal.update_signal.emit()  # 发出UI更新信号
                break
            


    '''处理高危目标与普通目标使用同一套打击程序，
    区别在于高危目标不用经过侦察后的后续步骤可以直接打击（暂定，因为所有无人机打击目标都已经提前指定）'''
    def _handle_high_risk_target(self, target):
        """处理高危目标的完整流程"""
        # 标记目标状态
        # self.overall_data.mark_target_state(target, "high risk")
        # self.overall_data.add_target(target, self.overall_data.high_risk_targets)
        
        # 检查本机是否被分配到此目标
        if self.drone_id not in self.situation_data.target_assigned_drones.get(target, set()):
            # logging.warning(f"无人机 {self.drone_id} 未被分配至目标 {target}")
            return
        
        # with threading.Lock():
        self.situation_data.drone_status[self.drone_id] = "正在打击" 
        self.situation_data.drone_attack_status[self.drone_id]["completed"] = False
            # self.situation_data.drone_status[self.drone_id] = f"打击目标 {target}"
        logging.info(f"无人机 {self.drone_id} 开始协同打击目标 {target}")

        
        # 执行打击（模拟打击过程）
        # time.sleep(2)  # 打击耗时
        # print(self.drone_id,"执行打击",target)
        finish=0
        finish,fly=attack([self.drone_id - 1], [int(target.replace('Target_', ''))-1], config.JING_TARGET, config.DONG_TARGET)
        # print(self.drone_id-1,fly[self.drone_id-1].x,fly[self.drone_id-1].y,fly[self.drone_id-1].speed)
        self.situation_data.drone_positions[self.drone_id]=(fly[self.drone_id-1].x*config.IMAGE_X/config.DOMAIN_SIZE_KM, config.IMAGE_Y-fly[self.drone_id-1].y*config.IMAGE_Y/config.DOMAIN_SIZE_KM,0)
        self.situation_data.drone_speeds[self.drone_id]=fly[self.drone_id-1].speed
        # 更新打击状态
        # with threading.Lock():
        if finish==1:
            self._update_attack_progress(target)

    def _update_attack_progress(self, target):
        """更新打击进度"""
        # with self.lock:
            # 标记本机完成状态
            # fly, JING_TARGET_rec, DONG_TARGET_rec=fly_to_target(config.JING_TARGET,config.DONG_TARGET)#todo
            # if fly[i].finish==1:
        self.situation_data.drone_status[self.drone_id] = "坠毁"
        self.situation_data.drone_attack_status[self.drone_id]["completed"] = True
        self.situation_data.target_attack_progress[target]["completed"] += 1

        
        # 检查是否达到击毁条件
        progress = self.situation_data.target_attack_progress[target]
        logging.info(f"无人机 {self.drone_id} 完成对目标 {target} 的打击。当前进度：{progress['completed']}/{progress['required']}")
        if progress["completed"] >= progress["required"]:
            # 立即标记所有参与无人机坠毁
            # for drone_id in self.situation_data.target_assigned_drones[target]:
            #     self.situation_data.drone_status[drone_id] = "坠毁"
            # self.situation_data.drone_attack_status[self.drone_id]["completed"] = True
            print("执行击毁",target)
            # 执行目标摧毁
            self._finalize_target_destruction(target)

    def _finalize_target_destruction(self, target):
        """最终击毁目标"""
        self.overall_data.mark_target_state(target, "destroy")
        self.overall_data.add_target(target, self.overall_data.destroyed_targets)
        logging.info(f"目标 {target} 已被全部分配无人机击毁！")
        
        # 清理相关状态
        # for drone_id in self.situation_data.target_assigned_drones[target]:
        #     self.situation_data.drone_status[drone_id] = "坠毁"
            
        self.signal.update_signal.emit()
    def _destroy_target(self, target):
        """实际击毁目标操作"""
        self.overall_data.mark_target_state(target, "destroy")
        self.overall_data.add_target(target, self.overall_data.destroyed_targets)
        
        # # 清理目标数据
        # self.situation_data.target_positions.pop(target, None)
        # self.situation_data.target_directions.pop(target, None)
        # self.situation_data.target_speeds.pop(target, None)
        # self.situation_data.target_types.pop(target, None)
        
        # 更新无人机状态
        # self.situation_data.drone_status[self.drone_id] = "坠毁"
        logging.info(f"高危目标 {target} 已被无人机成功击毁。")
        
        self.signal.update_signal.emit()

    # 模拟火力筹划任务
    def fire_planning(self):
        while True:
            time.sleep(0.5)
            
            if self.situation_data.drone_status.get(self.drone_id) == "坠毁":
                return  # 如果无人机已坠毁，则不再执行任务
            
            for target in self.overall_data.current_targets:
                # 检查目标是否在当前目标清单中
                if self.overall_data.target_states.get(target) == "current":
                    # continue  # 跳过已处理的目标
                    self.overall_data.mark_target_state(target, "strike")  # 更新目标状态为 "strike"
                    # print(f"无人机 {self.drone_id}")
                    self.overall_data.add_target(target, self.overall_data.strike_targets)
                # 检查本机是否被分配到此目标
                # if self.drone_id not in self.situation_data.target_assigned_drones.get(target, set()):
                #     # print(f"无人机 {self.drone_id} 未被分配至目标 {target}")
                #     continue # 没有分配到此目标就跳过
                
                # with threading.Lock():
                    
                
                    # if self.overall_data.target_states.get(target) == "strike":
                    # if self.situation_data.drone_status.get(self.drone_id) != "正在打击"and self.situation_data.drone_status.get(self.drone_id)!= "继续探查":
                    #     # print(self.situation_data.drone_status.get(self.drone_id) != "继续探查","tanchazhong")
                    #     self.situation_data.drone_status[self.drone_id] = "探查中" 
                    #     # self.situation_data.drone_attack_status[self.drone_id]["completed"] = False
                    
                # logging.info(f"无人机 {self.drone_id} 开始协同打击目标 {target}")
            
                # 执行打击（模拟打击过程）
                # time.sleep(2)  # 打击耗时

                # 更新打击状态
                # with threading.Lock():
                # self._update_attack_progress(target)
                

    # 模拟目标击毁任务
    def destroy_target(self):
        while True:
            time.sleep(6)
            target_alive = self.situation_data.target_alive.get(target)
            if self.situation_data.drone_status.get(self.drone_id) == "坠毁":
                return  # 如果无人机已坠毁，则不再执行任务
            for target in self.overall_data.strike_targets.copy():  # 使用副本避免迭代时修改原列表
                # 检查目标是否已经处理过
                if self.overall_data.target_states.get(target) != "strike":
                    continue  # 跳过已处理的目标
                if target_alive == 1:
                    self.overall_data.mark_target_state(target, "destroy")  # 更新目标状态为 "destroy"
                    if target in self.overall_data.destroyed_targets:
                        continue  # 如果目标已被击毁，跳过

                    self.overall_data.add_target(target, self.overall_data.destroyed_targets)
                    # 标记目标为已移除（显示变灰）
                    
                    # self.situation_data.drone_status[self.drone_id] = "坠毁"
                    # 更新无人机状态为坠毁
                    
                    self.situation_data.target_positions.pop(target, None)
                    self.situation_data.target_directions.pop(target, None)
                    self.situation_data.target_speeds.pop(target, None)
                    self.situation_data.target_types.pop(target, None)
                    logging.info(f"目标 {target} 已被无人机 成功击毁。")
                    
                    
                    self.signal.update_signal.emit()  # 发出UI更新信号
                    return # 关键：击毁后立即退出方法，终止后续操作
                # 如果未找到可处理目标，等待下一轮循环
def navi_modules(overall_data,situation_data):
    """导航模块"""
    # 这里可以添加导航模块的初始化代码
    target_positions = []
    
    for target in overall_data.all_targets :
        if target in situation_data.target_positions:
            lon, lat, _ = situation_data.target_positions[target]
            x = lon/ config.IMAGE_X * config.DOMAIN_SIZE_KM 
            y = config.DOMAIN_SIZE_KM-lat/ config.IMAGE_Y * config.DOMAIN_SIZE_KM
            # print(x,y)
            target_positions.append((x,y))
    # print(target_positions)
    config.JING_TARGET = initialize_targets_from_temporaryversion(target_positions)
    # print(jing_target,'jing')
    config.DONG_TARGET = []

