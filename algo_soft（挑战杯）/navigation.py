import pygame
import random
import math
import numpy as np
import task
import time
from easydubins import dubin_path
import logging
domain_size_km = 40  # 域的大小，单位：km
screen_size = 600  # 屏幕大小，单位：像素
scale = screen_size / domain_size_km  # 将公里转换为像素的比例
speed_km_h = 60  # 运动目标速度，单位：km/h
speed_fly_max = 160  # 飞机最大速度，单位：m/s
speed_fly_min = 70  # 飞机最小速度
cepian_max = 10  # 飞机侧偏距修正最大速度，单位：m/s
speed_s = speed_km_h / 3.6  # 将速度转换为m/s
delta_time = 0.1# 仿真步长
gcc = 10  # 飞机加速度
guozai = 1.5
detect_radius = 0.75
pan_radius = 0.45
fresh_time = 60

boundary = 1
run_time = 0
screen = pygame.display.set_mode((screen_size + 200, screen_size + 200))
draw_flag = 1


# 初始化目标
def initialize_targets_from_temporaryversion(global_situation_data):
    if global_situation_data is None:
        return []

    targets = []
    # print(global_situation_data,'global_sit')
    for target_id in global_situation_data:
        # print(global_situation_data)
        # print(target_id)
        x_km = target_id[0]
        y_km = target_id[1]
        t = target(x_km, y_km, 0, 0)
        targets.append(t)

    return targets


# 计算两点之间方向（0-2pi,wp1指向wp2）
def get_bearing_loc_rad(wp1, wp2):
    angle = np.pi / 2 - np.arctan2(wp2[1] - wp1[1], wp2[0] - wp1[0])
    if angle < 0:
        angle += 2 * math.pi
    return angle


# 计算两点之间距离
def get_distance(X, Y, A, B):
    return math.sqrt((X - A) ** 2 + (Y - B) ** 2)


class fly_object(object):

    def __init__(self, x=1.0, y=1.0, angle=0, speed=0.1):
        self.x = x
        self.y = y
        self.angle = angle
        self.speed = speed
        self.object_num = -1
        self.last_object = -1
        self.finish = 1
        self.dis = 0
        self.find = 0
        self.pan = 0

    def update(self, angle, cepian, speed_flag):

        # 转弯限制
        dt_angle = angle - self.angle
        w_s = guozai * 9.8 / self.speed * delta_time
        if dt_angle < -1 * math.pi:
            dt_angle += 2 * math.pi
        if dt_angle > math.pi:
            dt_angle -= 2 * math.pi
        if abs(dt_angle) > w_s:
            if dt_angle > 0:
                self.angle += w_s
            else:
                self.angle -= w_s
        else:
            self.angle = angle

        # 角度限幅（0-2pi）
        if self.angle < 0:
            self.angle += 2 * math.pi
        if self.angle > 2 * math.pi:
            self.angle -= 2 * math.pi

        # 初始化方向
        if self.speed == 0:
            self.angle = angle
            self.speed = 160

        # 速度控制
        if speed_flag == -1:
            self.speed -= gcc * delta_time
        elif speed_flag == 1:
            self.speed += gcc * delta_time
        if self.speed <= speed_fly_min:
            self.speed = speed_fly_min
        if self.speed >= speed_fly_max:
            self.speed = speed_fly_max

        cepian_angle = self.angle + math.pi * 0.5
        cepian = np.clip(cepian * 10, -1 * cepian_max, cepian_max)
        # a = np.sin(cepian_angle) * cepian * 100
        # b = np.cos(cepian_angle) * cepian * 100
        # 位置计算
        velocity_x = self.speed * np.sin(self.angle) + np.sin(cepian_angle) * cepian
        velocity_y = self.speed * np.cos(self.angle) + np.cos(cepian_angle) * cepian
        self.x += velocity_x * delta_time * 0.001
        self.y += velocity_y * delta_time * 0.001
        x = self.x * scale
        y = self.y * scale
        # [x , y] = np.remainder([x , y], screen_size)
        if draw_flag:
            pygame.draw.circle(screen, "black", (int(x) + 100, 700 - int(y)), 3)  # 红色点表示运动目标
            pygame.draw.circle(screen, "black", (int(x) + 100, 700 - int(y)), int(detect_radius * scale), 2)  # 绘制圆

    def no_target(self):
        # 转弯限制
        dt_angle = 1
        w_s = guozai * 9.8 / self.speed * delta_time
        if abs(dt_angle) > w_s:
            if dt_angle > 0:
                self.angle += w_s
            else:
                self.angle -= w_s
        # 角度限幅（0-2pi）
        if self.angle < 0:
            self.angle += 2 * math.pi
        if self.angle > 2 * math.pi:
            self.angle -= 2 * math.pi
        # 位置计算
        velocity_x = self.speed * np.sin(self.angle)
        velocity_y = self.speed * np.cos(self.angle)
        self.x += velocity_x * delta_time * 0.001
        self.y += velocity_y * delta_time * 0.001
        x = self.x * scale
        y = self.y * scale
        if draw_flag:
            pygame.draw.circle(screen, "red", (int(x) + 100, 700 - int(y)), 3)  # 红色点表示运动目标
            pygame.draw.circle(screen, "red", (int(x) + 100, 700 - int(y)), int(detect_radius * scale), 2)  # 绘制圆


