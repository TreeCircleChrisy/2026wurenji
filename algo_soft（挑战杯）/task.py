import random
import math

units = []
static_targets = []
move_targets = []
all_targets = []


# 计算两点之间的欧几里得距离
def calculate_distance(point1, point2):
    return math.sqrt((point1[0] - point2[0]) ** 2 + (point1[1] - point2[1]) ** 2)


# 定义适应度函数（总路径最短）
def fitness(assignment):
    total_distance = 0
    for unit_idx, path in enumerate(assignment):
        if unit_idx == len(units):
            break
        if not path:
            continue
        # 从单位出发到第一个目标
        total_distance += calculate_distance(units[-1 * assignment[unit_idx + len(units)][0] - 1], all_targets[path[0]])
        if path[0] < len(move_targets):
            total_distance += total_distance * 0.0
        # 遍历路径中的目标
        for i in range(1, len(path)):
            total_distance += calculate_distance(all_targets[path[i - 1]], all_targets[path[i]])
            if path[i] < len(move_targets):
                total_distance += total_distance * 0.0
    return -total_distance  # 最小化总距离，适应度取负值


# 初始化种群
def initialize_population(pop_size, num_units, num_targets):
    population = []
    for _ in range(pop_size):
        # 随机分配目标到单位
        targets = list(range(num_targets))
        random.shuffle(targets)
        indexs = list(range(num_units))
        random.shuffle(indexs)
        assignment = [[] for _ in range(num_units * 2)]
        for i, target in enumerate(targets):
            assignment[i % num_units].append(target)
        for i, index in enumerate(indexs):
            assignment[num_units + i].append(-1 * index - 1)
        population.append(assignment)
    return population


# 选择操作（轮盘赌选择）
def selection(population, fitness_scores):
    # 计算偏移量
    delta = abs(min(fitness_scores)) + 0.1
    total_fitness = sum(fitness_scores) + len(fitness_scores) * delta
    # 计算选择概率
    probabilities = [(score + delta) / total_fitness for score in fitness_scores]
    selected = random.choices(population, weights=probabilities, k=len(population))
    return selected


# 交叉操作（单点交叉）
def crossover(parent1, parent2):
    num_units = len(parent1)
    child1 = [[] for _ in range(num_units)]
    child2 = [[] for _ in range(num_units)]
    len_all = []
    parent1_list = []
    parent2_list = []
    child1_list = []
    child2_list = []

    for unit_idx in range(num_units):
        len_all.append(len(parent1[unit_idx]))
        for x in parent1[unit_idx]:
            parent1_list.append(x)
        for x in parent2[unit_idx]:
            parent2_list.append(x)
    # 选择交叉点
    point1 = random.randint(0, len(all_targets))
    point2 = random.randint(point1, len(all_targets))
    # 复制父代的片段
    for x in range(point1, point2):
        child1_list.append(parent2_list[x])
        child2_list.append(parent1_list[x])
    # 补充剩余目标
    for x in range(len(all_targets)):
        if parent1_list[x] not in child1_list:
            child1_list.append(parent1_list[x])
        if parent2_list[x] not in child2_list:
            child2_list.append(parent2_list[x])

    # 选择交叉点
    point1 = random.randint(len(all_targets), len(all_targets) + len(units))
    point2 = random.randint(point1, len(all_targets) + len(units))
    # 复制父代的片段
    for x in range(point1, point2):
        child1_list.append(parent2_list[x])
        child2_list.append(parent1_list[x])
    # 补充剩余目标
    for x in parent1_list:
        if x not in child1_list:
            child1_list.append(x)
    for x in parent2_list:
        if x not in child2_list:
            child2_list.append(x)

    index_1 = 0
    for unit_idx in range(num_units):
        child1[unit_idx] = child1_list[index_1:index_1 + len_all[unit_idx]]
        child2[unit_idx] = child2_list[index_1:index_1 + len_all[unit_idx]]
        index_1 += len_all[unit_idx]
    return child1, child2


# 变异操作（随机交换）
def mutate(assignment, mutation_rate):
    if random.random() < mutation_rate:
        num_units = len(assignment)
        len_all = []
        parent1_list = []

        for unit_idx in range(num_units):
            len_all.append(len(assignment[unit_idx]))
            for x in assignment[unit_idx]:
                parent1_list.append(x)
        if len(all_targets) > 1:
            idx1, idx2 = random.sample(range(len(all_targets)), 2)
            parent1_list[idx1], parent1_list[idx2] = parent1_list[idx2], parent1_list[idx1]

        if len(units) > 1:
            idx1, idx2 = random.sample(range(len(all_targets), len(parent1_list)), 2)
            parent1_list[idx1], parent1_list[idx2] = parent1_list[idx2], parent1_list[idx1]

        index_1 = 0
        for unit_idx in range(num_units):
            assignment[unit_idx] = parent1_list[index_1:index_1 + len_all[unit_idx]]
            index_1 += len_all[unit_idx]

    return assignment


