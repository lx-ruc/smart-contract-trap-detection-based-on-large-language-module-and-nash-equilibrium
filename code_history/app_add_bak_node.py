from enum import Enum
from collections import deque
import copy
from flask import Flask, render_template, jsonify,json,request
# from flask_sqlalchemy import SQLAlchemy
import json
import sys
import argparse
import re
import time

app = Flask(__name__)


class CommitmentStatus(Enum):
    ACT = 1
    BAS = 2
    SAT = 3
    EXP = 4
    VIO = 5


# 博弈树节点信息：承诺：commitment，孩子节点列表：children，父节点：parent
class TreeNode:
    global time_global
    _id_counter = 0  # Class-level variable to keep track of IDs
    def __init__(self, commitments, parent=None):
        tree_node_init_start_time = time_global.time()
        self.ID = TreeNode._id_counter  # Assign a unique ID to each node
        TreeNode._id_counter += 1  # Increment the ID counter
        self.commitments = commitments
        self.children = []
        self.parent = parent
        self.player = "root"
        self.payoff = None
        self.sub_game_path = []
        # print("tree_node_init.ID = ",self.ID,"commitments = ",[e.status.value for e in self.commitments])
            
        tree_node_init_end_time = time_global.time()
        # print(f"tree_node_init_time: {tree_node_init_end_time - tree_node_init_start_time}")

    def add_child(self, child):
        self.children.append(child)
    
    def reset_id_counter():
        TreeNode._id_counter = 0
    
    # 初始化一个全是ACT状态的根节点
    # 根节点的孩子节点是无条件承诺的n个节点，n=玩家个数
    def init(self,parent = None):
        players = set()
        for commitment in self.commitments:
            if commitment.initiators[0] not in players:
                players.add(commitment.initiators[0])
                
                
        for i in range(len(self.commitments)):
            self.commitments[i].status = CommitmentStatus.ACT
            self.commitments[i].p = False
            self.commitments[i].r = False
            self.commitments[i].tc = False
        commitments_cp = create_new_commitments(self.commitments)
        for i in range(len(commitments_cp)):
            if commitments_cp[i].Prerequisites == None:
                commitments_cp[i].status = CommitmentStatus.BAS
        for player in players:
            for i in range(len(self.commitments)):
                if commitments[i].initiators[0] == player:
                    flag = True
                    or_flag = False
                    and_opration = False
                    if commitments[i].Prerequisites == None or commitments[i].Prerequisites == '':
                        child_node = TreeNode(commitments=commitments_cp,parent=self)
                        child_node.player = player
                        self.children.append(child_node)
                        break
                    flag = get_state_change_flag(create_new_commitments(self.commitments),self.commitments[i].Prerequisites)
                    if flag:                               
                        child_node = TreeNode(commitments=commitments_cp,parent=self)
                        child_node.player = player
                        self.children.append(child_node)
                        break
                    

    # 打印树的结构
    def __str__(self, level=0):
        status = list()
        for term in self.commitments:
            status.append(term.status)
        ret = "\t" * level + f"{[e for e in status]}" + "\n"+"\n"
        for child in self.children:
            ret += child.__str__(level + 1)
        return ret
    
    # def __hash__(self):
    #     # Using the hash of commitment tuples and other attributes
    #     commitments_hash = hash(tuple(
    #         frozenset((
    #             commitment.commitment_id,
    #             commitment.status,
    #             tuple(commitment.initiators[0]),
    #             tuple(commitment.receivers[0]),
    #             tuple(sorted(commitment.Prerequisites.items() if commitment.Prerequisites else [])),
    #             commitment.time,
    #             tuple(commitment.Allpayoff) if commitment.Allpayoff else None
    #         ))
    #         for commitment in self.commitments
    #     ))

    #     return hash((commitments_hash, self.parent, self.player))
    
    
# 求树的高度、叶子节点数量、节点总数量
def tree_properties(root):
    if not root:
        return 0, 0, 0  # 如果树为空，高度、叶子节点数和总节点数均为0

    height = 0
    leaf_count = 0
    total_nodes = 0

    queue = deque([(root, 1)])  # 使用元组表示节点和其深度

    while queue:
        current_node, depth = queue.popleft()
        height = max(height, depth)
        total_nodes += 1

        if not current_node.children:
            leaf_count += 1
        else:
            for child in current_node.children:
                queue.append((child, depth + 1))

    return height, leaf_count, total_nodes


def parse_commitment_file(file_path):
    commitments = []
    with open(file_path, 'r', encoding='utf-8') as file:
        for line in file:
            values = line.strip().split(';')
            commitment_id = str(len(commitments) + 1)
            initiators = values[0].split(',')
            receivers = values[1].split(',')
            p = values[2]
            r = values[3].split(',')
            # 时间有两个（act_time_out,bas_time_out）
            time = values[4].split(' ')
            payoff = values[5].split(' ')
            commitments.append((commitment_id, initiators, receivers, p, r, time,payoff))
    return commitments


# 承诺类，仅用于初始化，后续的状态转移用因果图实现
class Commitment:
    def __init__(self, commitment_id, initiators, receivers, Prerequisites, result, time,payoff = None):
        # print(commitment_id, initiators, receivers, Prerequisites, result, time)
        # 承诺id
        self.commitment_id = commitment_id
        # 动作发出者（可能是多个）
        self.initiators = initiators
        # 动作接受者（可能是多个）
        self.receivers = receivers
        # 三个布尔变量 p r tc 用于确定当前承诺的状态
        # 前提条件 [依赖承诺id：依赖承诺状态]
        # 结果
        self.r = False
        result_dependent = result[1]
        result = result[0]
        self.result = result
        if result == '':
            self.result = None
        if result_dependent == '':
            self.result_Prerequisites = None
        else:
            self.result_Prerequisites = result_dependent
        # 时间，time是act_timeout,time_vio是vio_timeout,如果时间是无穷，则用-1表示
        self.time = int(time[0])
        self.time_vio = int(time[1])
        # payoff [SAT_PAYOFF,EXP_PAYOFF,VIO_PAYOFF]
        self.Allpayoff = payoff
        # 当前承诺最终状态的收益
        self.finalpayoff = None
        if Prerequisites == '' or Prerequisites == None:
            self.status = CommitmentStatus.BAS
            self.p = True
        else:
            self.status = CommitmentStatus.ACT
            self.p = False
        # 用字典存合约之间的依赖关系
        if Prerequisites == '' or Prerequisites == None:
            self.Prerequisites = None
        else:
            self.Prerequisites = Prerequisites
        # 承诺状态的最终收益
        if self.status == CommitmentStatus.SAT:
            if commitments[i].initiators[0] == "player1":
                commitments[i].finalpayoff = [-1*int(commitments[i].Allpayoff[0]),1*int(commitments[i].Allpayoff[1])]
            else:
                commitments[i].finalpayoff = [1*int(commitments[i].Allpayoff[0]),-1*int(commitments[i].Allpayoff[1])]
        elif self.status == CommitmentStatus.EXP:
            self.finalpayoff = self.Allpayoff[1]
        elif self.status == CommitmentStatus.VIO:
            self.finalpayoff = self.Allpayoff[2]
            
    def __eq__(self, other):
        if isinstance(other, Commitment):
            return (
                self.commitment_id == other.commitment_id and
                self.initiators == other.initiators and
                self.receivers == other.receivers and
                self.Prerequisites == other.Prerequisites and
                self.result == other.result and
                self.time == other.time and
                self.Allpayoff == other.Allpayoff
            )
        return False

    def __hash__(self):
        # 使用属性值的哈希值来生成类的哈希值
        return hash((
            self.commitment_id,
            tuple(self.initiators),
            tuple(self.receivers),
            tuple(sorted(self.Prerequisites.items() if self.Prerequisites else [])),
            self.result,
            self.time,
            tuple(self.Allpayoff) if self.Allpayoff else None
        ))

# 判断是否有相同的类实例
# def has_duplicate_objects(commitment_list,treeNode):
#     seen = set()
#     for obj in commitment_list:
#         if obj in seen:
#             return True
#         seen.add(obj)
#     return False

def has_duplicate_nodes(node_list):
    seen_nodes = set()
    for node in node_list:
        status_list = [e.status.value for e in node.commitments]
        if str(status_list) in seen_nodes:
            return True
        else:
            seen_nodes.add(str(status_list))
    return False

def create_new_commitments(commitments):
    # print("____begin_create_new_commitments____")
    global time_global
    create_new_commitments_start_time = time.time()
    commitments_list = list()
    for commitment in commitments:
        new_commitment_start_time = time.time()
        # id=13 耗时7s [3, 3, 3, 3, 4, 3, 5, 3, 3, 3, 3, 3, 3, 5, 5]
        new_commitment = Commitment(commitment_id=commitment.commitment_id,initiators=commitment.initiators,receivers=commitment.receivers,Prerequisites=commitment.Prerequisites,result=(commitment.result,commitment.result_Prerequisites),time=(commitment.time,commitment.time_vio),payoff=commitment.Allpayoff)
        new_commitment_end_time = time.time()
        # print(f"new_commitment_time = {new_commitment_end_time - new_commitment_start_time}")
        new_commitment.status = commitment.status
        commitments_list.append(new_commitment)
    create_new_commitments_end_time = time.time()
    # print(f"create_new_commitments_time = {create_new_commitments_end_time - create_new_commitments_start_time}")
    return commitments_list
    
def create_new_node(node):
    # print("create_new_node_BEGIN")
    new_node = TreeNode(commitments=node.commitments,parent=node.parent)
    new_node.player = node.player
    new_node.sub_game_path = node.sub_game_path
    new_node.payoff = node.payoff
    return new_node


def get_commitments(commitments_data):
    commitments_init = []
    for commitment_data in commitments_data:
        commitments_init.append(Commitment(*commitment_data))
    return commitments_init


