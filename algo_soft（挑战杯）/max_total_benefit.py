import itertools
import random

# 随机生成参数
def generate_parameters():
    # 生成子弹数量和目标数量，确保目标数量小于子弹数量
    bullet_count = random.randint(5, 8)             #子弹数量
    target_count = random.randint(2, bullet_count - 1)          #目标数量
    
    # 生成各目标需弹量，总和小于子弹总数
    max_S = bullet_count - 1             #各目标最大需弹量之和
    S = random.randint(target_count, max_S)   # 总需弹量
    
    # 使用stars and bars方法分配需弹量       #隔板法进行排列组合
    increments = [0] * target_count      # 初始化一个全0列表，长度=目标数量
    for _ in range(S - target_count):     # 循环 (总需弹量 - 目标数量) 次
        increments[random.randint(0, target_count-1)] += 1   # 随机选一个目标，增加它的额外需弹量
    target_required_shots = [1 + inc for inc in increments]  # 最终需弹量 = 基础1 + 额外增量   
    # 因为每个目标至少需要1发子弹，基础需弹量总和是 target_count
    # S - target_count 是需要额外分配的子弹数量
    # 通过随机撒点的方式，将这些额外子弹分配到不同目标上


    # 生成收益矩阵，确保每个目标有足够的有效子弹
    benefit_matrix = [[0]*target_count for _ in range(bullet_count)]  # 生成一个 二维列表，维度为 bullet_count × target_count
    current_bullet = 0
    
    # 分配独有子弹（保证每个目标至少有其需弹量的有效子弹）
    for j in range(target_count): # 遍历每个目标
        req = target_required_shots[j] # 当前目标需要的子弹数
        for _ in range(req): 
            benefit_matrix[current_bullet][j] = random.randint(1, 10)
            current_bullet += 1
    
    # 处理剩余子弹，随机分配收益
    for i in range(current_bullet, bullet_count):
        # num_targets = random.randint(1, target_count) 随机决定当前子弹可以攻击的目标数量（1到全部目标）。
        # 从所有目标（range(target_count)）中无重复地随机选择 num_targets 个目标索引。
        targets = random.sample(range(target_count), random.randint(1, target_count))
        for j in targets:  # 为子弹i对目标j分配1-10的随机收益
            benefit_matrix[i][j] = random.randint(1, 10)
    
    return bullet_count, target_count, benefit_matrix, target_required_shots

# 初始化参数
bullet_count, target_count, benefit_matrix, target_required_shots = generate_parameters()

# 生成有效分配标记矩阵（0/1表示子弹是否可分配给目标）
valid_allocation_flags = [
    [1 if benefit != 0 else 0 for benefit in row]  # 遍历每行（子弹）
    for row in benefit_matrix
]

# 目标视角的分配矩阵
# 转置valid_allocation_flags矩阵（行：目标，列：子弹）
target_bullet_allocation = [
    [valid_allocation_flags[i][j] for i in range(bullet_count)] 
    for j in range(target_count)
]

# 收集有效分配索引
target_indices = [] # 存储有效分配对应的目标索引
bullet_indices = [] # 存储有效分配对应的子弹索引
for j in range(target_count): # 遍历每个目标
    for i in range(bullet_count): # 遍历每个子弹
        if target_bullet_allocation[j][i]: # 如果子弹i对目标j有效
            target_indices.append(j)
            bullet_indices.append(i)

# 动态生成各目标的可行组合
target_combinations = []
for j in range(target_count): # 对每个目标
    # 获取该目标所有有效子弹的索引
    # enumerate() 遍历目标 j 的子弹分配情况，返回 (索引i, 值val) 对
    # 循环遍历所有 (索引i, 值val) 对，只有当 val 为真（即非零值）时，保留对应的索引 i
    # 将所有满足条件的子弹索引 i 存入 available 列表
    available = [i for i, val in enumerate(target_bullet_allocation[j]) if val]
    required = target_required_shots[j] # 该目标需要的子弹数
    # 生成所有可能的C(n, required)组合，并转为集合存储
    target_combinations.append([
        set(combo) for combo in itertools.combinations(available, required)
    ])

    # itertools.combinations(available, required) 从 available（目标的有效子弹列表）中，选取 required（该目标需弹量）个子弹的所有组合
    # 若 available = [0, 2, 4]，required = 2，则生成 (0,2), (0,4), (2,4) 三个组合
    # set(combo) 将每个组合转换为集合


    
# 生成全局可行解
feasible_solutions = []
# 对三个目标的组合做笛卡尔积（所有可能的组合方式）
for solution_candidate in itertools.product(*target_combinations):
    # 合并所有子弹集合（自动去重）
    combined = set().union(*solution_candidate)
    # 验证总子弹数=各目标需弹量之和（确保没有重复使用）
    if len(combined) == sum(target_required_shots):
        feasible_solutions.append(solution_candidate)

# 计算最优解
max_benefit = 0 # 最大总收益
optimal = None  # 最优分配方案
for solution in feasible_solutions: # 遍历所有可行方案
    total = 0
    for target_idx, bullets in enumerate(solution): # 遍历每个目标的子弹集合
        for bullet in bullets: # 遍历该目标分配到的每发子弹
            total += benefit_matrix[bullet][target_idx] # 累加收益
    if total > max_benefit:
        max_benefit = total
        optimal = solution

# 输出结果
print("子弹数量:", bullet_count)
print("目标数量:", target_count)
print("各目标需弹量:", target_required_shots)
print("收益矩阵:")
for row in benefit_matrix:
    print(row)