# 遗传算法主函数
def genetic_algorithm(pop_size, num_generations, mutation_rate):
    num_units = len(units)
    num_targets = len(all_targets)
    population = initialize_population(pop_size, num_units, num_targets)
    best_fitness = -999999999

    for generation in range(num_generations):
        # 计算适应度
        fitness_scores = [fitness(assignment) for assignment in population]

        # 输出当前最优解
        b_fitness = max(fitness_scores)
        if b_fitness > best_fitness:
            best_fitness = b_fitness
            best_assignment = population[fitness_scores.index(max(fitness_scores))]
        # print(f"Generation {generation + 1}: Best Fitness = {b_fitness}")

        # 选择
        selected_population = selection(population, fitness_scores)

        # 交叉
        new_population = []
        for i in range(0, pop_size, 2):
            parent1 = selected_population[i]
            parent2 = selected_population[i + 1] if i + 1 < pop_size else selected_population[0]
            child1, child2 = crossover(parent1, parent2)
            new_population.extend([child1, child2])

        # 变异
        population = [mutate(assignment, mutation_rate) for assignment in new_population]

    # 返回最优解
    fitness_scores = [fitness(assignment) for assignment in population]
    b_fitness = max(fitness_scores)
    if b_fitness > best_fitness:
        best_fitness = b_fitness
        best_assignment = population[fitness_scores.index(max(fitness_scores))]
    # print(f"Generation {generation + 1}: Best Fitness = {b_fitness}")

    return best_assignment, max(fitness_scores)


def task_a(fly_uint, dong):
    global units, all_targets, move_targets

    units = []
    move_targets = []
    dong_index = []
    fly_index = []

    for fly in fly_uint:
        if fly and (not fly.pan):
            units.append([fly.x, fly.y])
            fly_index.append(fly)

    for i in range(len(dong)):
        if not dong[i].finish:
            move_targets.append([dong[i].old_x, dong[i].old_y])
            dong_index.append(i)

    # print("dong:", dong_index)
    # if len(dong_index) >= 3:
    #     units = [(fly_1.x, fly_1.y), (fly_2.x, fly_2.y), (fly_3.x, fly_3.y)]
    # elif len(dong_index) == 2:
    #     units = [(fly_1.x, fly_1.y), (fly_2.x, fly_2.y)]
    # elif len(dong_index) == 1:
    #     units = [(fly_1.x, fly_1.y)]

    all_targets = move_targets

    pop_size = 300  # 种群大小
    num_generations = 60  # 迭代次数
    mutation_rate = 0.1  # 变异率
    best_assignment, min_dis = genetic_algorithm(pop_size, num_generations, mutation_rate)

    for i, path in enumerate(best_assignment):
        if i == len(units):
            break
        if path:
            if fly_index[-1 * best_assignment[i + len(units)][0] - 1].object_num == dong_index[path[0]]:
                fly_index[-1 * best_assignment[i + len(units)][0] - 1].object_num = dong_index[path[0]]
            else:
                if fly_index[-1 * best_assignment[i + len(units)][0] - 1].object_num != -1:
                    fly_index[-1 * best_assignment[i + len(units)][0] - 1].last_object = fly_index[
                    -1 * best_assignment[i + len(units)][0] - 1].object_num
                fly_index[-1 * best_assignment[i + len(units)][0] - 1].object_num = dong_index[path[0]]
                fly_index[-1 * best_assignment[i + len(units)][0] - 1].find = 0
        else:
            if fly_index[-1 * best_assignment[i + len(units)][0] - 1].object_num != -1:
                fly_index[-1 * best_assignment[i + len(units)][0] - 1].last_object = fly_index[
                    -1 * best_assignment[i + len(units)][0] - 1].object_num
                fly_index[-1 * best_assignment[i + len(units)][0] - 1].object_num = -1
            # fly_index[-1 * best_assignment[i + len(units)][0] - 1].find = 0
    # if best_assignment[0]:
    #     fly_1.object_num = dong_index[best_assignment[0][0]]
    # if best_assignment[1]:
    #     fly_2.object_num = dong_index[best_assignment[1][0]]
    # if best_assignment[2]:
    #     fly_3.object_num = dong_index[best_assignment[2][0]]