class target(object):

    def __init__(self, x, y, angle, speed):
        self.x = x
        self.y = y
        self.old_x = x
        self.old_y = y
        self.angle = angle
        self.speed = speed
        # self.find = 0
        self.finish = 0

    def update(self):
        # 位置计算
        velocity_x = self.speed * np.sin(self.angle)
        velocity_y = self.speed * np.cos(self.angle)
        self.x += velocity_x * delta_time * 0.001
        self.y += velocity_y * delta_time * 0.001
        if run_time % (fresh_time * 100) == 0:
            self.old_x = self.x
            self.old_y = self.y

    def detect(self, _fly_uint):
        for fly in _fly_uint:
            if get_distance(fly.x, fly.y, self.x, self.y) < detect_radius:
                self.finish = 1
                break

    def draw(self, color, radius):
        x = self.x * scale
        y = self.y * scale
        pygame.draw.circle(screen, color, (int(x) + 100, 700 - int(y)), radius)

    def draw_line(self, color, width):
        pygame.draw.aaline(screen, color, (int(self.old_x * scale) + 100, 700 - int(self.old_y * scale)),
                           (int(self.x * scale) + 100, 700 - int(self.y * scale)), width)


class lujing(object):

    def __init__(self):
        self.point2 = (-1, -1)
        self.point1 = (-1, -1)
        self.first_flag = 0
        self.circle_num = 2
        self.turn_flag = 0
        self.turn_angle = 100
        self.num = 0
        self.flag = 0
        self.saomiao_start = 0
        self.saomiao_init = 0
        self.center1 = (0, 0)
        self.center2 = (0, 0)
        self.center3 = (0, 0)
        self.inline = (0, 0)
        self.outline = (0, 0)
        self.mode = []
        self.mode_cnt = 0

    def update(self, _target, fly):

        # if fly.dis == 1:
        #     return

        # if self.first_flag == 0:
        # point3 = (_target.old_x, _target.old_y)
        # self.first_flag = 1

        cepian = 0
        if fly.pan == 1 or fly.dis == 1:
            if fly.pan == 1:
                self.point1 = (_target.old_x, _target.old_y)
            if fly.dis == 1 and self.flag == 0:
                self.point1 = (fly.x, fly.y)
                self.flag = 1
            circle_center_x = self.point1[0]
            circle_center_y = self.point1[1]
            if draw_flag:
                pygame.draw.circle(screen, (255, 0, 255),
                                   (circle_center_x * scale + 100, 700 - circle_center_y * scale),
                                   int(pan_radius * scale), 2)
            # real_angle = get_bearing_loc_rad((fly.x, fly.y), (circle_center_x, circle_center_y))
            target_angle = get_bearing_loc_rad((fly.x, fly.y), (circle_center_x, circle_center_y)) - 0.5 * math.pi
            if target_angle < 0:
                target_angle += 2 * math.pi
            # 侧偏控制
            cepian = get_distance(fly.x, fly.y, circle_center_x, circle_center_y) - pan_radius

            # 速度控制
            speed_flag = 0
            speed = math.sqrt(guozai * 9.8 * pan_radius * 1000)
            # print(speed, self.circle_num)
            if fly.speed > speed:
                speed_flag = -1
            if fly.speed < speed:
                speed_flag = 1
            if (math.fabs(cepian) > 0.2) | (math.fabs(target_angle - fly.angle) > math.pi * 0.2):
                speed_flag = -1
            if cepian > 0.05:
                if fly.angle > target_angle:
                    fly_angle = fly.angle - math.pi * 2
                else:
                    fly_angle = fly.angle
                if (fly_angle - target_angle < 0) and (fly_angle - target_angle > -math.pi * 0.25):
                    speed_flag = -1
                    # print(fly.angle, target_angle)
            if cepian > 0.1:
                target_angle += math.pi * 0.2
            if cepian < -0.1:
                target_angle -= math.pi * 0.2
            if fly.speed < speed - 40:
                speed_flag = 1
            if fly.speed > speed + 40:
                speed_flag = -1
            # print(speed_flag, cepian, fly.speed, speed)
        # find之后盘旋段
        elif fly.find == 1:
            if get_distance(self.point1[0], self.point1[1], _target.old_x, _target.old_y) > detect_radius * 5:
                self.point1 = (_target.old_x, _target.old_y)
            if self.point1 != (_target.old_x, _target.old_y):
                fly.find = 0
            self.point2 = (self.point1[0] + self.circle_num * detect_radius * math.sin(self.turn_angle),
                           self.point1[1] + self.circle_num * detect_radius * math.cos(self.turn_angle))
            circle_center_x = self.point1[0]
            circle_center_y = self.point1[1]
            target_angle = get_bearing_loc_rad((fly.x, fly.y), (circle_center_x, circle_center_y))
            if draw_flag:
                pygame.draw.circle(screen, (255, 0, 255),
                                   (circle_center_x * scale + 100, 700 - circle_center_y * scale),
                                   int(self.circle_num * detect_radius * scale), 2)
            self.turn_flag = 1

            target_angle = get_bearing_loc_rad((fly.x, fly.y), (circle_center_x, circle_center_y)) - 0.5 * math.pi
            if target_angle < 0:
                target_angle += 2 * math.pi
            # 侧偏控制
            cepian = get_distance(fly.x, fly.y, circle_center_x, circle_center_y) - self.circle_num * detect_radius

            # 速度控制
            speed_flag = 0
            speed = math.sqrt(guozai * 9.8 * self.circle_num * detect_radius * 1000)
            # print(speed, self.circle_num)
            if fly.speed > speed:
                speed_flag = -1
            if fly.speed < speed:
                speed_flag = 1
            if (math.fabs(cepian) > 0.5) | (math.fabs(target_angle - fly.angle) > math.pi * 0.2):
                speed_flag = -1
            if cepian > 0.1:
                target_angle += math.pi * 0.1
            if cepian < -0.1:
                target_angle -= math.pi * 0.1
            if fly.speed < speed - 40:
                speed_flag = 1
        elif fly.find == 0:  # find之前直线段
            # target_angle = get_bearing_loc_rad(self.point1, self.point2)
            self.point1 = (_target.old_x, _target.old_y)
            self.circle_num = 2
            cepian = 0
            speed_flag = 1
            # real_angle = get_bearing_loc_rad((fly.x, fly.y), self.point2)
            target_angle = get_bearing_loc_rad((fly.x, fly.y), (_target.old_x, _target.old_y))
            if draw_flag:
                pygame.draw.aaline(screen, "black", (int(fly.x * scale) + 100, 700 - int(fly.y * scale)),
                                   (int(_target.old_x * scale) + 100, 700 - int(_target.old_y * scale)), 2)
            self.turn_angle = target_angle + math.pi
            if self.turn_angle > 2 * math.pi:
                self.turn_angle -= 2 * math.pi
            # cepian = math.sqrt((self.point2[0] - fly.x) ** 2 + (self.point2[1] - fly.y) ** 2) * math.sin(
            #     real_angle - target_angle)  # 左正右负
            if math.fabs(target_angle - fly.angle) > (0.1 * math.pi):
                speed_flag = -1
            # else:
            #     speed_flag = 1

        fly.update(target_angle, cepian, speed_flag)
        dis = math.sqrt((_target.old_x - fly.x) ** 2 + (_target.old_y - fly.y) ** 2)
        # dis_real = math.sqrt((_target.x - fly.x) ** 2 + (_target.y - fly.y) ** 2)
        # self.num += 1
        # if self.num == 10:
        #     self.num = 0
        if fly.find:
            if abs(self.turn_angle - fly.angle) < math.pi * 0.1:
                self.turn_angle += math.pi
                self.circle_num += 1
                if self.turn_angle > 2 * math.pi:
                    self.turn_angle -= 2 * math.pi

        if dis < 0.1:
            fly.find = 1
        if _target.finish == 1 and fly.dis == 0:
            # self.first_flag = 0
            # self.turn_flag = 0
            self.circle_num = 2
            fly.finish = 1
            fly.find = 0

    def saomiao(self, start, end, fly):
        speed_flag = 1
        radius = 160 * 160 / (guozai * 9.8) * 0.001
        # 扫描阶段
        if self.saomiao_start:
            # 直线段
            if self.mode_cnt == 0:
                target_angle = get_bearing_loc_rad((self.inline[0], self.inline[1]), (self.outline[0], self.outline[1]))
                realangle = get_bearing_loc_rad((self.inline[0], self.inline[1]), (fly.x, fly.y))
                dis = get_distance(self.inline[0], self.inline[1], fly.x, fly.y)
                cepian = dis * math.sin(target_angle - realangle)
                pygame.draw.aaline(screen, "black", (int(fly.x * scale) + 100, 700 - int(fly.y * scale)),
                                   (int(self.outline[0] * scale) + 100, 700 - int(self.outline[1] * scale)), 2)
                pygame.draw.aaline(screen, "blue",
                                   (int(self.inline[0] * scale) + 100, 700 - int(self.inline[1] * scale)),
                                   (int(self.outline[0] * scale) + 100, 700 - int(self.outline[1] * scale)), 2)
                # 减速阶段
                distance_to_outline = get_distance(self.outline[0], self.outline[1], fly.x, fly.y)
                if distance_to_outline < 2:
                    self.center1 = [self.outline[0] + detect_radius, self.outline[1]]
                    speed_flag = -1
                    if fly.speed < math.sqrt(guozai * 9.8 * detect_radius * 1000):
                        speed_flag = 0
                # 直线完成
                if distance_to_outline < 0.1:
                    self.mode_cnt = 1
                    if self.outline[1] == end[1]:
                        self.turn_flag = -1
                    elif self.outline[1] == start[1]:
                        self.turn_flag = 1

                    # 总体完成
                    if self.outline[0] >= end[0]:
                        self.saomiao_init = 0
                        self.saomiao_start = 0

            # 圆弧段
            else:
                speed_flag = 0
                # 逆时针
                if self.turn_flag == -1:
                    target_angle = get_bearing_loc_rad((fly.x, fly.y),
                                                       (self.center1[0], self.center1[1])) + 0.5 * math.pi
                    if target_angle > 2 * math.pi:
                        target_angle -= 2 * math.pi
                    # 侧偏控制
                    cepian = detect_radius - get_distance(fly.x, fly.y, self.center1[0], self.center1[1])
                    pygame.draw.circle(screen, (255, 0, 255),
                                       (self.center1[0] * scale + 100, 700 - self.center1[1] * scale),
                                       int(detect_radius * scale), 2)
                # 顺时针转
                elif self.turn_flag == 1:
                    target_angle = get_bearing_loc_rad((fly.x, fly.y),
                                                       (self.center1[0], self.center1[1])) - 0.5 * math.pi
                    if target_angle < 0:
                        target_angle += 2 * math.pi
                    # 侧偏控制
                    cepian = get_distance(fly.x, fly.y, self.center1[0], self.center1[1]) - detect_radius
                    pygame.draw.circle(screen, (255, 0, 255),
                                       (self.center1[0] * scale + 100, 700 - self.center1[1] * scale),
                                       int(detect_radius * scale), 2)
                # 圆弧完成判断
                if get_distance(self.outline[0] + detect_radius * 2, self.outline[1], fly.x, fly.y) < 0.1:
                    self.mode_cnt = 0
                    self.inline = [self.center1[0] + detect_radius, self.center1[1]]
                    if self.turn_flag == -1:
                        self.outline = [self.center1[0] + detect_radius, start[1]]
                    elif self.turn_flag == 1:
                        self.outline = [self.center1[0] + detect_radius, end[1]]

            if (abs(cepian) > 0.5) or (abs(target_angle - fly.angle) > math.pi * 0.2):
                speed_flag = -1
            if cepian > 0.2:
                target_angle += math.pi * 0.1
            if cepian < -0.2:
                target_angle -= math.pi * 0.1
            fly.update(target_angle, cepian, speed_flag)
        else:
            if self.saomiao_init == 0:
                solution = dubin_path.dubins_path([fly.x, fly.y, -fly.angle + np.pi / 2],
                                                  [start[0], start[1], -np.pi / 2],
                                                  radius)

                cur_pos = [fly.x, fly.y, -fly.angle + np.pi / 2]
                self.mode = solution[0]

                for i in range(3):
                    mode = solution[0][i]
                    length = solution[1][i]
                    if mode == 'L' or mode == 'l':
                        center = (
                            cur_pos[0] + math.cos(cur_pos[2] + math.pi / 2.0) * radius,
                            cur_pos[1] + math.sin(cur_pos[2] + math.pi / 2.0) * radius,
                        )
                        circumference = math.pi * radius
                        theta2 = math.degrees(cur_pos[2]) - 90 + (180 * length / circumference)
                        new_pos = (
                            center[0] + math.cos(math.radians(theta2)) * radius,
                            center[1] + math.sin(math.radians(theta2)) * radius,
                        )
                        cur_pos = [new_pos[0], new_pos[1], math.radians(theta2 + 90)]
                        if i == 0:
                            self.center1 = center
                            self.inline = new_pos
                        elif i == 2:
                            self.center2 = center
                        elif i == 1:
                            self.center3 = center
                            self.outline = new_pos
                    elif mode == 'R' or mode == 'r':
                        center = (
                            cur_pos[0] + math.cos(cur_pos[2] - math.pi / 2.0) * radius,
                            cur_pos[1] + math.sin(cur_pos[2] - math.pi / 2.0) * radius,
                        )
                        circumference = math.pi * radius
                        theta2 = math.degrees(cur_pos[2]) + 90 - (180 * length / circumference)
                        new_pos = (
                            center[0] + math.cos(math.radians(theta2)) * radius,
                            center[1] + math.sin(math.radians(theta2)) * radius,
                        )
                        cur_pos = [new_pos[0], new_pos[1], math.radians(theta2 - 90)]
                        if i == 0:
                            self.center1 = center
                            self.inline = new_pos
                        elif i == 2:
                            self.center2 = center
                        elif i == 1:
                            self.center3 = center
                            self.outline = new_pos
                    elif mode == 'S':
                        new_pos = (cur_pos[0] + math.cos(cur_pos[2]) * length,
                                   cur_pos[1] + math.sin(cur_pos[2]) * length)
                        cur_pos = [new_pos[0], new_pos[1], cur_pos[2]]
                        self.outline = new_pos
                self.saomiao_init = 1
                self.mode_cnt = 0

            if self.mode_cnt == 0:
                circle_center_x = self.center1[0]
                circle_center_y = self.center1[1]
                if self.mode[0] == 'L' or self.mode[0] == 'l':
                    self.turn_flag = -1
                elif self.mode[0] == 'R' or self.mode[0] == 'r':
                    self.turn_flag = 1
                if get_distance(self.inline[0], self.inline[1], fly.x, fly.y) < 0.1:
                    self.mode_cnt = 1
            elif self.mode_cnt == 1:
                circle_center_x = self.center3[0]
                circle_center_y = self.center3[1]
                if self.mode[1] == 'S':
                    self.turn_flag = 0
                elif self.mode[1] == 'L' or self.mode[1] == 'l':
                    self.turn_flag = -1
                elif self.mode[1] == 'R' or self.mode[1] == 'r':   
                    self.turn_flag = 1
                if get_distance(self.outline[0], self.outline[1], fly.x, fly.y) < 0.1:
                    self.mode_cnt = 2
            elif self.mode_cnt == 2:
                circle_center_x = self.center2[0]
                circle_center_y = self.center2[1]
                if self.mode[2] == 'L' or self.mode[2] == 'l':
                    self.turn_flag = -1
                elif self.mode[2] == 'R' or self.mode[2] == 'r':
                    self.turn_flag = 1
                if get_distance(start[0], start[1], fly.x, fly.y) < 0.1:
                    self.saomiao_start = 1
                    self.inline = start
                    self.outline = [start[0], end[1]]
                    self.mode_cnt = 0

            # 逆时针转
            if self.turn_flag == -1:
                target_angle = get_bearing_loc_rad((fly.x, fly.y), (circle_center_x, circle_center_y)) + 0.5 * math.pi
                if target_angle > 2 * math.pi:
                    target_angle -= 2 * math.pi
                # 侧偏控制
                cepian = radius - get_distance(fly.x, fly.y, circle_center_x, circle_center_y)
                pygame.draw.circle(screen, (255, 0, 255),
                                   (circle_center_x * scale + 100, 700 - circle_center_y * scale),
                                   int(radius * scale), 2)
            # 顺时针转
            elif self.turn_flag == 1:
                target_angle = get_bearing_loc_rad((fly.x, fly.y), (circle_center_x, circle_center_y)) - 0.5 * math.pi
                if target_angle < 0:
                    target_angle += 2 * math.pi
                # 侧偏控制
                cepian = get_distance(fly.x, fly.y, circle_center_x, circle_center_y) - radius
                pygame.draw.circle(screen, (255, 0, 255),
                                   (circle_center_x * scale + 100, 700 - circle_center_y * scale),
                                   int(radius * scale), 2)
            # 直线
            elif self.turn_flag == 0:
                target_angle = get_bearing_loc_rad((self.inline[0], self.inline[1]), (self.outline[0], self.outline[1]))
                realangle = get_bearing_loc_rad((self.inline[0], self.inline[1]), (fly.x, fly.y))
                dis = get_distance(self.inline[0], self.inline[1], fly.x, fly.y)
                cepian = dis * math.sin(target_angle - realangle)
                pygame.draw.aaline(screen, "black", (int(fly.x * scale) + 100, 700 - int(fly.y * scale)),
                                   (int(self.outline[0] * scale) + 100, 700 - int(self.outline[1] * scale)), 2)
                pygame.draw.aaline(screen, "blue",
                                   (int(self.inline[0] * scale) + 100, 700 - int(self.inline[1] * scale)),
                                   (int(self.outline[0] * scale) + 100, 700 - int(self.outline[1] * scale)), 2)
            if (abs(cepian) > 0.5) | (abs(target_angle - fly.angle) > math.pi * 0.2):
                speed_flag = -1
            if cepian > 0.2:
                target_angle += math.pi * 0.1
            if cepian < -0.2:
                target_angle -= math.pi * 0.1
            fly.update(target_angle, cepian, speed_flag)