# 生成依赖图
def get_dependent_graph(commitments):
    dependent_graph = {}
    dependent_graph[0] = []
    for commitment in commitments:
        dependent_graph[int(commitment.commitment_id)] = []
    for commitment in commitments:
        if not commitment.Prerequisites:
            continue
        Prerequisit_list = list()
        or_list = commitment.Prerequisites.split(" or ")
        # print("or_list = ",or_list)
        # and_list 中存的是当前条件的 id:state  
        and_list = list()
        temp_dict = dict()
        for and_str in or_list:
            and_element_list = and_str.split(" and ")
            for and_element in and_element_list:
                and_list.append(and_element)
        
        for and_element in and_list:
            and_element = and_element.split(":")
            temp_dict[int(and_element[0])] = and_element[1]
            
        for key,value in temp_dict.items():
            dependent_graph[key].append((f"p.{key}.{value[0]}",int(commitment.commitment_id)))
                    
    for commitment in commitments:
        if not commitment.result_Prerequisites:
            continue
        Prerequisit_list = list()
        or_list = commitment.result_Prerequisites.split(" or ")
        # and_list 中存的是当前条件的 id:state  
        and_list = list()
        temp_dict = dict()
        for and_str in or_list:
            and_element_list = and_str.split(" and ")
            for and_element in and_element_list:
                and_list.append(and_element)
        
        for and_element in and_list:
            and_element = and_element.split(":")
            temp_dict[int(and_element[0])] = and_element[1]
            
        # 这里结果事件的依赖图追加到了前提条件的依赖图中，可能有问题！！！！
        for key,value in temp_dict.items():
            dependent_graph[key].append((f"p.{key}.{value[0]}",int(commitment.commitment_id)))
        
    return dependent_graph


# 拓扑排序，检查是否有环、时间冲突
def topological_sort(dependent_graph,commitments): 
    in_degree = {node: 0 for node in dependent_graph}
    # print("____topological_sort_____")
    for dependencies in dependent_graph.values():
        for dependency in dependencies:
            in_degree[dependency] += 1

    queue = deque([node for node in in_degree if in_degree[node] == 0])
    result = []

    while queue:
        current_node = queue.popleft()
        result.append(current_node)

        for neighbor in dependent_graph.get(current_node, []):
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)

    if len(result) == len(dependent_graph):
        return result
    else:
        # 存在环，图中有向图不是DAG
        raise ValueError("Graph contains a cycle")


# 根据依赖的状态改变当前节点的状态至可能的最终状态
# EXP要放在ACT->BAS之后，因为ACT->BAS是瞬间动作
def change_state(commitments):
    convert_to_bas = False
    act_index = list()
    dependent_index = -1
    for i in range(len(commitments)):
        if commitments[i].status in (CommitmentStatus.SAT,CommitmentStatus.EXP,CommitmentStatus.VIO):
            if commitments[i].status == CommitmentStatus.SAT:
                commitments[i].r = True
            else:
                commitments[i].r = False
                commitments[i].tc = False
            continue
        # 用dependent_graph确定孩子节点的状态
        flag = True
        if commitments[i].Prerequisites == None:
            continue
        for key,value in commitments[i].Prerequisites.items():
            dependent_state = None
            if value == 'sat':
                dependent_state = CommitmentStatus.SAT
            elif value == 'exp':
                dependent_state = CommitmentStatus.EXP
            elif value == 'vio':
                dependent_state = CommitmentStatus.VIO
            key = int(key) - 1
            flag = flag and commitments[key].status == dependent_state
        if flag:
            commitments[i].p = True
            commitments[i].status = CommitmentStatus.BAS
            convert_to_bas = True
            dependent_index = i
            # 返回就绪态的节点，需要生成分支
        elif not flag and commitments[i].status == CommitmentStatus.BAS:
            commitments[i].status = CommitmentStatus.VIO
            commitments[i].r = False
            commitments[i].tc = False
        elif not flag and commitments[i].status == CommitmentStatus.ACT:
            act_index.append(i)
            
    # 如果依赖的条款状态不是最终态，ACT不能转换为EXP，如果依赖的条款是最终态，但是不能让ACT转变为BAS，这时ACT->EXP 
    changed_to_EXP_index_set = set()
    for index in act_index:
        act_to_exp = True
        dependent_keys_set = set(commitments[index].Prerequisites.keys())
        # 当前承诺不依赖于上一个状态变迁的承诺，可以直接变到最终态
        if dependent_index + 1 not in dependent_keys_set:
            # print("dependent_index = ",dependent_index,"dependent_keys_set = ",dependent_keys_set)
            for require_index,pre_requisite in commitments[index].Prerequisites.items():
                require_index = require_index - 1
                act_to_exp = act_to_exp and commitments[require_index].status in (CommitmentStatus.SAT,CommitmentStatus.EXP,CommitmentStatus.VIO)
                # print("index = ",index,"require_index = ",require_index,"commitments[require_index].status = ",commitments[require_index].status)
            if act_to_exp:
                commitments[index].status = CommitmentStatus.EXP
                # 记录本轮状态变迁的承诺id
                changed_to_EXP_index_set.add(index+1)
            else:
                continue
    if convert_to_bas:
        for index in act_index:
            for require_index,pre_requisite in commitments[index].Prerequisites.items():
                if require_index in changed_to_EXP_index_set:
                    commitments[index].status = CommitmentStatus.ACT
    # 返回最终态的节点，不需要生成分支（需要给出收益）
    # # print(f"change state commitments = ",commitments)
    return commitments

# 判断动作是否一定执行
# 一定执行的动作为must(action)
# 一定执行返回true否则返回false
def must_be_implemented(input_str):
    pattern = r'must\((.*?)\)'
    match = re.search(pattern, input_str)
    return match is not None

# 传入一组承诺和当前需要判断状态变化承诺的依赖条件，返回当前承诺的依赖条件是否都被满足：
# True：全都满足，状态变成SAT
# False：没有满足，状态变成EXP/VIO
# None：有可被满足，当前承诺状态不变，直接pass
def get_state_change_flag(commitments,Prerequisites):
    # print()
    # print("____get_state_change_flag_START____")
    # print("Prerequisites = ",Prerequisites)
    if not Prerequisites:
        return True
    Prerequisites_list = list()
    or_list = Prerequisites.split(" or ")
    # print("or_list = ",or_list)
    # and_list 中存的是当前条件的 id:state
    and_list = list()
    final_flag = False
    not_final = False
    final_status_set = (CommitmentStatus.SAT,CommitmentStatus.EXP,CommitmentStatus.VIO)
    for and_str in or_list:
        temp_dict = dict()
        # print("and_str = ",and_str)
        and_element_list = and_str.split(" and ")
        # print("and_element_list = ",and_element_list)
        and_flag = True
        for and_element in and_element_list:
            and_element = and_element.split(":")
            temp_dict[int(and_element[0])] = and_element[1]
        # print("temp_dict = ",temp_dict)
        for key,value in temp_dict.items():
            if commitments[key-1].status not in final_status_set:
                not_final = True
                break
        for key,value in temp_dict.items():
            key = int(key)-1
            if commitments[key].status not in final_status_set or key < 0:
                continue
            if value == 'sat':
                and_flag = and_flag and commitments[key].status == CommitmentStatus.SAT
            elif value == 'exp':
                and_flag = and_flag and commitments[key].status == CommitmentStatus.EXP
            elif value == 'vio':
                and_flag = and_flag and commitments[key].status == CommitmentStatus.VIO
        # print("and_flag = ",and_flag,"not_final = ",not_final)
        if and_flag and not_final:
            return None
        if and_flag:
            return True
        final_flag = final_flag or and_flag
    # print("____get_state_change_flag_END____")
    # print()
    return final_flag


def time_can_be_changed(commitments,player,cur_time):
    final_status_set = (CommitmentStatus.SAT,CommitmentStatus.EXP,CommitmentStatus.VIO)
    index_commitment_time = list()
    for i in range(len(commitments)):
        if commitments[i].status in (CommitmentStatus.SAT,CommitmentStatus.EXP,CommitmentStatus.VIO):
            continue
        if commitments[i].status == CommitmentStatus.ACT:
            index_commitment_time.append((i,commitments[i],commitments[i].time))
        elif commitments[i].status == CommitmentStatus.BAS:
            index_commitment_time.append((i,commitments[i],commitments[i].time_vio))
    # 对所有未到最终态的承诺进行排序，按照时间从小到大
    index_commitments_time = sorted(index_commitment_time,key=lambda x:x[2])
    for index,commitment,time in index_commitment_time:
        # 时间在当前时间之前，而且没有到达最终态的承诺，不应该继续改变当前时间，返回False
        # 时间在当前时间之前，而且存在另一个玩家的承诺没有到达最终态，不应该保留当前节点，返回None
        if time < cur_time:
            if commitment.initiators[0] != player:
                return None
            return False
    # 剩余承诺的时间都在当前时间之后，返回True
    return True
    