def task_b(fly_uint, jing, len_dong):
    global units, all_targets, move_targets

    units = []
    move_targets = []
    jing_index = []
    fly_index = []

    for fly in fly_uint:
        if fly and (not fly.pan):
            units.append([fly.x, fly.y])
            fly_index.append(fly)

    for i in range(len_dong, len(jing)):
        if not jing[i].finish:
            move_targets.append([jing[i].x, jing[i].y])
            jing_index.append(i)
    # print("jing:", dong_index)

    # if len(jing_index) == 1:
    #     fly_index[0].object_num = jing_index[0]
    #     return
    # if len(dong_index) >= 3:
    #     units = [(fly_1.x, fly_1.y), (fly_2.x, fly_2.y), (fly_3.x, fly_3.y)]
    # elif len(dong_index) == 2:
    #     units = [(fly_1.x, fly_1.y), (fly_2.x, fly_2.y)]
    # elif len(dong_index) == 1:
    #     units = [(fly_1.x, fly_1.y)]

    all_targets = move_targets

    pop_size = 300  # 种群大小
    num_generations = 60  # 迭代次数
    mutation_rate = 0.1  # 变异率
    best_assignment, min_dis = genetic_algorithm(pop_size, num_generations, mutation_rate)

    for i, path in enumerate(best_assignment):
        if i == len(units):
            break
        if path:
            if fly_index[-1 * best_assignment[i + len(units)][0] - 1].object_num == jing_index[path[0]]:
                fly_index[-1 * best_assignment[i + len(units)][0] - 1].object_num = jing_index[path[0]]
            else:
                if fly_index[-1 * best_assignment[i + len(units)][0] - 1].object_num != -1:
                    fly_index[-1 * best_assignment[i + len(units)][0] - 1].last_object = fly_index[
                    -1 * best_assignment[i + len(units)][0] - 1].object_num
                fly_index[-1 * best_assignment[i + len(units)][0] - 1].object_num = jing_index[path[0]]
                fly_index[-1 * best_assignment[i + len(units)][0] - 1].find = 0
        else:
            if fly_index[-1 * best_assignment[i + len(units)][0] - 1].object_num != -1:
                fly_index[-1 * best_assignment[i + len(units)][0] - 1].last_object = fly_index[
                    -1 * best_assignment[i + len(units)][0] - 1].object_num
                fly_index[-1 * best_assignment[i + len(units)][0] - 1].object_num = -1
    # if best_assignment[0]:
    #     fly_1.object_num = dong_index[best_assignment[0][0]]
    # if best_assignment[1]:
    #     fly_2.object_num = dong_index[best_assignment[1][0]]
    # if best_assignment[2]:
    #     fly_3.object_num = dong_index[best_assignment[2][0]]


def example():
    # 定义单位和目标的坐标
    global units, all_targets, static_targets, move_targets
    units = [(0, 0), (10, 10), (20, 20)]  # 我方三个单位的坐标
    static_targets = [(5, 5), (15, 15), (25, 25), (30, 30)]  # 敌方5个目标的坐标
    move_targets = [(2, 2), (12, 12), (22, 22), (32, 32)]  # 敌方5个目标的坐标
    # move_targets = []
    all_targets = move_targets + static_targets  # 所有目标
    all_targets = [(11, 11), (21, 21)]

    # 运行遗传算法
    pop_size = 300  # 种群大小
    num_generations = 60  # 迭代次数
    mutation_rate = 0.1  # 变异率
    best_assignment, min_dis = genetic_algorithm(pop_size, num_generations, mutation_rate)

    # 输出最优分配方案
    print("\nBest Assignment:")
    total_distance = 0
    for unit_idx, path in enumerate(best_assignment):
        if unit_idx == len(units):
            break
        print(f"Unit {unit_idx + 1} Path:")
        if not path:
            print("  No targets assigned.")
            continue
        # 从单位出发到第一个目标
        distance = calculate_distance(units[-1 * best_assignment[unit_idx + len(units)][0] - 1], all_targets[path[0]])
        total_distance += distance
        if path[0] < len(move_targets):
            print(
                f"  {units[-1 * best_assignment[unit_idx + len(units)][0] - 1]} -> {all_targets[path[0]]} ***(Distance: {distance:.2f})")
        else:
            print(
                f"  {units[-1 * best_assignment[unit_idx + len(units)][0] - 1]} -> {all_targets[path[0]]} (Distance: {distance:.2f})")
        # 遍历路径中的目标
        for i in range(1, len(path)):
            distance = calculate_distance(all_targets[path[i - 1]], all_targets[path[i]])
            total_distance += distance
            if path[i] < len(move_targets):
                print(f"  {all_targets[path[i - 1]]} -> {all_targets[path[i]]} ***(Distance: {distance:.2f})")
            else:
                print(f"  {all_targets[path[i - 1]]} -> {all_targets[path[i]]} (Distance: {distance:.2f})")
    print(f"Total Distance: {total_distance:.2f}")


if __name__ == "__main__":
    example()