def task_assignment(fly_uints, jing, dong):
    target_num = len(dong)
    jing_num = len(jing) - len(dong)
    fly_index = fly_uints
    fly_index2 = []
    for x in dong:
        if x.finish:
            target_num -= 1

    for i in range(len(dong), len(jing)):
        if jing[i].finish:
            jing_num -= 1

    task.task_a(fly_index, dong)
    for fly in fly_index:
        if fly.object_num == -1:
            fly_index2.append(fly)
    if len(fly_index2) > 0:
        task.task_b(fly_index2, jing, len(dong))

    for fly in fly_index2:
        if fly.object_num == -1:
            fly.dis = 1

    for fly in fly_index:
        fly.finish = 0
        if fly.object_num > -1:
            fly.dis = 0


def target_init():
    # 初始化目标
    dong_target = []
    jing_target = []
    for i in range(1):
        radius = random.uniform(0, domain_size_km / 2)
        angle = random.uniform(0, math.pi * 2)
        dong_target.append(
            target(radius * math.cos(angle) + 15, radius * math.sin(angle) + 15, random.uniform(0, 2 * math.pi),
                   speed_s))
    for i in range(4):
        radius = random.uniform(0, domain_size_km / 2)
        angle = random.uniform(0, math.pi * 2)
        jing_target.append(
            target(radius * math.cos(angle) + 15, radius * math.sin(angle) + 15, 0, 0))
    # dong_target = [target(5, 5, random.uniform(0, 2 * math.pi), speed_s)]
    # dong_target = []
    # jing_target = []
    return dong_target, jing_target