# 输入一个节点，返回这个节点的最终状态
# 判断时间变化会不会引起非当前玩家的承诺过期，如果会，则返回None
# 遇到承诺的状态为BAS的就要返回，不能继续对队列中的其他承诺做处理，因为在这个节点需要生成分支
# 这个函数确定当前时间后就不会继续更新
def change_state(node,player_commitments_index_status_time,BAS_position,bas_effect):
    # print()
    global time_global
    # print("----change_state_start----")
    # print("player_commitments_index_status_time = ",player_commitments_index_status_time)
    commitments = node.commitments
    player = node.player
    final_status_queue = deque()
    final_status_set = (CommitmentStatus.SAT,CommitmentStatus.EXP,CommitmentStatus.VIO)
    # 如果有结果可以直接改变的承诺，优先改变这些承诺，再做后续判断
    # for i in range(len(commitments)):
    #     if commitments[i].result_Prerequisites == None and commitments[i].result == 'null':
    #         final_status_queue.append(i)
    init_start_time = time_global.time()
    if bas_effect:
        # 初始化当前时间、备份当前承诺、改变当前承诺的状态
        cur_time = player_commitments_index_status_time[BAS_position][2]
        # 由于当前承诺状态改变而影响的承诺加入队列
        for infected_commitment_pr_index in dependent_graph[player_commitments_index_status_time[BAS_position][0]+1]:
            final_status_queue.append(infected_commitment_pr_index[1] - 1)
    else:
        cur_time = player_commitments_index_status_time[0][2]
        if commitments[player_commitments_index_status_time[0][0]].status == CommitmentStatus.ACT:
            commitments[player_commitments_index_status_time[0][0]].status = CommitmentStatus.EXP
        elif commitments[player_commitments_index_status_time[0][0]].status == CommitmentStatus.BAS:
            commitments[player_commitments_index_status_time[0][0]].status = CommitmentStatus.VIO
        for infected_commitment_pr_index in dependent_graph[player_commitments_index_status_time[0][0]+1]:
            final_status_queue.append(infected_commitment_pr_index[1] - 1)
    init_end_time = time_global.time()
    # print(f"init_time = {init_end_time - init_start_time}")
    #     # print("bas_effect = False final_status_queue = ",final_status_queue,"dependent_graph[player_commitments_index_status_time[0][0]+1] = ",dependent_graph[player_commitments_index_status_time[0][0]+1])
    # # print("final_status_queue = ",final_status_queue)
    change_state_while_start_time = time_global.time()
    while final_status_queue:
        cur_C_index = final_status_queue.popleft()
        # # print("cur_C_index____ = ",cur_C_index,"before change state commitment.status = ",[e.status.value for e in commitments])
        # 队头节点已经到达最终态的不做处理
        if commitments[cur_C_index].status in final_status_set:
            continue
        elif commitments[cur_C_index].status == CommitmentStatus.ACT:
            # 如果前提条件是空，原地判断能否到达满足态
            if not commitments[cur_C_index].Prerequisites:
                commitments[cur_C_index].p = True
                commitments[cur_C_index].status = CommitmentStatus.BAS
                # time_change_flag = time_can_be_changed(commitments,player,commitments[cur_C_index].time_vio)
                # if time_change_flag == False:
                #     break
                # if time_change_flag == None:
                #     return None
                flag = get_state_change_flag(commitments,commitments[cur_C_index].result_Prerequisites)
                # flag == True 前提条件全部满足
                # flag == False 前提条件不被满足
                # flag == None 前提条件有可能被满足
                if flag == True and commitments[cur_C_index].result=='null':
                    commitments[cur_C_index].r = True
                    commitments[cur_C_index].status = CommitmentStatus.SAT
                    # cur_time = commitments[cur_C_index].time_vio
                    for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                        # # print("flag = true cur_C_index = ",cur_C_index,"dependent_graph[cur_C_index + 1] = ",dependent_graph[cur_C_index + 1])
                        final_status_queue.append(infected_commitment_pr_index[1] - 1)
                elif flag == False and commitments[cur_C_index].result=='null':
                    # 结果有一个不被满足，状态变成VIO，更新当前时间
                    # # print("flag = False and has_one_not_sat = True cur_C_index = ",cur_C_index,"dependent_graph[cur_C_index + 1] = ",dependent_graph[cur_C_index + 1])
                    # cur_time = commitments[cur_C_index].time_vio
                    commitments[cur_C_index].r = False
                    commitments[cur_C_index].status = CommitmentStatus.VIO
                    for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                        final_status_queue.append(infected_commitment_pr_index[1] - 1)
                elif flag == None:
                    pass
                continue
            
            flag = get_state_change_flag(commitments,commitments[cur_C_index].Prerequisites)
            # # print("____cur_Commitment_id____ = ",cur_C_index+1,"cur_commitments_status = ",[e.status.value for e in commitments],"flag = ",flag,"cur_time = ",cur_time)
            # 前提条件全部满足，变成就绪态
            if flag:
                commitments[cur_C_index].p = True
                commitments[cur_C_index].status = CommitmentStatus.BAS
                # time_change_flag = time_can_be_changed(commitments,player,commitments[cur_C_index].time_vio)
                # if time_change_flag == False:
                #     break
                # if time_change_flag == None:
                #     return None
                # if commitments[cur_C_index].result != 'null':
                #     continue
                # 判断能不能直接到达最终态，并考虑把受到影响的承诺加入队列
                if commitments[cur_C_index].result_Prerequisites == None and commitments[cur_C_index].result=='null':
                    commitments[cur_C_index].status = CommitmentStatus.SAT
                    # cur_time = commitments[cur_C_index].time_vio
                    for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                        final_status_queue.append(infected_commitment_pr_index[1] - 1)
                    continue
                # flag = get_state_change_flag(commitments,commitments[cur_C_index].result_Prerequisites)
                # if flag:
                #     commitments[cur_C_index].r = True
                #     commitments[cur_C_index].status = CommitmentStatus.SAT
                #     cur_time = commitments[cur_C_index].time_vio
                #     for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                #         # print("flag = true cur_C_index = ",cur_C_index,"dependent_graph[cur_C_index + 1] = ",dependent_graph[cur_C_index + 1])
                #         final_status_queue.append(infected_commitment_pr_index[1] - 1)
                # elif flag == False:
                #     # 结果有一个不被满足，状态变成VIO，更新当前时间
                #     # print("flag = False and has_one_not_sat = True cur_C_index = ",cur_C_index,"dependent_graph[cur_C_index + 1] = ",dependent_graph[cur_C_index + 1])
                #     cur_time = commitments[cur_C_index].time_vio
                #     commitments[cur_C_index].r = False
                #     commitments[cur_C_index].status = CommitmentStatus.VIO
                #     for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                #         final_status_queue.append(infected_commitment_pr_index[1] - 1)
                # elif flag == None:
                #     # 结果有真实事件/有一个依赖可能被满足，不做处理
                #     pass
            elif flag == False:
                # 前提条件有一个不满足，变成过期态，更新当前时间
                # time_change_flag = time_can_be_changed(commitments,player,commitments[cur_C_index].time)
                # if time_change_flag == False:
                #     break
                # if time_change_flag == None:
                #     return None
                # cur_time = commitments[cur_C_index].time
                # # print("____ACT_flag == False____ = ","____cur_Commitment_id____ = ",cur_C_index+1,"cur_commitments_status = ",[e.status.value for e in commitments],"flag = ",flag)
                commitments[cur_C_index].p = False
                commitments[cur_C_index].status = CommitmentStatus.EXP
                for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                    final_status_queue.append(infected_commitment_pr_index[1] - 1)
            elif flag == None:
                # 前提条件可能被满足，不做处理
                # # print("____ACT_flag == None____ = ","____cur_Commitment_id____ = ",cur_C_index+1,"cur_commitments_status = ",[e.status.value for e in commitments],"flag = ",flag)
                pass
            
        # 前提条件全部满足，变成SAT态
        # 结果事件中有真实动作的不能在这里改变，这个函数只判断前提条件是否被满足/可能被满足
        # 结果事件中有真实动作的会在get_child函数中生成 SAT和VIO节点
        elif commitments[cur_C_index].status == CommitmentStatus.BAS and commitments[cur_C_index].result == 'null':
            # time_change_flag = time_can_be_changed(commitments,player,commitments[cur_C_index].time_vio)
            # if time_change_flag == False:
            #     break
            # if time_change_flag == None:
            #     return None
            
            # # print("commitments.status = ",[e.status.value for e in commitments])
            # # print("commitments[cur_C_index].status == CommitmentStatus.BAS cur_C_index = ",cur_C_index,"commitments[cur_C_index].result = ",commitments[cur_C_index].result,"commitments[cur_C_index].result_Prerequisites = ",commitments[cur_C_index].result_Prerequisites)
            # flag = True
            # has_one_not_sat = False
            
            # 如果r中仅有承诺依赖时可以直接变成SAT，否则会分裂成两个节点，这里不能改变，要加一个条件：真实动作为空
            if commitments[cur_C_index].result_Prerequisites == None and commitments[cur_C_index].result == 'null':
                commitments[cur_C_index].status = CommitmentStatus.SAT
                commitments[cur_C_index].r = True
                # cur_time = commitments[cur_C_index].time_vio
                for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                    final_status_queue.append(infected_commitment_pr_index[1] - 1)
                continue
            
            # # print(f"cur_C_index = {cur_C_index} commitments[cur_C_index].result_Prerequisites = {commitments[cur_C_index].result_Prerequisites}")
            flag = get_state_change_flag(commitments,commitments[cur_C_index].result_Prerequisites)
            # # print("cur_C_index = ",cur_C_index,"flag = ",flag,"has_one_not_sat = ",has_one_not_sat)
            
            # 结果依赖全都被满足，状态变成SAT，更新当前时间
            if flag and commitments[cur_C_index].result=='null':
                commitments[cur_C_index].r = True
                commitments[cur_C_index].status = CommitmentStatus.SAT
                # cur_time = commitments[cur_C_index].time_vio
                for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                    # # print("flag = true cur_C_index = ",cur_C_index,"dependent_graph[cur_C_index + 1] = ",dependent_graph[cur_C_index + 1])
                    final_status_queue.append(infected_commitment_pr_index[1] - 1)
            elif flag == False and commitments[cur_C_index].result=='null':
                # 结果依赖有一个不被满足，状态变成VIO，更新当前时间
                # # print("flag = False and has_one_not_sat = True cur_C_index = ",cur_C_index,"dependent_graph[cur_C_index + 1] = ",dependent_graph[cur_C_index + 1])
                # cur_time = commitments[cur_C_index].time_vio
                commitments[cur_C_index].r = False
                commitments[cur_C_index].status = CommitmentStatus.VIO
                for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                    final_status_queue.append(infected_commitment_pr_index[1] - 1)
                # 结果有真实事件/有一个依赖可能被满足，不做处理
            elif flag == None:
                pass
                
        for i in range(len(commitments)):
            if commitments[i].status in final_status_set:
                continue
            if commitments[i].status == CommitmentStatus.ACT and commitments[i].time < cur_time:
                commitments[i].status = CommitmentStatus.EXP
                for infected_commitment_pr_index in dependent_graph[i+1]:
                    final_status_queue.append(infected_commitment_pr_index[1]-1)
            elif commitments[i].status == CommitmentStatus.BAS and commitments[i].time_vio < cur_time:
                commitments[i].status = CommitmentStatus.VIO
                for infected_commitment_pr_index in dependent_graph[i+1]:
                    final_status_queue.append(infected_commitment_pr_index[1]-1)
    change_state_while_end_time = time_global.time()
    # print(f"----change_state_while----time = {change_state_while_end_time - change_state_while_start_time}")
    other_code_start_time = time_global.time()
    # 受到影响的承诺才会改变状态，没有受到影响的承诺，如果前提条件被满足，状态也不会改变
    # 需要加一个判断逻辑：每当有一个承诺的状态改变，就要检查所有承诺的状态能否被影响
    other_code_for_start_time = time_global.time()
    for i in range(len(commitments)):
        if commitments[i].status in final_status_set:
            continue
        elif commitments[i].status == CommitmentStatus.ACT:
            if not commitments[i].Prerequisites:
                commitments[i].p = True
                commitments[i].status = CommitmentStatus.BAS
                continue
            get_state_change_flag_start_time = time_global.time()
            flag = get_state_change_flag(commitments,commitments[i].Prerequisites)
            get_state_change_flag_end_time = time_global.time()
            # print(f"----get_state_change_flag----time = {get_state_change_flag_end_time - get_state_change_flag_start_time}")
            # # print("commitment_id = ",(i+1),"flag = ",flag,"commitments[i].Prerequisites = ",commitments[i].Prerequisites)
            if flag == True:
                commitments[i].p = True
                commitments[i].status = CommitmentStatus.BAS
    other_code_for_end_time = time_global.time()
    # print(f"----other_code_for----time = {other_code_for_start_time - other_code_for_end_time}")
    new_node_start_time = time_global.time()
    new_node = TreeNode(commitments=create_new_commitments(commitments),parent=node.parent)
    new_node_end_time = time_global.time()
    # print(f"----new_node----time = {new_node_end_time - new_node_start_time}")
    new_node.player = player
    other_code_end_time = time_global.time()
    # print(f"----other_code----time = {other_code_end_time - other_code_start_time}")
    # # print("CHANGE_STATE_FUNCTION_INIT node commitments status = ",[e.status.value for e in node.commitments])
    # # print("CHANGE_STATE_FUNCTION_END node commitments = ",[e.status.value for e in new_node.commitments],"player = ",new_node.player)
    # print("----node_id = ----",node.ID)
    # print("----change_state_end----")
    # print()
    return new_node
    