print("最优分配方案:", optimal)
print("最大总收益:", max_benefit)

# ##############################
# # 0-1型分配整数规划求解算法，用于弹目匹配决策优化
# # 算法优势：将约束条件转化为组合优化问题
# ##############################

# import itertools

# # ========== 参数初始化 ==========
# bullet_count = 8  # 总子弹数量
# target_count = 3  # 目标数量
# benefit_matrix = [  # 子弹对目标的收益矩阵（行：子弹，列：目标）
#     [6, 0, 0],
#     [10, 10, 0],
#     [9, 10, 0],
#     [8, 8, 0],
#     [7, 0, 10],
#     [0, 7, 9],
#     [0, 0, 8],
#     [0, 0, 25]
# ]
# target_required_shots = [3, 2, 2]  # 各目标需弹量                  
# valid_allocation_flags = [  # 有效分配标记矩阵（初始全0）
#     [0, 0, 0],
#     [0, 0, 0],
#     [0, 0, 0],
#     [0, 0, 0],
#     [0, 0, 0],
#     [0, 0, 0],
#     [0, 0, 0],
#     [0, 0, 0]
# ]

# # 目标视角的分配矩阵（3个目标 x 8颗子弹）
# target_bullet_allocation = [
#     [0, 0, 0, 0, 0, 0, 0, 0],
#     [0, 0, 0, 0, 0, 0, 0, 0],
#     [0, 0, 0, 0, 0, 0, 0, 0]
# ]

# # ===== 构建有效分配标记矩阵 =====
# for bullet_idx in range(0, bullet_count):  # 遍历所有子弹
#     for target_idx in range(0, target_count):  # 遍历所有目标
#         if benefit_matrix[bullet_idx][target_idx] != 0:
#             valid_allocation_flags[bullet_idx][target_idx] = 1  # 标记有效分配，即打击有效

# # ===== 转换矩阵结构 =====
# # 将 valid_allocation_flags 转置存储到 target_bullet_allocation （目标视角）
# for target_idx in range(0, target_count):  # 遍历目标
#     for bullet_idx in range(0, bullet_count):  # 遍历子弹
#         if valid_allocation_flags[bullet_idx][target_idx] == 1:
#             target_bullet_allocation[target_idx][bullet_idx] = 1
# print(target_bullet_allocation[:][:])  # 打印目标-子弹有效分配矩阵

# # ===== 收集有效分配索引 =====
# target_indices = []  # 存储目标编号
# bullet_indices = []  # 存储子弹编号
# for target_idx in range(0, target_count):  # 遍历目标
#     for bullet_idx in range(0, bullet_count):  # 遍历子弹
#         if target_bullet_allocation[target_idx][bullet_idx] == 1:
#             target_indices.append(target_idx)
#             bullet_indices.append(bullet_idx)  
# print(target_indices[:], bullet_indices[:])  # 输出有效分配对（目标j，子弹i）

# # ===== 生成各目标的可行子弹组合 =====
# # 目标0：从[0,1,2,3,4]选3发
# target0_combinations = []
# target0_available_bullets = [0, 1, 2, 3, 4]  # 对目标0有效的子弹编号
# for combo in itertools.combinations(target0_available_bullets, 3): # 生成C(5,3)组合
#     target0_combinations.append(set(combo))  # 存储为集合

# # 目标1：从[1,2,3,5]选2发
# target1_combinations = []
# target1_available_bullets = [1, 2, 3, 5]  # 对目标1有效的子弹编号
# for combo in itertools.combinations(target1_available_bullets, 2):
#     target1_combinations.append(set(combo))

# # 目标2：从[4,5,6,7]选2发
# target2_combinations = []
# target2_available_bullets = [4, 5, 6, 7]  # 对目标2有效的子弹编号
# for combo in itertools.combinations(target2_available_bullets, 2):
#     target2_combinations.append(set(combo))

# # ===== 生成全局可行解 =====
# # 笛卡尔积组合所有目标的可行方案
# global_combinations = list(itertools.product(
#     target0_combinations,
#     target1_combinations,
#     target2_combinations
# ))

# feasible_solutions = []
# for solution_candidate in global_combinations:
#     combined_bullets = solution_candidate[0] | solution_candidate[1] | solution_candidate[2] # 合并所有子弹集合
#     if len(combined_bullets) == 7:  # 验证无重复子弹
#         feasible_solutions.append(solution_candidate)
# print(feasible_solutions[:])  # 输出所有可行分配方案

# # ===== 计算最优解 =====
# max_total_benefit = 0  # 最大总收益
# optimal_allocation = ()  # 最优分配方案

# for solution in feasible_solutions: # 遍历所有可行方案
#     current_benefit = 0  # 当前方案总收益
#     target_idx = 0  # 当前处理的目标索引
    
#     for bullet_set in solution:  # 遍历每个目标的子弹集合
#         for bullet_idx in bullet_set: # 当前目标分配的子弹集合
#             # 累加收益（target_bullet_allocation[target_idx][bullet_idx] 恒为1）
#             current_benefit += benefit_matrix[bullet_idx][target_idx] * target_bullet_allocation[target_idx][bullet_idx]
#         target_idx += 1
    
#     if current_benefit > max_total_benefit:
#         max_total_benefit = current_benefit # 更新最大收益
#         optimal_allocation = solution # 记录最优方案

# print("最优分配方案:", optimal_allocation)
# print("最大总收益:", max_total_benefit)