def fly_init():
    # 初始化飞行器
    fly1 = fly_object(5, 10)
    fly2 = fly_object(7.5, 7.5)
    fly3 = fly_object(12.5, 7.5)
    fly4 = fly_object(17.5, 7.5)
    fly5 = fly_object(22.5, 7.5)
    fly6 = fly_object(27.5, 7.5)
    fly7 = fly_object(32.5, 7.5)
    fly8 = fly_object(37.5, 30)

    # 初始化路径规划
    fly1_line = lujing()
    fly2_line = lujing()
    fly3_line = lujing()
    fly4_line = lujing()
    fly5_line = lujing()
    fly6_line = lujing()
    fly7_line = lujing()
    fly8_line = lujing()
    return [fly1, fly2, fly3,fly4,fly5,fly6,fly7,fly8], [fly1_line, fly2_line, fly3_line, fly4_line,fly5_line, fly6_line, fly7_line, fly8_line]


def draw_all():
    # 设置按钮
    font = pygame.font.Font(None, 40)
    bx1, by1, bw1, bh1 = 100, 40, 65, 38
    text1 = font.render("quit", True, 'red')
    bx2, by2, bw2, bh2 = 210, 40, 95, 38
    text2 = font.render("restart", True, 'red')
    bx3, by3, bw3, bh3 = 350, 40, 195, 38
    text3 = font.render("stop/continue", True, 'red')
    bx4, by4, bw4, bh4 = 650, 40, 195, 38

    circle_radius_px = domain_size_km / 2 * scale  # 圆的半径，单位：像素
    circle_center = (screen_size / 2 + 100, screen_size / 2 + 100)  # 圆心位置

    # 绘制背景
    screen.fill((255, 255, 255))
    pygame.draw.circle(screen, (255, 0, 255), circle_center, int(circle_radius_px), 2)  # 绘制圆
    pygame.draw.rect(screen, (255, 0, 0), (100, 100, 600, 600), 2)

    # 绘制按钮
    pygame.draw.rect(screen, 'black', (bx1, by1, bw1, bh1), 2)
    screen.blit(text1, (bx1 + 5, by1 + 5))
    pygame.draw.rect(screen, 'black', (bx2, by2, bw2, bh2), 2)
    screen.blit(text2, (bx2 + 5, by2 + 5))
    pygame.draw.rect(screen, 'black', (bx3, by3, bw3, bh3), 2)
    screen.blit(text3, (bx3 + 5, by3 + 5))