# 返回当前节点玩家的孩子节点
# 当前节点只能有一个玩家做动作
# 只有结果事件中有真实动作的才会分裂成多个节点，否则直接改变至最终状态
# 对于时间相同的承诺，如果是同一个玩家做动作，可以一次性把当前玩家的动作完成，否则只能分时处理
def get_child(node):
    global time_global
    # print("____get_child_start___")
    init_start_time = time_global.time()
    # 初始化
    global dependent_graph
    player_child_node_list = list()
    player_commitments_index_status_time = list()
    player = node.player
    commitments = node.commitments
    BAS_position = 0
    bas_effect = False
    result_dependent_is_sat = False
    init_end_time = time_global.time()
    # print(f"----get_child----init time = {init_end_time - init_start_time}")
    # print()
    # # print(f"----get_child----start----commitments = {[e.status.value for e in node.commitments]},player = {node.player}")
    # 按时间排序生成当前玩家承诺的有序列表
    sort_start_time = time_global.time()
    for i in range(len(commitments)):
        if commitments[i].status in (CommitmentStatus.SAT,CommitmentStatus.EXP,CommitmentStatus.VIO):
            continue
        if commitments[i].initiators[0] == player and commitments[i].status == CommitmentStatus.ACT:
            player_commitments_index_status_time.append((i,commitments[i].status,commitments[i].time))
        elif commitments[i].initiators[0] == player and commitments[i].status == CommitmentStatus.BAS:
            player_commitments_index_status_time.append((i,commitments[i].status,commitments[i].time_vio))
    player_commitments_index_status_time = sorted(player_commitments_index_status_time,key=lambda x:x[2])
    sort_end_time = time_global.time()
    # print(f"sort_time ={sort_end_time-sort_start_time}")
    # 判断当前玩家是否存在就绪态承诺，如果存在，则生成两个节点：sat和vio，如果不存在，则生成一个节点exp
    has_bas_status = False
    for_index_status_start_time = time_global.time()
    for index,status,time in player_commitments_index_status_time:
        # # print(f"____index = {index},status = {status.value},time = {time},commitments[index].status = {commitments[index].status},commitments[index].result = {commitments[index].result}____")
        if commitments[index].status == CommitmentStatus.BAS:
            has_bas_status = True
            flag = True
            # 结果事件不为空时 表明有真实动作 此时bas_effect = True 否则直接原地修改状态
            if commitments[index].result != 'null':
                if commitments[index].result_Prerequisites == None:
                    bas_effect = True
                    break
                get_state_change_flag_start_time = time_global.time()
                flag = get_state_change_flag(commitments,commitments[index].result_Prerequisites)
                get_state_change_flag_end_time = time_global.time()
                # print(f"get_state_change_flag_end_time={get_state_change_flag_end_time-get_state_change_flag_start_time}")
                if flag:
                    bas_effect = True
                    break
        BAS_position += 1
    for_index_status_end_time = time_global.time()
    # print(f"for_index_status_end_time={for_index_status_end_time-for_index_status_start_time}")
    # # print("BAS_position = ",BAS_position,"bas_effect = ",bas_effect,"has_bas_status = ",has_bas_status)
    # 只要有BAS状态而且result中有真实动作，就要生成两个节点，这里少一个判断逻辑
    # change_state函数可能会返回none，代表当前节点没有孩子节点，因为它做动作会导致时间小于当前时间的另一个玩家的承诺过期
    # build_tree中，如果一个节点没有孩子节点而且没有到达最终态，则这个节点不应该存在
    create_and_change_state_start_time = time_global.time()
    if bas_effect:
        # print("____bas_effect = True____")
        sat_child_node_start_time = time_global.time()
        sat_child_node = TreeNode(commitments=create_new_commitments(commitments))
        sat_child_node_end_time = time_global.time()
        # print(f"sat_child_node_time={sat_child_node_end_time-sat_child_node_start_time}")
        sat_child_node.commitments[player_commitments_index_status_time[BAS_position][0]].status = CommitmentStatus.SAT
        change_state_start_time = time_global.time()
        sat_child_node = change_state(node=sat_child_node,player_commitments_index_status_time=player_commitments_index_status_time,BAS_position=BAS_position,bas_effect=bas_effect)
        change_state_end_time = time_global.time()
        # print(f"change_state_end_time={change_state_end_time-change_state_start_time}")
        player_child_node_list.append(sat_child_node)
        # 这里的commitment加一个tag，如果tag成立就跳过生成vio节点，result_Prerequisites[key]==0时代表一定执行成功
        must_executed_start_time = time_global.time()
        must_executed = must_be_implemented(commitments[player_commitments_index_status_time[BAS_position][0]].result)
        must_executed_end_time = time_global.time()
        # print(f"must_executed_time={must_executed_end_time-must_executed_start_time}")
        if not must_executed:
            # # print("must_executed = ",must_executed)
            vio_child_node_start_time = time_global.time()
            vio_child_node = TreeNode(commitments=create_new_commitments(commitments))
            vio_child_node.commitments[player_commitments_index_status_time[BAS_position][0]].status = CommitmentStatus.VIO
            vio_child_node_end_time = time_global.time()
            # print(f"vio_child_node_time={vio_child_node_end_time-vio_child_node_start_time}")
            # print("vio_child_node before change state = ",[e.status.value for e in vio_child_node.commitments])
            vio_change_state_start_time = time_global.time()
            vio_child_node = change_state(node=vio_child_node,player_commitments_index_status_time=player_commitments_index_status_time,BAS_position=BAS_position,bas_effect=bas_effect)
            vio_change_state_end_time = time_global.time()
            # print(f"vio_change_state_time={vio_change_state_end_time-vio_change_state_start_time}")
            # # print("vio_child_node after change state = ",[e.status.value for e in vio_child_node.commitments])
            player_child_node_list.append(vio_child_node)
    else:
        # 当前玩家没有bas状态的承诺，只能使某个承诺过期
        if not has_bas_status:
            exp_child_node = change_state(node=node,player_commitments_index_status_time=player_commitments_index_status_time,BAS_position=BAS_position,bas_effect=bas_effect)
            player_child_node_list.append(exp_child_node)
        # 当前玩家有bas状态的承诺，但是没有真实事件，不应该分裂成两个节点，直接原地修改状态
        # 原地修改后的节点承诺中如果还有玩家可以做动作，则变更节点的玩家归属，并判断是否分裂
        else:
            # # print("----get_child_end return False---- node_commitments_status = ",[e.status.value for e in node.commitments])
            return False
    create_and_change_state_end_time = time_global.time()
    # # print(f"create_and_change_state_time={create_and_change_state_end_time-create_and_change_state_start_time}")
    # # # print("____get_child_dur_node_commitments_status____ = ",[e.status.value for e in node.commitments])
    # for node in player_child_node_list:
    #     # # print("get child return player_child_node = ",[e.status.value for e in node.commitments])
    # # print("----get_child_end----")
    # # print()
    return player_child_node_list


