import nashpy as nash
import numpy as np
import math
import time


# 定义支付矩阵（示例：囚徒困境）
A = np.array([[-1, -3],  # Player 1 的支付矩阵
              [ 0, -2]]) 
B = np.array([[-1,  0],  # Player 2 的支付矩阵
              [-3, -2]])


# 8个承诺
# A = [
#     [3, 1, 7, 2],  # ✅ 此列最大值7在列2
#     [2, 4, 5, 3]
# ]

# B = [
#     [5, 2, 9, 1],  # ✅ 此行最大值9在列2
#     [3, 6, 4, 7]
# ]

# 16个承诺
# A = [
#     [ 1,  2,  3,  5],
#     [ 5,  6,  7,  8],
#     [ 9, 10, 11, 20],  # ✅ 此列最大值20在列3
#     [13, 14, 15, 16]
# ]

# B = [
#     [ 4,  3,  2,  1],
#     [ 8,  7,  6,  5],
#     [12, 11, 10, 25],  # ✅ 此行最大值25在列3
#     [16, 15, 14, 13]
# ]

# 32个承诺
# A = [
#     [ 1,  2,  3,  4,  5,  6,  7,  8],
#     [ 9, 10, 11, 12, 13, 14, 15, 16],
#     [17, 18, 19, 20, 21, 22, 23, 24],
#     [25, 26, 27, 28, 29, 35, 31, 32]  # ✅ 此列最大值35在列5
# ]

# B = [
#     [ 8,  7,  6,  5,  4,  3,  2,  1],
#     [16, 15, 14, 13, 12, 11, 10,  9],
#     [24, 23, 22, 21, 20, 19, 18, 17],
#     [32, 31, 30, 29, 28, 40, 27, 25]  # ✅ 此行最大值40在列5
# ]

def generate_strategies(player1_commitments_number, player2_commitments_number):
    player1_layer_node_num = []
    player2_layer_node_num = []
    player1_total_num = 1
    player2_total_num = 1
    
    for i in range(player1_commitments_number):
        player1_layer_node_num.append(2**(2*i))
        
    for j in range(player2_commitments_number):
        player2_layer_node_num.append(2**(2*j+1))
    
    for player1_node_num in player1_layer_node_num:
        player1_total_num = player1_total_num * 2 ** player1_node_num
        
    for player2_node_num in player2_layer_node_num:
        player2_total_num = player2_total_num * 2 ** player2_node_num
        
    # for player1_num in player1_layer_num:
    #     player1_total_num = player1_total_num * player1_num
    # for player2_num in player2_layer_num:
    #     player2_total_num = player2_total_num * player2_num
        
    # print("player1_layer_node_num = ",player1_layer_node_num)
    # print("player2_layer_node_num = ",player2_layer_node_num)
    print("player1_total_num = ",player1_total_num,"\t","player2_total_num = ",player2_total_num)
    return player1_total_num, player2_total_num
            

def calculate_tree_edges(N: int) -> tuple:
    """
    计算满二叉树奇数层和偶数层的边数
    :param N: 满二叉树的节点总数 (必须满足 N = 2^h -1 )
    :return: (奇数层边数, 偶数层边数)
    """
    # 验证输入合法性
    if N < 1:
        raise ValueError("节点数必须 ≥1")
    if (N + 1) & N != 0:
        raise ValueError("非满二叉树结构，节点数应为 2^h -1 形式")

    h = int(math.log2(N + 1))  # 计算树的高度
    
    # 等比数列求和公式计算边数
    odd_terms = h // 2
    even_terms = (h - 1) // 2
    
    # 奇数层边数总和 (层1,3,5...的父节点边)
    S_odd = (2 * (4**odd_terms - 1)) // 3
    
    # 偶数层边数总和 (层2,4,6...的父节点边)
    S_even = (4 * (4**even_terms - 1)) // 3
    
    return (S_odd, S_even)


def generate_game_matrix(m, n, min_val=-100, max_val=100):
    """
    生成保证存在纯策略纳什均衡的双矩阵博弈
    :param m: 玩家1的策略数量 (行数)
    :param n: 玩家2的策略数量 (列数)
    :param min_val: 支付值的最小范围
    :param max_val: 支付值的最大范围
    :return: 支付矩阵A, B (numpy数组)
    """
    # 输入验证
    if m < 1 or n < 1:
        raise ValueError("策略数量必须 ≥1")
    
    # 随机选择均衡点
    eq_row = np.random.randint(m)
    eq_col = np.random.randint(n)
    
    # 生成玩家1的支付矩阵A
    A = np.random.randint(min_val, max_val, (m, n))
    
    # 确保A矩阵的均衡点列最大
    original_col_max = A[:, eq_col].max()
    A[eq_row, eq_col] = original_col_max + abs(max_val - min_val)  # 保证唯一最大值
    
    # 生成玩家2的支付矩阵B
    B = np.random.randint(min_val, max_val, (m, n))
    
    # 确保B矩阵的均衡点行最大
    original_row_max = B[eq_row, :].max()
    B[eq_row, eq_col] = original_row_max + abs(max_val - min_val)
    
    return A, B

def find_pure_nash_equilibria(A, B):
    """
    通过暴力搜索找到所有纯策略纳什均衡
    :param A: 玩家1的收益矩阵 (二维列表或numpy数组)
    :param B: 玩家2的收益矩阵 (二维列表或numpy数组)
    :return: 包含所有纯策略纳什均衡的列表，元素为元组 (row, col)
    """
    # 输入验证
    if len(A) != len(B) or (len(A) > 0 and len(A[0]) != len(B[0])):
        raise ValueError("矩阵维度不匹配")

    m = len(A)          # 玩家1的策略数
    n = len(A[0]) if m > 0 else 0  # 玩家2的策略数
    equilibria = []

    # 遍历所有可能的策略组合
    for i in range(m):
        for j in range(n):
            # 检查玩家1的最优响应
            is_player1_best = A[i][j] == max(row[j] for row in A)
            
            # 检查玩家2的最优响应
            is_player2_best = B[i][j] == max(B[i])
            
            if is_player1_best and is_player2_best:
                equilibria.append((i, j))
    
    return equilibria

m,n = generate_strategies(1,1)

# m,n = calculate_tree_edges(2**6-1)
A,B = generate_game_matrix(m,n)
# print(A)
# print(B)

# game = nash.Game(A, B)

# 找到所有纳什均衡（包含混合策略）
# all_equilibria = list(game.support_enumeration())

# 过滤纯策略均衡
# pure_equilibria = []
# for eq in all_equilibria:
#     # 检查每个玩家的策略是否为纯策略 (所有概率为0或1)
#     if all( (x == 0 or x == 1) for x in np.concatenate(eq) ):
#         pure_equilibria.append(eq)

test_list = [[2,2,2,2],
             [3,3,3,3]]


i = 0

start = time.perf_counter()
pure_EQ = find_pure_nash_equilibria(A,B)
# for row in test_list:
#     for item in row:
#         i += 1
        # print(item)
elapsed = time.perf_counter() - start
print(f"代码执行耗时：{elapsed:.6f} 秒")

# print("纯策略纳什均衡：", pure_EQ)

# print("2**256 = ",2**256)