first_flag = 0
total_num = 0
pygame.init()
draw_flag = 1
pygame.display.set_caption("目标搜寻仿真")
screen.fill((255, 255, 255))
fly_uint, line_uint = fly_init()
dong1, jing1 = target_init()


def fly_to_target(fly_id, jing, dong):
    global run_time, line_uint, total_num

    fly_all = []
    for i in fly_id:
        fly_all.append(fly_uint[i])
    # dong_target, jing_target = target_init()
    dong_target = dong
    jing_target = dong + jing
    # print(fly_uint[0].speed)
    # for i in range(len(jing_target)):
    #     print("finish",jing_target[i])
    #     print("finish",i,jing_target[i].finish)
    draw_all()
    # 任务分配
    for ff in fly_all:
        if ff.finish == 1:
            task_assignment(fly_all, jing_target, dong_target)
            break

    if total_num != len(jing_target):
        total_num = len(jing_target)
        task_assignment(fly_all, jing_target, dong_target)

    # 更新目标位置
    for dong in dong_target:
        dong.update()
        dong.detect(fly_all)
        if dong.finish == 1:
            continue
        dong.draw("red", 2)

    for i in range(len(dong_target), len(jing_target)):
        jing_target[i].update()
        if jing_target[i].finish == 1:
            # logging.info(i, "finish")
            continue
        jing_target[i].detect(fly_all)
        
        jing_target[i].draw("blue", 2)

        # print(fly1.object_num, fly2.object_num, fly3.object_num)
    # 轨迹规划
    for i in range(len(fly_all)):
        if not fly_all[i].dis:
            if fly_all[i].object_num >= len(dong_target):
                line_uint[i].update(jing_target[fly_all[i].object_num], fly_all[i])
            else:
                line_uint[i].update(dong_target[fly_all[i].object_num], fly_all[i])
                dong_target[fly_all[i].object_num].draw_line("red", 3)
        else:
            if fly_all[i].last_object >= len(dong_target):
                line_uint[i].update(jing_target[fly_all[i].last_object], fly_all[i])
            elif fly_all[i].last_object >= 0:
                line_uint[i].update(dong_target[fly_all[i].last_object], fly_all[i])
                dong_target[fly_all[i].last_object].draw_line("red", 3)
            else:
                fly_all[i].no_target()
    
    # # draw
    # clock.tick(1000)  # 控制帧率
    pygame.display.flip()
    # print(len(fly_uint))
    return fly_all, jing_target, dong_target
    # 退出pygame
    # pygame.quit()