# 一个承诺的所有依赖都没有到达最终态时，它的状态保持原样
# 一个承诺的依赖中有一个到达最终态，但不是依赖的状态，这个承诺的状态直接变成4
# 用因果图来确定承诺的最终状态
def inspect_final_state(commitments):
    global dependent_graph
    # print("dependent_graph = ",dependent_graph)
    # print("----- inspect_final_state 传入 commitments status = -----",[e.status.value for e in commitments])
    final_status_index = set()
    act_index_time_index = list()
    for i in range(len(commitments)):
        if commitments[i].status in (CommitmentStatus.SAT,CommitmentStatus.EXP,CommitmentStatus.VIO):
            final_status_index.add(i+1)
        elif commitments[i].status == CommitmentStatus.ACT:
            act_index_time_index.append((i,commitments[i].time))
    sorted(act_index_time_index,key = lambda x:x[1])
    for index,time in act_index_time_index:
        all_dependent_satisfied = True
        has_final_dependent = True
        one_dependent_not_sat = False
        for key,value in commitments[index].Prerequisites.items():
            dependent_state = None
            if value[0] == 'sat':
                dependent_state = CommitmentStatus.SAT
            elif value[0] == 'exp':
                dependent_state = CommitmentStatus.EXP
            elif value[0] == 'vio':
                dependent_state = CommitmentStatus.VIO
            key = int(key) - 1
            has_final_dependent = has_final_dependent and (key+1) in final_status_index
            if key+1 in final_status_index:
                all_dependent_satisfied = all_dependent_satisfied and commitments[key].status == dependent_state
                if commitments[key].status != dependent_state:
                    one_dependent_not_sat = True
                
        if has_final_dependent:
            if all_dependent_satisfied:
                # print("all_dependent_satisfied,commitments status before bas = ",[e.status.value for e in commitments])
                commitments[index].status = CommitmentStatus.BAS
                # print("all_dependent_satisfied,commitments status after bas = ",[e.status.value for e in commitments])
            else:
                commitments[index].status = CommitmentStatus.EXP
                final_status_index.add(index+1)
        else:
            if one_dependent_not_sat:
                if commitments[index].status == CommitmentStatus.ACT:
                    commitments[index].status = CommitmentStatus.EXP

            
    # print("----- inspect_final_state 传出 commitments status = -----",[e.status.value for e in commitments])
    return commitments
    

# 第二版状态函数
# 传入一个承诺合集，根据依赖关系确定当前的可能状态，固定某个player
# 如果某个承诺的前提条件都不可能被满足：依赖承诺的状态是最终态，但和前提中的状态不一致，则直接变成最终态
# 如果某个承诺的前提条件有可能被满足：依赖承诺的状态是ACT或者BAS
def get_final_state(node,cur_time):
    global dependent_graph
    # print()
    commitments = node.commitments
    # print("__get_final_state__start__",f"commitments_status = {[e.status.value for e in commitments]}")
    player = node.player
    player_index_status_time = list()
    index_status_time = list()
    # 重建player的承诺信息
    for i in range(len(commitments)):
        if commitments[i].initiators[0] == player:
            player_index_status_time.append((i,commitments[i].status,commitments[i].time))
    player_index_status_time = sorted(player_index_status_time,key = lambda x:x[2])
    
    for i in range(len(commitments)):
        if commitments[i].status == CommitmentStatus.ACT or commitments[i].status == CommitmentStatus.EXP:
            index_status_time.append((i,commitments[i].status,commitments[i].time))
        else:
            index_status_time.append((i,commitments[i].status,commitments[i].time_vio))
    index_status_time = sorted(index_status_time,key = lambda x:x[2])
    # print(f"___before_time_out_____cur_time = {cur_time},commitments_status = {[e.status.value for e in commitments]}")
    
    for i in range(len(commitments)):
        if commitments[i].status == CommitmentStatus.ACT and commitments[i].time <= cur_time:
            flag = True
            and_opration = False
            or_flag = False
            for key,value in commitments[i].Prerequisites.items():
                dependent_state = None
                if value[0] == 'sat':
                    dependent_state = CommitmentStatus.SAT
                elif value[0] == 'exp':
                    dependent_state = CommitmentStatus.EXP
                elif value[0] == 'vio':
                    dependent_state = CommitmentStatus.VIO
                key = int(key) - 1
                if value[1] == '&':
                    flag = flag and commitments[key].status == dependent_state
                    and_opration = True
                elif value[1] == '|':
                    or_flag = or_flag or commitments[key].status == dependent_state
            if and_opration:
                flag = flag or or_flag
            else:
                flag = or_flag
            if flag:
                commitments[i].status = CommitmentStatus.BAS
            else:
                commitments[i].status = CommitmentStatus.EXP
        elif commitments[i].status == CommitmentStatus.BAS and commitments[i].time_vio < cur_time:
            # print(f"___commitments[i]_is_bas_____cur_time = {cur_time},commitments_status = {[e.status.value for e in commitments]}")
            commitments[i].status = CommitmentStatus.VIO
    # print(f"___after_time_out_____cur_time = {cur_time},commitments_status = {[e.status.value for e in commitments]}")
                    
    # 存当前玩家到达最终态的承诺id和承诺状态
    final_status_id_set = set()
    for index,status,time in index_status_time:
        if commitments[index].status in (CommitmentStatus.SAT,CommitmentStatus.EXP,CommitmentStatus.VIO):
            final_status_id_set.add(index+1)
            
    for i in range(len(commitments)):
        flag = True
        can_be_infected = True
        if commitments[i].status in (CommitmentStatus.SAT,CommitmentStatus.EXP,CommitmentStatus.VIO):
            continue
        
        if commitments[i].Prerequisites == None:
            commitments[i].status = CommitmentStatus.BAS
            continue
        
        for key,value in commitments[i].Prerequisites.items():
            dependent_state = None
            if value[0] == 'sat':
                dependent_state = CommitmentStatus.SAT
            elif value[0] == 'exp':
                dependent_state = CommitmentStatus.EXP
            elif value[0] == 'vio':
                dependent_state = CommitmentStatus.VIO
            key = int(key) - 1
            if key+1 in final_status_id_set:
                flag = flag and commitments[key].status == dependent_state
            else:
                can_be_infected = False
                break
            # if commitments[key].status in (CommitmentStatus.SAT,CommitmentStatus.EXP,CommitmentStatus.VIO):
            #     flag = flag and commitments[key].status == dependent_state
        if can_be_infected:
            final_status_id_set.add(i+1)
            if not flag:
                if commitments[i].status == CommitmentStatus.ACT:
                    commitments[i].status = CommitmentStatus.EXP
                elif commitments[i].status == CommitmentStatus.BAS:
                    commitments[i].status = CommitmentStatus.VIO
            else:
                if commitments[i].status == CommitmentStatus.ACT:
                    commitments[i].status = CommitmentStatus.BAS
                    final_status_id_set.remove(i+1)
    # print("__get_final_state__end__",f"commitments_status = {[e.status.value for e in commitments]}")
    return inspect_final_state(commitments)