def fangzhen():
    # 初始化pygame
    pygame.init()
    global run_time, draw_flag

    draw_flag = 1

    # 设置窗口
    pygame.display.set_caption("目标搜寻仿真")

    dong_target, jing_target = target_init()

    # 初始化飞行器
    fly_uint, line_uint = fly_init()

    # 设置按钮
    font = pygame.font.Font(None, 40)
    bx1, by1, bw1, bh1 = 100, 40, 65, 38
    bx2, by2, bw2, bh2 = 210, 40, 95, 38
    bx3, by3, bw3, bh3 = 350, 40, 195, 38
    bx4, by4, bw4, bh4 = 650, 40, 195, 38

    # 主循环
    running = True
    clock = pygame.time.Clock()
    screen.fill((255, 255, 255))
    stop_flag = False
    stop_flag1 = False

    while running:

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # 按钮事件
        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            if bx1 + bw1 >= mx >= bx1 and by1 + bh1 >= my >= by1:
                pygame.quit()
                break
            if bx2 + bw2 >= mx >= bx2 and by2 + bh2 >= my >= by2:
                # 初始化目标
                dong_target, jing_target = target_init()
                # 初始化飞行器
                fly_uint, line_uint = fly_init()
                # 重置运行时间
                run_time = 0
            if bx3 + bw3 >= mx >= bx3 and by3 + bh3 >= my >= by3:
                stop_flag = True
        # 暂停按钮
        if event.type == pygame.MOUSEBUTTONUP:
            mx, my = event.pos
            if bx3 + bw3 >= mx >= bx3 and by3 + bh3 >= my >= by3:
                if stop_flag:
                    stop_flag1 = not stop_flag1
                    stop_flag = False
        draw_all()
        if stop_flag1:
            continue

        if fly_uint[0].dis and fly_uint[1].dis and fly_uint[2].dis and fly_uint[3].dis:
            text4 = font.render(str(run_time // 100) + "s", True, 'red')
            screen.blit(text4, (bx4 + 5, by4 + 5))
            run_time -= 1
        else:
            text4 = font.render(str(run_time // 100) + "s", True, 'blue')
            screen.blit(text4, (bx4 + 5, by4 + 5))

        run_time += 1

        # 任务分配
        task_assignment(fly_uint, jing_target, dong_target)

        # 更新目标位置
        for dong in dong_target:
            dong.update()
            dong.detect(fly_uint)
            if dong.finish == 1:
                continue
            dong.draw("red", 2)

        for i in range(len(dong_target), len(jing_target)):
            jing_target[i].update()
            jing_target[i].detect(fly_uint)
            if jing_target[i].finish == 1:
                continue
            jing_target[i].draw("blue", 2)
        # 盘旋调试代码
        # fly_uint[0].object_num = 0
        # fly_uint[0].dis = 0
        # if dong_target[0].finish == 1:
        #     fly_uint[0].pan = 1

        # print(fly1.object_num, fly2.object_num, fly3.object_num)
        # 轨迹规划
        for i in range(len(fly_uint)):
            if not fly_uint[i].dis:
                if fly_uint[i].object_num >= len(dong_target):
                    line_uint[i].update(jing_target[fly_uint[i].object_num], fly_uint[i])
                else:
                    line_uint[i].update(dong_target[fly_uint[i].object_num], fly_uint[i])
                    dong_target[fly_uint[i].object_num].draw_line("red", 3)
            else:
                fly_uint[i].no_target()

        pygame.display.flip()
        clock.tick(1000)  # 控制帧率

    # 退出pygame
    pygame.quit()
fly_last_id = []
def saomiao(fly_id):
    global fly_last_id

    draw_all()
    fly_num = len(fly_id)
    fly_xy=[]
    for i in range(fly_num):
        fly = fly_uint[fly_id[i]]
        if line_uint[fly_id[i]].saomiao_start == 0 and fly_last_id != fly_id:
            line_uint[fly_id[i]].saomiao_init = 0
        line_uint[fly_id[i]].saomiao([domain_size_km / fly_num * i, domain_size_km], [domain_size_km / fly_num * (i + 1), 0],
                             fly)
        fly_xy.append(fly)
    fly_last_id = fly_id
    pygame.display.flip()
    return fly_xy

fly_last_id1 = []
def saomiao1(fly_id):
    global fly_last_id1

    draw_all()
    fly_num = len(fly_id)
    fly_xy=[]
    for i in range(fly_num):
        fly = fly_uint[fly_id[i]]
        if line_uint[fly_id[i]].saomiao_start == 0 and fly_last_id1 != fly_id:
            line_uint[fly_id[i]].saomiao_init = 0
        line_uint[fly_id[i]].saomiao([domain_size_km / fly_num * i, domain_size_km], [domain_size_km / fly_num * (i + 1), 0],
                             fly)
        fly_xy.append(fly)
    fly_last_id1 = fly_id
    pygame.display.flip()
    return fly_xy


def attack(fly_id, target_id,jing_target, dong_target):
    finish = 0
    target_all = dong_target + jing_target
    for i in range(len(fly_id)):
        speed_flag = 1
        fly = fly_uint[fly_id[i]]
        target = target_all[target_id[i]]
        target_angle = get_bearing_loc_rad((fly.x, fly.y), (target.x, target.y))
        if draw_flag:
            pygame.draw.aaline(screen, "black", (int(fly.x * scale) + 100, 700 - int(fly.y * scale)),
                               (int(target.x * scale) + 100, 700 - int(target.y * scale)), 2)
        if abs(target_angle - fly.angle) > (0.1 * math.pi):
            speed_flag = -1
        fly.update(target_angle, 0, speed_flag)
        if get_distance(fly.x, fly.y, target.x, target.y) < 0.01:
            finish = 1
    return finish,fly_uint

if __name__ == "__main__":
    # fangzhen()
    time1 = 0
    dong_target, jing_target = [], []
    fly_num = [0,1,2,3,4,5]
    while True:
        time.sleep(0.001)
        draw_all()
        saomiao(fly_num)
        pygame.display.flip()
        # fly_to_target(jing_target, dong_target)
        # time1 += 1
        # if time1 % 200 == 0:
        #     dong, target1 = target_init()
        #     jing_target.append(target1[0])
        #     dong_target.append(dong[0])
        # if time1 > 210:
        #     time1 -= 1
        # print(time1)