# 传入某个player的commitments_index，返回这个player的所有孩子节点
# 现在返回的孩子节点中不是只有一个玩家可以做动作，需要用player标识当前传入的节点
# 判断输入节点能不能继续做动作，如果不能就删除这个节点，
def get_player_child_list(node,player_commitments_index):
    # print()
    # print("-----get_player_child_list-----start-----")
    # print("----- 传入 commitments status = -----",[e.status.value for e in node.commitments],"player = ",node.player)
    child_node_list = list()
    BAS_position = 0
    index_status_time = list()
    player_status = set()
    commitments = node.commitments
    all_index_status_time = list()
    for index in player_commitments_index:
        if commitments[index].status == CommitmentStatus.ACT:
            index_status_time.append((index,commitments[index].status,commitments[index].time))
        elif commitments[index].status == CommitmentStatus.BAS:
            index_status_time.append((index,commitments[index].status,commitments[index].time_vio))
        player_status.add(commitments[index].status)
    for i in range(len(commitments)):
        if commitments[i].status == CommitmentStatus.ACT or commitments[i].status == CommitmentStatus.EXP:
            all_index_status_time.append((i,commitments[i].status,commitments[i].time))
        else:
            all_index_status_time.append((i,commitments[i].status,commitments[i].time_vio))
    index_status_time = sorted(index_status_time,key = lambda x:x[2])
    all_index_status_time = sorted(all_index_status_time,key = lambda x:x[2])
    # 判断当前玩家有没有可以做动作的bas承诺
    # 找到BAS的位置，BAS_position用来记录BAS完成之前有几个承诺可能超时
    bas_effect = False
    for index,status,time in index_status_time:
        if commitments[index].status == CommitmentStatus.BAS and not commitments[index].result_Prerequisites:
            bas_effect = True
            break
        BAS_position += 1
        
    # 找到BAS在index_status_time中的位置，模拟在不同时间点转换为SAT
    # 如果某一个player的承诺没有BAS状态，直接用EXP的时间和承诺依赖关系判断
    if bas_effect:
        # print("-----BAS_IN_PLAYER_STATUS-----")
        # 记录含有BAS承诺集合的初始状态，BAS->VIO时用
        init_BAS_commitments = commitments
        # print("所有承诺的状态按照时间排序 all_index_status_time = ",[(e,f.value,g) for e,f,g in all_index_status_time])
        # print(f"当前玩家 player = {node.player} player status index =",[(e[0],e[1].value,e[2]) for e in index_status_time],"-----bas position---- = ",BAS_position)
        # BAS在第一个位置，没有承诺会因为BAS的时间超时，BAS->SAT
        if BAS_position == 0:
            cur_time = commitments[index_status_time[BAS_position][0]].time_vio
            commitments[index_status_time[BAS_position][0]].status = CommitmentStatus.SAT
            for i in range(len(commitments)):
                if commitments[i].status == CommitmentStatus.ACT and commitments[i].time <= cur_time:
                    commitments[i].status = CommitmentStatus.EXP
                elif commitments[i].status == CommitmentStatus.BAS and commitments[i].time_vio < cur_time:
                    commitments[i].status = CommitmentStatus.VIO
            # print(f"BAS_POSITION = 0 cur_time = {cur_time} time out iter after status =",[e.status.value for e in commitments])
            node.commitments = commitments
            bas_0_commitments_final_state = get_final_state(node=copy.deepcopy(node),cur_time=cur_time)
            child_node_list.append(TreeNode(commitments=get_final_state(copy.deepcopy(node),cur_time=cur_time)))
            # print("BAS_POSITION = 0 final state = ",[e.status.value for e in bas_0_commitments_final_state])
        else:
            # 先假设只有一个BAS状态，获取BAS的位置，模拟在不同时间变成SAT
            # 由于BAS一定会转变为SAT，先把最早变成SAT的节点直接加入到child_node_list中
            node.commitments[index_status_time[BAS_position][0]].status = CommitmentStatus.SAT
            # child_node_list.append(TreeNode(commitments=get_final_state(copy.deepcopy(commitments),index_status_time=index_status_time)))
            # BAS_index = index_status_time[BAS_position][0]
            # for i in range(BAS_position):
            #     if commitments[i].status == CommitmentStatus.ACT:
            #         commitments[i].status = CommitmentStatus.EXP
            cur_time = commitments[BAS_position].time_vio
            for i in range(len(commitments)):
                if commitments[i].status == CommitmentStatus.ACT and commitments[i].time <= cur_time:
                    commitments[i].status = CommitmentStatus.EXP
                elif commitments[i].status == CommitmentStatus.BAS and commitments[i].time_vio < cur_time:
                    commitments[i].status = CommitmentStatus.VIO
            node.commitments = commitments
            commitments_cp = get_final_state(copy.deepcopy(node),cur_time=cur_time)
            # print("BAS != 0, get final state commitments_cp.status = ",[e.status.value for e in commitments_cp])
            # player还没有确定，暂定是父节点的player，build_tree时看一下有哪个玩家的承诺还没有到达最终态，分裂成若干节点
            newNode = TreeNode(commitments=commitments_cp)
            newNode.player = node.player
            child_node_list.append(newNode)
            if has_duplicate_nodes(child_node_list):
                child_node_list.pop()
            # for i in range(BAS_position):
            #     if index_status_time[i][1] == CommitmentStatus.ACT:
            #         commitments[index_status_time[i][0]].status = CommitmentStatus.EXP
            #         commitments_cp = get_final_state(copy.deepcopy(commitments),index_status_time=index_status_time)
            #         child_node_list.append(TreeNode(commitments=commitments_cp))
            #         flag = has_duplicate_objects(child_node_list)
            #         if flag:
            #             child_node_list.pop()
            #             continue
            # # print("BAS_position = ",BAS_position,"index_status_time = ",index_status_time)
        # 有BAS就会有VIO，最后加上这个状态
        init_BAS_commitments[index_status_time[BAS_position][0]].status = CommitmentStatus.VIO
        cur_time = init_BAS_commitments[index_status_time[BAS_position][0]].time_vio
        for i in range(len(init_BAS_commitments)):
            if init_BAS_commitments[i].status == CommitmentStatus.ACT and init_BAS_commitments[i].time <= cur_time:
                init_BAS_commitments[i].status = CommitmentStatus.EXP
            elif init_BAS_commitments[i].status == CommitmentStatus.BAS and init_BAS_commitments[i].time_vio < cur_time:
                init_BAS_commitments[i].status = CommitmentStatus.VIO
        node.commitments = init_BAS_commitments
        init_BAS_commitments_final_state = get_final_state(node=copy.deepcopy(node),cur_time=cur_time)
        # print("init_BAS_commitments_final_state = ",[e.status.value for e in init_BAS_commitments_final_state])
        # get_final_state只能由当前玩家的状态改变，影响到其他玩家的状态，不能把整个节点的状态全都扫一遍，需要修改
        child_node_list.append(TreeNode(commitments=get_final_state(copy.deepcopy(TreeNode(commitments=init_BAS_commitments)),cur_time=cur_time)))
        if has_duplicate_nodes(child_node_list):
            child_node_list.pop()
    else:
        for index,status,time in index_status_time:
            # print("__BAS_NOT_IN_PLAYER_STATUS__","commitments_status = ",[e.status.value for e in commitments],"index_status_time = ",[(e,f.value,g) for e,f,g in index_status_time])
            cur_time = commitments[index].time
            for i in range(len(commitments)):
                if commitments[i].status == CommitmentStatus.ACT and commitments[i].time <= cur_time:
                    commitments[i].status = CommitmentStatus.EXP
                elif commitments[i].status == CommitmentStatus.BAS and commitments[i].time_vio < cur_time:
                    commitments[i].status = CommitmentStatus.VIO
            commitments_cp = get_final_state(copy.deepcopy(TreeNode(commitments=commitments)),cur_time=cur_time)
            # print("BAS NOT IN PLAYER STATUS, get final state commitments_cp.status = ",[e.status.value for e in commitments_cp])
            child_node_list.append(TreeNode(commitments = commitments_cp))
            if has_duplicate_nodes(child_node_list):
                # print("pop has duplicated object")
                child_node_list.pop()
    # print("-----get_player_child_list-----end-----")
    return child_node_list


# 判断是否为最终状态，如果是则返回收益payoff
def is_final(commitments):
    flag = True
    position = -1
    first_for_start_time = time_global.time()
    for i in range(len(commitments)):
        single_for_start_time = time_global.time()
        flag_and_start_time = time_global.time()
        flag = flag and commitments[i].status in (CommitmentStatus.EXP,CommitmentStatus.VIO,CommitmentStatus.SAT)
        flag_and_end_time = time_global.time()
        # print(f"flag_and_start_time = {flag_and_end_time-flag_and_start_time}")
        is_final_SAT_start_time = time_global.time()
        if commitments[i].status == CommitmentStatus.SAT:
            if commitments[i].initiators[0] == "player1":
                commitments[i].finalpayoff = [-1*int(commitments[i].Allpayoff[0]),1*int(commitments[i].Allpayoff[1])]
            else:
                commitments[i].finalpayoff = [1*int(commitments[i].Allpayoff[0]),-1*int(commitments[i].Allpayoff[1])]
            # # print("i = ",i,"commitments[i].finalpayoff = ",commitments[i].finalpayoff)
            is_final_SAT_end_time = time_global.time()
            # print(f"is_final_SAT_time = {is_final_SAT_end_time-is_final_SAT_start_time}")
        elif commitments[i].status == CommitmentStatus.EXP:
            exp_start_time = time_global.time()
            commitments[i].finalpayoff = [0,0]
            exp_end_time = time_global.time()
            # print(f"exp_time = {exp_end_time-exp_start_time}")
        elif commitments[i].status == CommitmentStatus.VIO:
            vio_start_time = time_global.time()
            commitments[i].finalpayoff = [0,0]
            vio_end_time = time_global.time()
            # print(f"vio_time = {vio_end_time-vio_start_time}")
        single_for_end_time = time_global.time()
        # print(f"single_for_time = {single_for_end_time-single_for_start_time}")
    first_for_end_time = time_global.time()
    # print(f"first_for_time = {first_for_end_time-first_for_start_time}")
    for i in range(len(commitments)):
        if commitments[i].status not in (CommitmentStatus.EXP,CommitmentStatus.VIO,CommitmentStatus.SAT):
            position = i -1
            break
    if flag:
        return True,commitments,position
    else:
        return False,commitments,position



def player_has_actions(commitments,player):
    # # print("____player_has_actions____START")
    # # print("player_has_actions commitments[i].status = ",[e.status.value for e in commitments],"player = ",player)
    for i in range(len(commitments)):
        if commitments[i].status in (CommitmentStatus.EXP,CommitmentStatus.VIO,CommitmentStatus.SAT):
            # # print("Continue: commitment_id = ",i+1,"commitments[i].status = ",commitments[i].status.value)
            continue
        if commitments[i].initiators[0] == player and commitments[i].status == CommitmentStatus.BAS:
            # # print("player has bas status commitments[i].status = ",[e.status.value for e in commitments],"player = ",player)
            return True
    # # print("player doesn't has bas status commitments[i].status = ",[e.status.value for e in commitments],"player = ",player)
    # # print("____player_has_actions____END")
    return False
    
def print_path_to_root(node):
    if node is None:
        return
    # print("path_to_root = ",[e.status.value for e in node.commitments],"node.player = ",node.player,"node.id = ",node.ID)
    print_path_to_root(node.parent)


node_num = 0
time_global = time
start_time = time_global.time()
# print("start_time = ",start_time)
# 构建博弈树
# 初始化一个全是ACT状态的根节点，然后分裂成各玩家的状态节点
# 如果有一个节点存在k个玩家的动作，这个节点复制k份，全都作为父节点的孩子
def build_tree(commitments):
    global time_global
    global node_num
    max_time = 0
    start_time = time_global.time()
    # print("____build_tree____START")
    root = TreeNode(commitments=commitments,parent=None)
    # print("root.id = ",root.ID)
    root.init()
    queue = deque()
    # 如果root的孩子节点中只有一个玩家可以做动作，则直接把这个孩子作为root入队
    # 否则保留root，把root的孩子节点入队
    if len(root.children) == 1:
        root = root.children[0]
        queue.append(root)
    else:
        for child in root.children:
            # # print("root.children.commitments.status = ",[e.status.value for e in child.commitments],"child.player = ",child.player)
            queue.append(child)
    pop = 0
    time_thousand = 0
    node_number = 0
    while queue:
        # node_num += 1
        iteration_start_time = time_global.time()
        # print("____queue____info____")
        # # print("queue_size = ",len(queue))
        # for queue_node in queue:
        #     # print()
        #     # print("node.commitments = ",[e.status.value for e in queue_node.commitments],"node.player = ",queue_node.player, "node.id = ",queue_node.ID)
        #     # print("________path_to_root________")
        #     print_path_to_root(queue_node)
        #     # print()
        pop += 1
        other_players = set()
        left_players = set()
        cur_node = queue.popleft()
        if cur_node.ID % 1000==0:
            print("cur_node.id = ",cur_node.ID)
        # print("cur_node.ID = ",cur_node.ID,"cur_node.commitments = ",[e.status.value for e in cur_node.commitments],"cur_node.player = ",cur_node.player)
        # # print("Build_tree____queue  cur node = ",[f.status.value for f in cur_node.commitments],"cur_node.player = ",cur_node.player)
        # 遍历未到达最终态的承诺的玩家
        for commitment in cur_node.commitments:
            if commitment.status in (CommitmentStatus.EXP,CommitmentStatus.VIO,CommitmentStatus.SAT):
                continue
            if commitment.initiators[0] not in left_players:
                left_players.add(commitment.initiators[0])
        # 输入当前节点，返回它的所有孩子节点
        get_child_start_time = time_global.time()
        cur_node_children = get_child(create_new_node(cur_node))
        # for child in cur_node_children:
            # print("cur_node_children.ID = ",child.ID,"cur_node_children.commitments = ",[e.status.value for e in child.commitments],"cur_node_children.player = ",child.player)
        get_child_end_time = time_global.time()
        # print(f"get_child_time = {get_child_end_time-get_child_start_time}")
        # # print("Build_tree____cur_node_status = ",[e.status.value for e in cur_node.commitments])
        # for cur_node_child in cur_node_children:
        #     # print("Build_tree____cur_node_child_commitments status = ",[e.status.value for e in cur_node_child.commitments])
        # 如果当前节点没有孩子节点，而且当前节点也没有到达最终态，则它不应该存在
        if not cur_node_children:
            is_final_start_time = time_global.time()
            isfinal,payoff_commitments,position = is_final(create_new_commitments(cur_node.commitments))
            is_final_end_time = time_global.time()
            # print(f"is_final_time = {is_final_end_time-is_final_start_time}")
            # 没有孩子节点但到达最终态，则设置当前节点的收益，这种情况不一定存在
            if isfinal:
                player1_payoff = 0
                player2_payoff = 0
                for commitment in payoff_commitments:
                    player1_payoff += commitment.finalpayoff[0]
                    player2_payoff += commitment.finalpayoff[1]
                cur_node.commitments = payoff_commitments
                cur_node.payoff = (player1_payoff,player2_payoff)
            # 没有孩子节点也没有到达最终态，则找到当前节点的父节点，把当前节点从父节点的孩子列表中删掉
            # 这里应该递归删除，只删当前节点删不干净__新增一个函数
            # else:
                # cur_node.parent.children.remove(cur_node)
            continue
        
        # 如果当前节点的玩家没有真实动作，则不应该分裂成两个节点，直接原地修改当前节点
        if cur_node_children == False:
            cur_node_children_false_start_time = time_global.time()
            player_commitments_index_status_time = list()
            BAS_position = 0
            bas_effect = False
            for i in range(len(commitments)):
                if commitments[i].status in (CommitmentStatus.SAT,CommitmentStatus.EXP,CommitmentStatus.VIO):
                    continue
                if commitments[i].initiators[0] == cur_node.player and commitments[i].status == CommitmentStatus.ACT:
                    player_commitments_index_status_time.append((i,commitments[i].status,commitments[i].time))
                elif commitments[i].initiators[0] == cur_node.player and commitments[i].status == CommitmentStatus.BAS:
                    player_commitments_index_status_time.append((i,commitments[i].status,commitments[i].time_vio))
            player_commitments_index_status_time = sorted(player_commitments_index_status_time,key=lambda x:x[2])
            
            for index,status,time in player_commitments_index_status_time:
                if commitments[index].status == CommitmentStatus.BAS:
                    bas_effect = True
                    break
                BAS_position += 1
            # # print("Build_tree_before cur_node_temp change_state: cur_node_temp.commitments = ",[e.status.value for e in cur_node.commitments])
            cur_node_temp = change_state(node=cur_node,player_commitments_index_status_time=player_commitments_index_status_time,BAS_position=BAS_position,bas_effect=bas_effect)
            # # print("Build_tree_after cur_node_temp change_state: cur_node_temp.commitments = ",[e.status.value for e in cur_node.commitments])
            isfinal,payoff_commitments,position = is_final(create_new_commitments(cur_node_temp.commitments))
            # 如果当前节点的所有承诺全都到达了最终态，计算收益
            if isfinal:
                player1_payoff = 0
                player2_payoff = 0
                for commitment in payoff_commitments:
                    player1_payoff += commitment.finalpayoff[0]
                    player2_payoff += commitment.finalpayoff[1]
                cur_node.commitments = payoff_commitments
                cur_node.payoff = (player1_payoff,player2_payoff)
            # 否则，判断当前节点的玩家归属，如果有多个玩家，就分裂成多个节点加入队列
            else:
                left_players = set()
                for i in range(len(cur_node.commitments)):
                    if cur_node.commitments[i].status in (CommitmentStatus.EXP,CommitmentStatus.VIO,CommitmentStatus.SAT):
                        continue
                    if cur_node.commitments[i].initiators[0] not in left_players:
                        left_players.add(cur_node.commitments[i].initiators[0])
                for player in left_players:
                    new_node = create_new_node(cur_node)
                    new_node.player = player
                    new_node.parent = cur_node.parent
                    queue.append(new_node)
            cur_node_children_false_end_time = time_global.time()
            # print(f"cur_node_children_false_time = {cur_node_children_false_end_time-cur_node_children}")
            continue
        append_on_tree_start_time = time_global.time()
        for cur_node_child in cur_node_children:
            cur_node_child.player = cur_node.player
            cur_node_child.parent = cur_node
            is_final_start_time = time_global.time()
            isfinal,payoff_commitments,position = is_final(create_new_commitments(cur_node_child.commitments))
            isfinal_end_time = time_global.time()
            # print(f"isfinal_time = {isfinal_end_time-is_final_start_time}")
            # # print("____for cur_node_child in cur_node_children commitments = ",[e.status.value for e in cur_node_child.commitments],"player = ",cur_node_child.player)
            
            if isfinal:
                if_start_time = time_global.time()
                player1_payoff = 0
                player2_payoff = 0
                for commitment in payoff_commitments:
                    player1_payoff += commitment.finalpayoff[0]
                    player2_payoff += commitment.finalpayoff[1]
                cur_node_child.commitments = payoff_commitments
                cur_node_child.payoff = (player1_payoff,player2_payoff)
                cur_node.add_child(cur_node_child)
                if_end_time = time_global.time()
                # print(f"if_time = {if_end_time-if_start_time}")
                # # print("----build_tree---- cur_node_child.payoff = ",cur_node_child.payoff,"cur_node_child.commitments = ",[e.status.value for e in cur_node_child.commitments],"player = ",cur_node_child.player)
            else:
                # # print("____is_final = False")
                else_start_time = time_global.time()
                only_one_player = True
                has_cur_node_player = False
                for commitment in cur_node_child.commitments:
                    if commitment.status in (CommitmentStatus.EXP,CommitmentStatus.VIO,CommitmentStatus.SAT):
                        continue
                    only_one_player = only_one_player and commitment.initiators[0] == cur_node_child.player
                    if commitment.initiators[0] != cur_node_child.player:
                        other_players.add(commitment.initiators[0])
                    else:
                        has_cur_node_player = True
                # # print("____has_cur_node_player = ",has_cur_node_player,"only_one_player = ",only_one_player)
                
                if has_cur_node_player and player_has_actions(cur_node_child.commitments,cur_node_child.player):
                    # # print("____has_cur_node_player and player_has_actions____")
                    cur_node_child_cp = create_new_node(cur_node_child)
                    cur_node.add_child(cur_node_child_cp)
                    queue.append(cur_node_child_cp)
                    # # print("queue.append commitment status = ",[e.status.value for e in cur_node_child_cp.commitments])
                if not only_one_player:
                    # # print("____if not only_one_player____")
                    for other_player in other_players:
                        if player_has_actions(cur_node_child.commitments,other_player):
                            cur_node_child.player = other_player
                            other_player_child = create_new_node(cur_node_child)                            
                            cur_node.add_child(other_player_child)       
                            queue.append(other_player_child)
                            # # print("queue.append commitment status = ",[e.status.value for e in other_player_child.commitments],"other_player = ",other_player)
                else_end_time = time_global.time()
                # print(f"else_time = {else_end_time-else_start_time}")
            append_on_tree_end_time = time_global.time()
            # print(f"append_on_tree_time = {append_on_tree_end_time-append_on_tree_start_time}")
        iteration_end_time = time_global.time()
        iteration_time = iteration_end_time - iteration_start_time
        time_thousand += iteration_time
        # 打印每一次循环的执行时间
        # print("单次循环生成节点的时间：", iteration_time, "秒")
        if iteration_time > max_time:
            max_time = iteration_time
        if cur_node.ID > node_num:
            node_num = cur_node.ID
        # if iteration_time > 0.1:
        #     with open("over_0.1.txt","w") as file:
        #         file.write("单次循环生成节点的时间："+str(iteration_time))
        #         file.write(f"get_child_time = {get_child_end_time-get_child_start_time}")
        # print("cur_node.ID = ",cur_node.ID,"cur_node.ID/1000 = ",cur_node.ID/1000,"cur_node.ID % 1000 =",cur_node.ID % 1000,"node_number = ",node_number)
        
        # if int(cur_node.ID % 1000) ==0:
        #     node_number += 1
        #     with open("per_thousand_nodes_time.txt","a") as tfile:
        #         tfile.write(f"生成第{(node_number-1) * 1000} - {node_number * 1000}个节点的时间："+str(time_thousand))
        #         tfile.write('\n')
            # time_thousand = 0
                
    # print("____max_time = ",max_time)
    # with open("max_time.txt", "a") as file:
    #     # 将变量的值写入文件
    #     file.write(str(max_time))
    
    end_time = time_global.time()
    print("____single_node_time____ = ",end_time-start_time)
    print("node_num = ",node_num)
                            
    # print("____build_tree____END")
    return root


def level_order_traversal(root):
    if not root:
        return

    result = []
    queue = deque([root])

    while queue:
        current_node = queue.popleft()
        result.append(current_node.commitments)

        for child in current_node.children:
            queue.append(child)

    return result  
  
def compute_equilibrium(root):
    if not root:
        return []

    result = []
    stack = []
    current = root
    last_visited = None

    while stack or current:
        if current:
            stack.append(current)
            current = current.children[0]
        else:
            peek_node = stack[-1]
            if peek_node.children and peek_node.children[0] != last_visited and peek_node.children[1] != last_visited:
                current = peek_node.children[1]
            else:
                result.append(peek_node)
                last_visited = stack.pop()

    return result

def find_sub_tree_max_payoff(node):
    # print("----find_sub_tree_max_payoff-START----")
    children = node.children
    # for child in children:
        # print("child_commitemnts = ",[e.status.value for e in child.commitments])
    player = node.player
    # print("player = ",player)
    max_index = 0
    sub_EQ = None
    if player == "player1":
        for i in range(len(children)):
            # print("____i = ",i,"children[i] = ",children[i],"children[i].payoff = ",children[i].payoff)
            # print("____Payoff == None and len(children) = ",len(children[i].children))
            if children[i].payoff[0] >= children[max_index].payoff[0]:
                max_index = i 
                sub_EQ = children[max_index].payoff
        # print("player1 sub_EQ = ",sub_EQ)
    elif player == "player2":
        for i in range(len(children)):
            # print("player2 child commitments = ",[e.status.value for e in children[i].commitments],"player = ",children[i].player,"payoff = ",children[i].payoff)
            # if children[i].children:
                # for child in children[i].children:
                    # print("child.payoff = ",child.payoff,"child.commitments = ",[e.status.value for e in child.commitments],"player = ",child.player)
            # print("____i = ",i,"children[i] = ",children[i],"children[i].payoff = ",children[i].payoff)
            if children[i].payoff[1] >= children[max_index].payoff[1]:
                max_index = i 
                sub_EQ = children[max_index].payoff
        # print("player2 sub_EQ = ",sub_EQ)
    # else:
        # print("player error!")
    node.children[max_index].payoff = sub_EQ
    # print("node.children[max_index].payoff = ",node.children[max_index].payoff)
    # print("----find_sub_tree_max_payoff-END----")
    return node.children[max_index]


# 非递归，双栈后序遍历博弈树，计算子subEQ，每一个节点都保存路径
def postorder_traversal(root):
    # print("----postorder_traversal----Start————————")
    if not root:
        return []

    Node_Stack = [root]  # 用于保存节点
    Result_Stack = []  # 用于保存遍历结果

    while Node_Stack:
        node = Node_Stack.pop()
        Result_Stack.append(node)

        for child in node.children:
            Node_Stack.append(child)

    while Result_Stack:
        if not Result_Stack[-1].children:
            Result_Stack.pop()
            continue

        cur_node = Result_Stack.pop()
        # if cur_node.children:
            # for child in cur_node.children:
                # print("post order traversal cur_node.child.commitments = ",[e.status.value for e in child.commitments],"pay off = ",child.payoff)
        # print("cur_node.ID = ",cur_node.ID,"cur_node.player = ",cur_node.player,"cur_node.payoff = ",cur_node.payoff,"len(cur_node.sub_game_path) = ",len(cur_node.sub_game_path))
        cur_node.sub_game_path = list()
        # 如果是根节点，没有player属性，无法判断孩子节点的max_payoff，所有孩子的path都append进根节点的path，然后返回
        if cur_node.player == "root":
            for child in cur_node.children:
                cur_node.sub_game_path.append(child.sub_game_path)
            return cur_node
        sub_EQ_node = find_sub_tree_max_payoff(cur_node)
        # print("sub_EQ_node = ",[e.status.value for e in sub_EQ_node.commitments],"sub_EQ_node.id = ",sub_EQ_node.ID)
        # print("cur_node_before_append_sub_game_path_length = ",len(cur_node.sub_game_path))
        # for sub_game_path_node in cur_node.sub_game_path:
            # print("before_append_cur_node_sub_game_path_node = ",[e.status.value for e in sub_game_path_node.commitments])
        cur_node.sub_game_path.append(cur_node)
        cur_node.payoff = sub_EQ_node.payoff
        if not sub_EQ_node.sub_game_path:
            cur_node.sub_game_path.append(sub_EQ_node)
        else:
            # print("length of sub_EQ_node.sub_game_path = ",len(sub_EQ_node.sub_game_path))
            for sub_game_path_node in sub_EQ_node.sub_game_path:
                # print("sub_game_path_node = ",[e.status.value for e in sub_game_path_node.commitments])
                cur_node.sub_game_path.append(sub_game_path_node)
        # print("sub_tree_root_node_id = ",cur_node.ID)
        # for child in cur_node.children:
            # print("cur_node_child_id = ",child.ID)
        # for path_node in cur_node.sub_game_path:
            # print("cur_node.sub_game_path_node = ",[e.status.value for e in path_node.commitments],"pay off = ",path_node.payoff,"node_id = ",path_node.ID)
    # print("----postorder_traversal----End")
    return root


# file_path = "real_contract.txt"
# commitments_data = parse_commitment_file(file_path)
# # print("commitment_data = ",commitments_data)
# commitments = get_commitments(commitments_data)


    
# dependent_graph = get_dependent_graph(commitments)
# # print(dependent_graph)
# try:
#     sorted_result = topological_sort(dependent_graph,commitments)
#     # print("Topological Sort Result:", sorted_result)
# except ValueError as e:
#     # print(f"Error: {e}")
# # print("dependent graph = ",dependent_graph)
# tree_root = build_tree(commitments=commitments)

    
# depth,width,total_node_num = tree_properties(tree_root)

# final_node = postorder_traversal(tree_root)
# # print("final node = ",final_node)
# for node in final_node.sub_game_path:
#     # print("final_node = ",[e.status.value for e in node.commitments])

# for node_list in final_node.sub_game_path:
#     for node in node_list:
#         # print("final_node = ",[e.status.value for e in node.commitments])


def serialize_enum(obj):
    if isinstance(obj, Enum):
        return obj.value
    raise TypeError(f"Object of type {type(obj)} is not JSON serializable")

@app.route('/')
def render_tree_page():
    return render_template('index.html')

@app.route('/get_tree_data', methods=['GET'])
def get_tree_data():
    tree_root = build_tree(commitments=commitments)
    tree_data = json.dumps({'tree_data': convert_tree_to_dict(tree_root)}, default=serialize_enum)
    # print("tree_data = ",tree_data)    
    return tree_data

def convert_tree_to_dict(node):
    node_data = {
        'name': f"{[e.status.value for e in node.commitments]}",  # Use a relevant attribute as the name
        'data': [vars(commitment) for commitment in node.commitments],
        'children': [convert_tree_to_dict(child) for child in node.children],
        'player' : f"{node.player}",
        'depth' : depth,
        'width' : width,
        'total_node_num' : total_node_num
    }
    return node_data

@app.route('/get_graph')
def get_graph():
    
    return render_template("graph.html")

@app.route('/get_graph_data')
def get_graph_data():
    graph_data = get_dependent_graph(commitments)
    # print("graph_data = ",graph_data)
    return {"g_data": json.dumps(graph_data)}


# tree_root = build_tree(commitments=commitments)
# tree_data = get_tree_data()

# with open('tree_data.json', 'w') as json_file:
#     json_file.write(tree_data)
    
# with open('tree_data.json', 'r') as json_file:
#     # 解析 JSON 数据
#     tree_data = json.load(json_file)


def parse_arguments():
    parser = argparse.ArgumentParser(description='Run the Flask app with optional file path argument.')
    parser.add_argument('-u', '--file_path', help='Path to the file to be processed.')

    return parser.parse_args()

if __name__ == '__main__':
    args = parse_arguments()
    # print("args = ",args.file_path)
    file_path = args.file_path
    commitments_data = parse_commitment_file(file_path)
    # print("commitment_data = ",commitments_data)
    commitments = get_commitments(commitments_data)
    copy_commitments = create_new_commitments(commitments)
    # for commitment in commitments:
    #     # print("commitment.id = ",commitment.commitment_id)
    #     # print("commitment.status = ",commitment.status)
    #     # print("commitment.payoff = ",commitment.Allpayoff)
    #     # print("commitment.initiators = ",commitment.initiators)
    #     # print("commitment.recevers = ",commitment.receivers)
    #     # print("commitment.Prerequisites = ",commitment.Prerequisites)
    #     # print("commitment.result = ",commitment.result)
    #     # print("commitment.result_dependent = ",commitment.result_Prerequisites)
    #     # print("commitment.time = ",commitment.time)
    #     # print("commitment.time_vio = ",commitment.time_vio)
        
    # for commitment in copy_commitments:
    #     # print("copy_commitments.id = ",commitment.commitment_id)
    #     # print("copy_commitments.status = ",commitment.status)
    #     # print("copy_commitments.payoff = ",commitment.Allpayoff)
    #     # print("copy_commitments.initiators = ",commitment.initiators)
    #     # print("copy_commitments.recevers = ",commitment.receivers)
    #     # print("copy_commitments.Prerequisites = ",commitment.Prerequisites)
    #     # print("copy_commitments.result = ",commitment.result)
    #     # print("copy_commitments.result_dependent = ",commitment.result_Prerequisites)
    #     # print("copy_commitments.time = ",commitment.time)
    #     # print("copy_commitments.time_vio = ",commitment.time_vio)
    dependent_graph = get_dependent_graph(commitments)
    # print("____tree_root_start___")
    tree_root = build_tree(commitments=commitments)
    # print("____tree_root_end___")
    depth,width,total_node_num = tree_properties(tree_root)
    print("total_node_num = ",total_node_num)
    final_node = postorder_traversal(tree_root)
    # print("____final_node_end____")
    # print("final node = ",final_node,"len = ",len(final_node.sub_game_path))
    if type(final_node.sub_game_path[0]) == list:
        # print("Final_list_length = ",len(final_node.sub_game_path))
        for nodes in final_node.sub_game_path:
            # print("nodes_length = ",len(nodes))
            # print("Final_list_length = ",len(final_node.sub_game_path))
            for node in nodes:
                print("node_id = ",node.ID,"final_node = ",[e.status.value for e in node.commitments],"payoff = ",node.payoff,"player = ",node.player)
                parent_node = node.parent
                for parent_node_child in parent_node.children:
                    if parent_node_child == node or not parent_node_child.sub_game_path:
                        continue
                    print("     brother_node_leaf_commitments = ",[e.status.value for e in parent_node_child.sub_game_path[-1].commitments],"payoff = ",parent_node_child.payoff)
    else:
        for node in final_node.sub_game_path:
            print("node_id = ",node.ID,"final_node = ",[e.status.value for e in node.commitments],"payoff = ",node.payoff,"player = ",node.player)
            parent_node = node.parent
            for parent_node_child in parent_node.children:
                if parent_node_child == node or not parent_node_child.sub_game_path:
                    continue
                print("     brother_node_leaf_commitments = ",[e.status.value for e in parent_node_child.sub_game_path[-1].commitments],"payoff = ",parent_node_child.payoff)
    app.run(host='127.0.0.1', port=5001,debug=False)