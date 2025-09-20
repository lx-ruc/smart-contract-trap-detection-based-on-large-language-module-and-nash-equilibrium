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
time_global = time
ten_thousand_start_time = time_global.time()

# 博弈树节点信息：承诺：commitment，孩子节点列表：children，父节点：parent
class TreeNode:
    global time_global
    _id_counter = 0  # Class-level variable to keep track of IDs
    def __init__(self, commitments, parent=None):
        tree_node_init_start_time = time_global.time()
        self.ID = TreeNode._id_counter  # Assign a unique ID to each node
        TreeNode._id_counter += 1  # Increment the ID counter
       
        if TreeNode._id_counter % 10000==0:
            ten_thousand_end_time = time_global.time()
            print("cur_node.id = ",TreeNode._id_counter,"time = ",ten_thousand_end_time - ten_thousand_start_time)
        self.commitments = commitments
        self.children = []
        self.parent = parent
        self.player = "root"
        self.payoff = None
        self.sub_game_path = []
        tree_node_init_end_time = time_global.time()


    def add_child(self, child):
        self.children.append(child)
    
    def reset_id_counter():
        TreeNode._id_counter = 0
    
    # 初始化一个全是ACT状态的根节点
    # 根节点的孩子节点是无条件承诺的n个节点，n=玩家个数
    # 且时间要相同
    def init(self,parent = None):
        players = set()
        prerequisits_is_none_index_time_list = list()
        for i in range(len(self.commitments)):
            if self.commitments[i].Prerequisites == None:
                prerequisits_is_none_index_time_list.append((i,self.commitments[i].time))
        prerequisits_is_none_index_time_list = sorted(prerequisits_is_none_index_time_list,key = lambda x:x[1])
        # 创建一个字典，用于存储相同第二个元素的元组列表
        time_dict = {}
        for index, time in prerequisits_is_none_index_time_list:
            if time not in time_dict:
                time_dict[time] = []
            time_dict[time].append((index, time))

        # 筛选出具有相同第二个元素的元组
        filtered_list = [time_list for time_list in time_dict.values() if len(time_list) > 1]

        # 如果没有具有相同第二个元素的元组，则保留第二个元素最小的元组
        if not filtered_list:
            min_time = min(prerequisits_is_none_index_time_list, key=lambda x: x[1])[1]
            filtered_list.append([(index, time) for index, time in prerequisits_is_none_index_time_list if time == min_time])
        filtered_list = filtered_list[0]
        for index_time in filtered_list:
            if commitments[index_time[0]].initiators[0] not in players:
                players.add(commitments[index_time[0]].initiators[0])
        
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
    global time_global
    create_new_commitments_start_time = time.time()
    commitments_list = list()
    for commitment in commitments:
        new_commitment_start_time = time.time()
        # id=13 耗时7s [3, 3, 3, 3, 4, 3, 5, 3, 3, 3, 3, 3, 3, 5, 5]
        new_commitment = Commitment(commitment_id=commitment.commitment_id,initiators=commitment.initiators,receivers=commitment.receivers,Prerequisites=commitment.Prerequisites,result=(commitment.result,commitment.result_Prerequisites),time=(commitment.time,commitment.time_vio),payoff=commitment.Allpayoff)
        new_commitment_end_time = time.time()
        new_commitment.status = commitment.status
        commitments_list.append(new_commitment)
    create_new_commitments_end_time = time.time()
    return commitments_list
    
def create_new_node(node):
    # print("create_new_node_BEGIN")
    new_node = TreeNode(commitments=node.commitments,parent=node.parent)
    new_node.player = node.player
    new_node.sub_game_path = node.sub_game_path
    new_node.payoff = node.payoff
    new_node.children = node.children
    new_node.sub_game_path = node.sub_game_path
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
# None：有可能被满足，当前承诺状态不变，直接pass
def get_state_change_flag(commitments,Prerequisites):
    if not Prerequisites:
        return True
    Prerequisites_list = list()
    or_list = Prerequisites.split(" or ")
    and_list = list()
    final_flag = False
    not_final = False
    final_status_set = (CommitmentStatus.SAT,CommitmentStatus.EXP,CommitmentStatus.VIO)
    for and_str in or_list:
        temp_dict = dict()
        and_element_list = and_str.split(" and ")
        and_flag = True
        for and_element in and_element_list:
            and_element = and_element.split(":")
            temp_dict[int(and_element[0])] = and_element[1]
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
        if and_flag and not_final:
            return None
        if and_flag:
            return True
        final_flag = final_flag or and_flag
    return final_flag


# 用来改变承诺的集合的状态
# 只有ACT->EXP/ACT->BAS
# 可以加上连续动作的逻辑
def change_commitments_status(commitments,index,player_index_list):
    global dependent_graph
    final_status_queue = deque()
    # 获取当前切片内该玩家能影响承诺的下标集合
    for index in player_index_list:
        for infected_commitment_pr_index in dependent_graph[index+1]:
            final_status_queue.append(infected_commitment_pr_index[1] - 1)
    
    # 影响到的承诺可能变成BAS/EXP
    while final_status_queue:
        cur_commitment_index = final_status_queue.popleft()
        
        flag = get_state_change_flag(commitments,commitments[cur_commitment_index].Prerequisites)
        
        if flag == True and commitments[cur_commitment_index].status == CommitmentStatus.ACT:
            commitments[cur_commitment_index].status = CommitmentStatus.BAS
        elif flag == False and commitments[cur_commitment_index].status == CommitmentStatus.ACT:
            commitments[cur_commitment_index].status = CommitmentStatus.EXP
            for infected_commitment_pr_index in dependent_graph[cur_commitment_index+1]:
                final_status_queue.append(infected_commitment_pr_index[1] - 1)     
    return commitments


# 输入承诺index的切片列表，返回无依赖关系和有依赖关系的index列表
# 无依赖关系：承诺在当前切片内入度和出度都为0
# 有依赖关系：承诺在当前切片内入度为0但出度不为0
# 有依赖关系的承诺会影响当前切片内的其他承诺，其他承诺会在算法中逐渐解耦，变成无依赖关系
def get_degree_info(node_list):
    global dependent_graph
    node_list_copy = [node+1 for node in node_list]
    # 存储入度和出度都为0的节点
    degree_zero = []
    # 存储入度为0但出度非0的节点
    in_degree_zero_out_non_zero = []
    # 统计入度和出度
    in_degree = {node: 0 for node in node_list_copy}
    out_degree = {node: 0 for node in node_list_copy}
    # 统计入度和出度
    for source, targets in dependent_graph.items():
        if source in node_list_copy:
            for _, target in targets:
                if target in node_list_copy:
                    in_degree[target] += 1
                    out_degree[source] += 1
    # 找出入度和出度都为0的节点
    degree_zero = [node-1 for node in node_list_copy if in_degree[node] == 0 and out_degree[node] == 0]
    # 找出入度为0但出度非0的节点
    in_degree_zero_out_non_zero = [node-1 for node in node_list_copy if in_degree[node] == 0 and out_degree[node] != 0]
    return degree_zero, in_degree_zero_out_non_zero


# 无依赖关系承诺的组合函数
# 传入一个承诺集合，把bas状态且无依赖关系的变成sat和vio
# 在change_commitments_status里加连续动作的逻辑
def change_non_infect(commitments_list,index,player_index_list):
    new_list = list()
    for commitments in commitments_list:
        flag = get_state_change_flag(commitments,commitments[index].Prerequisites)
        if flag == True:
            sat_commitments = create_new_commitments(commitments)
            sat_commitments[index].status = CommitmentStatus.SAT
            sat_commitments = change_commitments_status(sat_commitments,index,player_index_list)
            vio_commitments = create_new_commitments(commitments)
            vio_commitments[index].status = CommitmentStatus.VIO
            vio_commitments = change_commitments_status(vio_commitments,index,player_index_list)
            new_list.append(sat_commitments)
            new_list.append(vio_commitments)
        elif flag == False:
            exp_commitments = create_new_commitments(commitments)
            exp_commitments[index].status = CommitmentStatus.EXP
            new_list.append(exp_commitments)
    return new_list


def change_infect(commitments_list,index,player_index_list):
    new_list = list()
    for commitments in commitments_list:
        flag = get_state_change_flag(commitments,commitments[index].Prerequisites)
        if flag != True:
            continue
        sat_commitments = create_new_commitments(commitments)
        sat_commitments[index].status = CommitmentStatus.SAT
        sat_commitments = change_commitments_status(sat_commitments,index,player_index_list)
        vio_commitments = create_new_commitments(commitments)
        vio_commitments[index].status = CommitmentStatus.VIO
        vio_commitments = change_commitments_status(vio_commitments,index,player_index_list)
        new_list.append(sat_commitments)
        new_list.append(vio_commitments)
    return new_list

def this_slice_is_final(commitments,player_index_list):
    for index in player_index_list:
        if commitments[index].status not in (CommitmentStatus.EXP,CommitmentStatus.SAT,CommitmentStatus.VIO):
            return False
    return True


# 对当前玩家的承诺做切片，取出能连续做动作的承诺，组合成不同的状态返回一个child_node_list
# 同一玩家时间相同/不同时间的承诺，按照id逐个判断前提条件能否被完全满足
# 如果承诺的前提能被完全满足，即可变成BAS态，此时组合成2^n个状态，返回一个child_node_list
# 只看time_vio，不考虑time_act
def continuous_change(commitments,BAS_position,player_index_list):
    player = commitments[BAS_position].initiators[0]
    # 复制一份player_index_list，因为还有其他函数会把它作为入参
    player_index_list_copy = list(player_index_list)
    init_commitments = create_new_commitments(commitments)
    # 改变承诺的初始状态，因为传入之前在bas_position处状态为sat和vio，所以这里要先把可能影响到的承诺状态都改一遍
    commitments = change_commitments_status(init_commitments,BAS_position,player_index_list_copy)
    player_index_list_copy.remove(BAS_position)
    child_node_list = list()
    # 从队列中取出一个承诺，当前切片中无影响的承诺直接组合，有影响的承诺改变状态后入队
    # 切片内的承诺全都到达最终态，直接加入final_list，不再入队
    non_infect_final_list = list()
    non_infect_final_list.append(create_new_commitments(commitments))
    degree_zero, in_degree_zero_out_non_zero = get_degree_info(player_index_list_copy)
    while len(degree_zero) != 0 or len(in_degree_zero_out_non_zero) != 0:
        # 无依赖关系的承诺直接组合
        for non_infect_index in degree_zero:
            non_infect_final_list = change_non_infect(non_infect_final_list,non_infect_index,player_index_list_copy)
            # 当前下标的承诺已经到达最终态，从player_index_list中移除
            player_index_list_copy.remove(non_infect_index)
        # 有依赖关系的承诺改变状态
        for infect_index in in_degree_zero_out_non_zero:
            non_infect_final_list = change_infect(non_infect_final_list,infect_index,player_index_list_copy)
            # 当前下标的承诺已经到达最终态，从player_index_list中移除
            player_index_list_copy.remove(infect_index)
        # 判断切片内的承诺是否到达最终态
        # 到达最终态：生成一个孩子节点，从non_infect_final_list中删除这个最终态的承诺
        for commitments in non_infect_final_list:
            if this_slice_is_final(commitments,player_index_list):
                child_node_list.append(TreeNode(commitments))
        degree_zero, in_degree_zero_out_non_zero = get_degree_info(player_index_list_copy)
    return child_node_list


# 输入一个节点，返回这个节点的最终状态
# 判断时间变化会不会引起非当前玩家的承诺过期，如果会，则返回None
# 遇到承诺的状态为BAS的就要返回，不能继续对队列中的其他承诺做处理，因为在这个节点需要生成分支
# 这个函数确定当前时间后就不会继续更新
def change_state(commitments,player,parent,player_commitments_index_status_time,BAS_position,bas_effect):
    global time_global
    final_status_queue = deque()
    final_status_set = (CommitmentStatus.SAT,CommitmentStatus.EXP,CommitmentStatus.VIO)
    # 如果有结果可以直接改变的承诺，优先改变这些承诺，再做后续判断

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
    change_state_while_start_time = time_global.time()
    while final_status_queue:
        cur_C_index = final_status_queue.popleft()
        # 队头节点已经到达最终态的不做处理
        if commitments[cur_C_index].status in final_status_set:
            continue
        elif commitments[cur_C_index].status == CommitmentStatus.ACT:
            # 如果前提条件是空，原地判断能否到达满足态
            if not commitments[cur_C_index].Prerequisites:
                commitments[cur_C_index].p = True
                commitments[cur_C_index].status = CommitmentStatus.BAS
                flag = get_state_change_flag(commitments,commitments[cur_C_index].result_Prerequisites)
                # flag == True 前提条件全部满足
                # flag == False 前提条件不被满足
                # flag == None 前提条件有可能被满足
                if flag == True and commitments[cur_C_index].result=='null':
                    commitments[cur_C_index].r = True
                    commitments[cur_C_index].status = CommitmentStatus.SAT
                    for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                        final_status_queue.append(infected_commitment_pr_index[1] - 1)
                elif flag == False and commitments[cur_C_index].result=='null':
                    # 结果有一个不被满足，状态变成VIO，更新当前时间
                    commitments[cur_C_index].r = False
                    commitments[cur_C_index].status = CommitmentStatus.VIO
                    for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                        final_status_queue.append(infected_commitment_pr_index[1] - 1)
                elif flag == None:
                    pass
                continue
            
            flag = get_state_change_flag(commitments,commitments[cur_C_index].Prerequisites)
            # 前提条件全部满足，变成就绪态
            if flag:
                commitments[cur_C_index].p = True
                commitments[cur_C_index].status = CommitmentStatus.BAS
                # 判断能不能直接到达最终态，并考虑把受到影响的承诺加入队列
                if commitments[cur_C_index].result_Prerequisites == None and commitments[cur_C_index].result=='null':
                    commitments[cur_C_index].status = CommitmentStatus.SAT
                    for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                        final_status_queue.append(infected_commitment_pr_index[1] - 1)
                    continue
            elif flag == False:
                # 前提条件有一个不满足，变成过期态，更新当前时间
                commitments[cur_C_index].p = False
                commitments[cur_C_index].status = CommitmentStatus.EXP
                for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                    final_status_queue.append(infected_commitment_pr_index[1] - 1)
            elif flag == None:
                # 前提条件可能被满足，不做处理
                pass
            
        # 前提条件全部满足，变成SAT态
        # 结果事件中有真实动作的不能在这里改变，这个函数只判断前提条件是否被满足/可能被满足
        # 结果事件中有真实动作的会在get_child函数中生成 SAT和VIO节点
        elif commitments[cur_C_index].status == CommitmentStatus.BAS and commitments[cur_C_index].result == 'null':
            # 如果r中仅有承诺依赖时可以直接变成SAT，否则会分裂成两个节点，这里不能改变，要加一个条件：真实动作为空
            if commitments[cur_C_index].result_Prerequisites == None and commitments[cur_C_index].result == 'null':
                commitments[cur_C_index].status = CommitmentStatus.SAT
                commitments[cur_C_index].r = True
                for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                    final_status_queue.append(infected_commitment_pr_index[1] - 1)
                continue
            
            flag = get_state_change_flag(commitments,commitments[cur_C_index].result_Prerequisites)
            
            # 结果依赖全都被满足，状态变成SAT，更新当前时间
            if flag and commitments[cur_C_index].result=='null':
                commitments[cur_C_index].r = True
                commitments[cur_C_index].status = CommitmentStatus.SAT
                for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                    final_status_queue.append(infected_commitment_pr_index[1] - 1)
            elif flag == False and commitments[cur_C_index].result=='null':
                # 结果依赖有一个不被满足，状态变成VIO，更新当前时间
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
            if flag == True:
                commitments[i].p = True
                commitments[i].status = CommitmentStatus.BAS
    other_code_for_end_time = time_global.time()
    new_node_start_time = time_global.time()
    new_node = TreeNode(commitments=create_new_commitments(commitments),parent=parent)
    new_node_end_time = time_global.time()
    new_node.player = player
    other_code_end_time = time_global.time()
    return new_node
    

# 返回当前节点玩家的孩子节点
# 当前节点只能有一个玩家做动作
# 只有结果事件中有真实动作的才会分裂成多个节点，否则直接改变至最终状态
# 对于时间相同的承诺，如果是同一个玩家做动作，可以一次性把当前玩家的动作完成，否则只能分时处理
def get_child(commitments,player):
    print("get_child,player = ",player,"commitments = ",[e.status.value for e in commitments])
    global time_global
    init_start_time = time_global.time()
    # 初始化
    global dependent_graph
    player_child_node_list = list()
    player_commitments_index_status_time = list()
    BAS_position = 0
    bas_effect = False
    result_dependent_is_sat = False
    init_end_time = time_global.time()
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
    print("player_commitments_index_status_time = ",player_commitments_index_status_time)
    sort_end_time = time_global.time()
    # 判断当前玩家是否存在就绪态承诺，如果存在，则生成两个节点：sat和vio，如果不存在，则生成一个节点exp
    has_bas_status = False
    for_index_status_start_time = time_global.time()
    for index,status,time in player_commitments_index_status_time:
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
                if flag:
                    bas_effect = True
                    break
        BAS_position += 1
    print("BAS_position = ",BAS_position)
        
    one_player_commitments_list = list()
    commitments_index_status_time_player = list()
    
    for i in range(len(commitments)):
        if commitments[i].status == CommitmentStatus.ACT:
            commitments_index_status_time_player.append((i,commitments[i].status,commitments[i].time,commitments[i].initiators[0]))
        elif commitments[i].status == CommitmentStatus.BAS:
            commitments_index_status_time_player.append((i,commitments[i].status,commitments[i].time_vio,commitments[i].initiators[0]))
    commitments_index_status_time_player = sorted(commitments_index_status_time_player,key=lambda x:x[2])
    
    bas_start_index = 0
    for i in range(len(commitments_index_status_time_player)):
        if commitments_index_status_time_player[i][3] == player and commitments_index_status_time_player[i][1] == CommitmentStatus.BAS:
            bas_start_index = commitments_index_status_time_player[i][0]
            break
        
    
    # 时间排序后的玩家承诺index切片
    # 确保这段时间内只有一个玩家在做动作
    for index_status_time_player in commitments_index_status_time_player:
        if index_status_time_player[3] == player:
            one_player_commitments_list.append(index_status_time_player[0])
        # else:
            break

    # 连续时间内同一个玩家的承诺不止一个，开始判断能否连续变换状态
    # 返回连续变换后的child_list
    if len(one_player_commitments_list) != 1:
        sat_commitments = create_new_commitments(commitments)
        sat_commitments[bas_start_index].status = CommitmentStatus.SAT
        vio_commitments = create_new_commitments(commitments)
        vio_commitments[bas_start_index].status = CommitmentStatus.VIO
        sat_commitments_child_node_list = continuous_change(commitments=sat_commitments,BAS_position=bas_start_index,player_index_list=one_player_commitments_list)
        vio_commitments_child_node_list = continuous_change(commitments=vio_commitments,BAS_position=bas_start_index,player_index_list=one_player_commitments_list)
        player_child_node_list = sat_commitments_child_node_list + vio_commitments_child_node_list
        return player_child_node_list
    
    for_index_status_end_time = time_global.time()
    
    # 只要有BAS状态而且result中有真实动作，就要生成两个节点，这里少一个判断逻辑
    # change_state函数可能会返回none，代表当前节点没有孩子节点，因为它做动作会导致时间小于当前时间的另一个玩家的承诺过期
    # build_tree中，如果一个节点没有孩子节点而且没有到达最终态，则这个节点不应该存在
    create_and_change_state_start_time = time_global.time()
    if bas_effect:
        cur_time = player_commitments_index_status_time[BAS_position][2]
        sat_child_node_start_time = time_global.time()
        sat_child_node = TreeNode(commitments=create_new_commitments(commitments))
        sat_child_node_end_time = time_global.time()
        sat_child_node.commitments[player_commitments_index_status_time[BAS_position][0]].status = CommitmentStatus.SAT
        change_state_start_time = time_global.time()
        sat_child_node = change_state(commitments=sat_child_node.commitments,player=sat_child_node.player,parent=sat_child_node.parent,player_commitments_index_status_time=player_commitments_index_status_time,BAS_position=BAS_position,bas_effect=bas_effect)
        change_state_end_time = time_global.time()
        player_child_node_list.append(sat_child_node)
        must_executed_start_time = time_global.time()
        must_executed = must_be_implemented(commitments[player_commitments_index_status_time[BAS_position][0]].result)
        must_executed_end_time = time_global.time()
        if not must_executed:
            vio_child_node_start_time = time_global.time()
            vio_child_node = TreeNode(commitments=create_new_commitments(commitments))
            vio_child_node.commitments[player_commitments_index_status_time[BAS_position][0]].status = CommitmentStatus.VIO
            vio_child_node_end_time = time_global.time()
            vio_change_state_start_time = time_global.time()
            vio_child_node = change_state(commitments=vio_child_node.commitments,player=vio_child_node.player,parent=vio_child_node.parent,player_commitments_index_status_time=player_commitments_index_status_time,BAS_position=BAS_position,bas_effect=bas_effect)
            vio_change_state_end_time = time_global.time()
            player_child_node_list.append(vio_child_node)
    # 这种节点不应该存在？
    # 打日志确定不存在主动成为过期态的节点
    # 状态变迁不会进入这个分支
    else:
        print("____debug—not_exist____")
        # 当前玩家没有bas状态的承诺，只能使某个承诺过期
        if not has_bas_status:
            exp_child_node = change_state(commitments=node.commitments,player=node.player,player_commitments_index_status_time=player_commitments_index_status_time,BAS_position=BAS_position,bas_effect=bas_effect)
            player_child_node_list.append(exp_child_node)
        # 当前玩家有bas状态的承诺，但是没有真实事件，不应该分裂成两个节点，直接原地修改状态
        # 原地修改后的节点承诺中如果还有玩家可以做动作，则变更节点的玩家归属，并判断是否分裂
        else:
            return False
    create_and_change_state_end_time = time_global.time()
    for child in player_child_node_list:
        print("get_child,child.commitments = ",[e.status.value for e in child.commitments])
    print("_______get_child_end_____")
    return player_child_node_list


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
        is_final_SAT_start_time = time_global.time()
        if commitments[i].status == CommitmentStatus.SAT:
            if commitments[i].initiators[0] == "player1":
                commitments[i].finalpayoff = [-1*int(commitments[i].Allpayoff[0]),1*int(commitments[i].Allpayoff[1])]
            else:
                commitments[i].finalpayoff = [1*int(commitments[i].Allpayoff[0]),-1*int(commitments[i].Allpayoff[1])]
            is_final_SAT_end_time = time_global.time()
        elif commitments[i].status == CommitmentStatus.EXP:
            exp_start_time = time_global.time()
            commitments[i].finalpayoff = [0,0]
            exp_end_time = time_global.time()
        elif commitments[i].status == CommitmentStatus.VIO:
            vio_start_time = time_global.time()
            commitments[i].finalpayoff = [0,0]
            vio_end_time = time_global.time()
        single_for_end_time = time_global.time()
    first_for_end_time = time_global.time()
    for i in range(len(commitments)):
        if commitments[i].status not in (CommitmentStatus.EXP,CommitmentStatus.VIO,CommitmentStatus.SAT):
            position = i -1
            break
    if flag:
        return True,commitments,position
    else:
        return False,commitments,position


# 判断当前时间下，玩家的就绪态承诺，还有没有可能做动作
# 
def player_has_actions(commitments,player,cur_time):
    for i in range(len(commitments)):
        if commitments[i].status in (CommitmentStatus.ACT,CommitmentStatus.EXP,CommitmentStatus.VIO,CommitmentStatus.SAT):
            continue
        if commitments[i].initiators[0] == player and commitments[i].status == CommitmentStatus.BAS and commitments[i].time_vio <= cur_time:
            return True
    return False
    
def print_path_to_root(node):
    if node is None:
        return
    print_path_to_root(node.parent)


node_num = 0
time_global = time
start_time = time_global.time()

def all_chilren_has_payoff(node):
    if not node.children:
        return False
    for child in node.children:
        if child.payoff == None:
            return False
    return True


def find_leaf_max_payoff_node(node):
    print("____find_leaf_max_payoff_node____START")
    stack = list()
    stack.append(node)
    node_list = list()
    while stack:
        cur_node = stack.pop()
        print("cur_node_commitments = ",[e.status.value for e in cur_node.commitments])
        flag,commitments,position = is_final(cur_node.commitments)
        if flag:
            node_list.append(cur_node)
            continue
        sub_EQ_node_list = find_sub_tree_max_payoff(cur_node)
        for sub_EQ_node in sub_EQ_node_list:
            stack.append(sub_EQ_node)
    print("____find_leaf_max_payoff_node____END")
    return node_list


# 构建博弈树
# 初始化一个全是ACT状态的根节点，然后分裂成各玩家的状态节点
# 如果有一个节点存在k个玩家的动作，这个节点复制k份，全都作为父节点的孩子
def build_tree(commitments):
    global time_global
    global node_num
    leaf_payoff_node_dict = {}
    max_time = 0
    start_time = time_global.time()
    root = TreeNode(commitments=commitments,parent=None)
    root.init()
    queue = deque()
    stack = list()
    # 如果root的孩子节点中只有一个玩家可以做动作，则直接把这个孩子作为root入队
    # 否则保留root，把root的孩子节点入队
    if len(root.children) == 1:
        root = root.children[0]
        stack.append(root)
    else:
        for child in root.children:
            stack.append(child)
    pop = 0
    time_thousand = 0
    node_number = 0
    ten_thousand_start_time = time_global.time()
    # 入栈-度栈顶元素-扩展栈顶元素-非叶子节点继续入栈-栈顶元素的孩子全是都有payoff就出栈并计算纳什均衡后释放内存
    while stack:
        iteration_start_time = time_global.time()
        other_players = set()
        left_players = set()
        cur_node = stack[-1]
        all_chilren_has_payoff_flag = False
        brother_node_leaf_list = list()
        if all_chilren_has_payoff(cur_node):
            all_chilren_has_payoff_flag = True
            compute_node = stack.pop()
            max_payoff_children = find_sub_tree_max_payoff(compute_node)
            max_payoff_children_commitments_set = set()
            for max_payoff_child in max_payoff_children:
                temp_list = [e.status.value for e in max_payoff_child.commitments]
                max_payoff_children_commitments_set.add(tuple(temp_list))
            children_len = len(compute_node.children)
            print("compute_node.ID = ",compute_node.ID,"compute_node.commitments = ",[e.status.value for e in compute_node.commitments],"compute_node.player = ",compute_node.player)
            for child in compute_node.children:
                print("child.ID = ",child.ID,"child.commitments = ",[e.status.value for e in child.commitments],"child.player = ",child.player)
                print("payoff = ",child.payoff)
            for i in range(children_len):
                # 删之前先取出兄弟节点的叶子节点，删完再挂到当前节点上
                # 如果当前要删除的节点在max_payoff_children中，则删除                
                compute_node_commitments_tuple = tuple([e.status.value for e in compute_node.children[0].commitments])
                if compute_node_commitments_tuple in max_payoff_children_commitments_set:
                    print("____compute_node_commitments_tuple IN max_payoff_children_commitments_set____")
                    print("compute_node.children[0].commitments = ",[e.status.value for e in compute_node.children[0].commitments])
                    del compute_node.children[0]
                # 否则先取出兄弟节点的叶子节点，存到一个列表中，删完兄弟节点再把叶子节点挂到当前节点上
                else:
                    print("____compute_node_commitments_tuple NOT IN max_payoff_children_commitments_set____")
                    print("compute_node.children[0].commitments = ",[e.status.value for e in compute_node.children[0].commitments])
                    brother_node_leaf_list = list()
                    brother_node_leaf_list = find_leaf_max_payoff_node(compute_node.children[0])
                    del compute_node.children[0]
            print()
            print("brother_node_leaf_list = ")
            for brother_node in brother_node_leaf_list:
                print("brother_node.payoff = ",brother_node.payoff,"brother_node.commitments = ",[e.status.value for e in brother_node.commitments],"brother_node.player = ",brother_node.player)
            print("max_payoff_children = ")
            for max_payoff_child in max_payoff_children:
                print("max_payoff_child.payoff = ",max_payoff_child.payoff,"max_payoff_child.commitments = ",[e.status.value for e in max_payoff_child.commitments],"max_payoff_child.player = ",max_payoff_child.player)
            print()
            max_payoff_children = max_payoff_children + brother_node_leaf_list
            brother_node_leaf_list = list()
            for child in max_payoff_children:
                compute_node.add_child(child)
                print("compute_node.child.ID = ",child.ID,"compute_node.child.commitments = ",[e.status.value for e in child.commitments])
                child.parent = compute_node
            compute_node.payoff = max_payoff_children[0].payoff
        if all_chilren_has_payoff_flag == False:
            # 遍历未到达最终态的承诺的玩家
            for commitment in cur_node.commitments:
                if commitment.status in (CommitmentStatus.EXP,CommitmentStatus.VIO,CommitmentStatus.SAT):
                    continue
                if commitment.initiators[0] not in left_players:
                    left_players.add(commitment.initiators[0])
                    
            # 输入当前节点，返回它的所有孩子节点
            get_child_start_time = time_global.time()
            cur_node_children = get_child(create_new_commitments(cur_node.commitments),cur_node.player)
            
            get_child_end_time = time_global.time()
           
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
                cur_node_temp = change_state(commitments=cur_node.commitments,player=cur_node.player,parent=cur_node.parent,player_commitments_index_status_time=player_commitments_index_status_time,BAS_position=BAS_position,bas_effect=bas_effect)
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
                        stack.append(new_node)
                cur_node_children_false_end_time = time_global.time()
                continue
            append_on_tree_start_time = time_global.time()
            
            # 如果当前节点的孩子节点是叶节点，则计算子树的纳什均衡，并把路径和收益保存到当前节点，删除子树不是纳什均衡的所有节点
            # 如果当前节点的孩子节点都有收益，也计算纳什均衡，并把路径和收益保存到当前节点，删除子树不是纳什均衡的所有节点
            # 如果当前节点的孩子节点中有多个节点的收益完全相同，就保留多条路径
            for cur_node_child in cur_node_children:
                cur_node_child.player = cur_node.player
                cur_node_child.parent = cur_node
                is_final_start_time = time_global.time()
                isfinal,payoff_commitments,position = is_final(create_new_commitments(cur_node_child.commitments))
                isfinal_end_time = time_global.time()
                
                if isfinal:
                    if_start_time = time_global.time()
                    player1_payoff = 0
                    player2_payoff = 0
                    for commitment in payoff_commitments:
                        player1_payoff += commitment.finalpayoff[0]
                        player2_payoff += commitment.finalpayoff[1]
                    cur_node_child.commitments = payoff_commitments
                    cur_node_child.payoff = (player1_payoff,player2_payoff)
                    cur_node_child_status_tuple = tuple([e.status.value for e in cur_node_child.commitments])
                    cur_node.add_child(cur_node_child)
                    if_end_time = time_global.time()
                else:
                    player_commitments_index_status_time = list()
                    for i in range(len(cur_node_child.commitments)):
                        if cur_node_child.commitments[i].status in (CommitmentStatus.ACT,CommitmentStatus.SAT,CommitmentStatus.EXP,CommitmentStatus.VIO):
                            continue
                        if cur_node_child.commitments[i].status == CommitmentStatus.BAS:
                            player_commitments_index_status_time.append((i,cur_node_child.commitments[i].status,cur_node_child.commitments[i].time_vio))
                    player_commitments_index_status_time = sorted(player_commitments_index_status_time,key=lambda x:x[2])
                    # next_time用来判断当前玩家在下一时刻能否做动作
                    next_time = player_commitments_index_status_time[0][2]
                    else_start_time = time_global.time()
                    only_one_player = True
                    has_cur_node_player = False
                    for commitment in cur_node_child.commitments:
                        if commitment.status in (CommitmentStatus.ACT,CommitmentStatus.EXP,CommitmentStatus.VIO,CommitmentStatus.SAT):
                            continue
                        only_one_player = only_one_player and commitment.initiators[0] == cur_node_child.player
                        if commitment.initiators[0] != cur_node_child.player:
                            other_players.add(commitment.initiators[0])
                        else:
                            has_cur_node_player = True
                    # 分裂的情况：其他玩家有就绪态承诺，而且时间和当前时间相同
                    # 现在是只要有未到达最终态承诺，就分裂成两个节点加入队列
                    # 有问题
                    if has_cur_node_player and player_has_actions(cur_node_child.commitments,cur_node_child.player,next_time):
                        cur_node_child_cp = create_new_node(cur_node_child)
                        cur_node.add_child(cur_node_child_cp)
                        stack.append(cur_node_child_cp)
                    if not only_one_player:
                        for other_player in other_players:
                            if player_has_actions(cur_node_child.commitments,other_player,next_time):
                                cur_node_child.player = other_player
                                other_player_child = create_new_node(cur_node_child)                            
                                cur_node.add_child(other_player_child)       
                                stack.append(other_player_child)
                    else_end_time = time_global.time()
                append_on_tree_end_time = time_global.time()
            iteration_end_time = time_global.time()
            iteration_time = iteration_end_time - iteration_start_time
            time_thousand += iteration_time
            # 打印每一次循环的执行时间
            if iteration_time > max_time:
                max_time = iteration_time
            if cur_node.ID > node_num:
                node_num = cur_node.ID
    
    end_time = time_global.time()
    print("____single_node_time____ = ",end_time-start_time)
    print("node_num = ",node_num)    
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


# 如果有多个孩子节点的收益相同，且是子树的纳什均衡，则全部保留，返回一个列表
def find_sub_tree_max_payoff(node):
    children = node.children
    player = node.player
    max_index = 0
    max_index_list = list()
    sub_EQ = None
    max_payoff_children = list()
    if player == "player1":
        for i in range(len(children)):
            if children[i].payoff[0] >= children[max_index].payoff[0]:
                max_index = i 
                sub_EQ = children[max_index].payoff
    elif player == "player2":
        for i in range(len(children)):
            if children[i].payoff[1] >= children[max_index].payoff[1]:
                max_index = i 
                sub_EQ = children[max_index].payoff
    print(f"player = {node.player} max_index = {max_index}, sub_EQ = {sub_EQ}, node.commitments = {[e.status.value for e in node.commitments]}")
    node.children[max_index].payoff = sub_EQ
    for i in range(len(children)):
        if children[i].payoff == sub_EQ:
            max_payoff_children.append(create_new_node(children[i]))
    return max_payoff_children
    


# 非递归，双栈后序遍历博弈树，计算子subEQ，每一个节点都保存路径
def postorder_traversal(root):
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
        cur_node.sub_game_path = list()
        # 如果是根节点，没有player属性，无法判断孩子节点的max_payoff，所有孩子的path都append进根节点的path，然后返回
        if cur_node.player == "root":
            for child in cur_node.children:
                cur_node.sub_game_path.append(child.sub_game_path)
            return cur_node
        sub_EQ_nodes = find_sub_tree_max_payoff(cur_node)
        cur_node.sub_game_path.append(cur_node)
        cur_node.payoff = sub_EQ_nodes[0].payoff
        if not sub_EQ_nodes[0].sub_game_path:
            cur_node.sub_game_path.append(sub_EQ_nodes[0])
        else:
            for sub_game_path_node in sub_EQ_nodes[0].sub_game_path:
                cur_node.sub_game_path.append(sub_game_path_node)
    return root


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


def parse_arguments():
    parser = argparse.ArgumentParser(description='Run the Flask app with optional file path argument.')
    parser.add_argument('-u', '--file_path', help='Path to the file to be processed.')
    return parser.parse_args()

if __name__ == '__main__':
    args = parse_arguments()
    file_path = args.file_path
    commitments_data = parse_commitment_file(file_path)
    commitments = get_commitments(commitments_data)
    copy_commitments = create_new_commitments(commitments)
    dependent_graph = get_dependent_graph(commitments)
    
    tree_root = build_tree(commitments=commitments)
    depth,width,total_node_num = tree_properties(tree_root)
    print("total_node_num = ",total_node_num)
    final_node = postorder_traversal(tree_root)
    if type(final_node.sub_game_path[0]) == list:
        for nodes in final_node.sub_game_path:
            for node in nodes:
                print("node_id = ",node.ID,"final_node = ",[e.status.value for e in node.commitments],"payoff = ",node.payoff,"player = ",node.player)
                node_final_status_result_time_list = list()
                for commitment in node.commitments:
                    if commitment.status == CommitmentStatus.SAT or commitment.status == CommitmentStatus.VIO:
                        node_final_status_result_time_list.append((commitment.result,commitment.time_vio))
                    elif commitment.status == CommitmentStatus.EXP:
                        node_final_status_result_time_list.append((commitment.result,commitment.time))
                node_final_status_result_time_list = sorted(node_final_status_result_time_list,key=lambda x:x[1])
                if len(node_final_status_result_time_list) != 0:
                    print("____action = ",node_final_status_result_time_list[-1][0])
                parent_node = node.parent
                cur_node_commitments_tup = tuple([e.status.value for e in node.commitments])
                for parent_node_child in parent_node.children:
                    parent_node_child_tup = tuple([e.status.value for e in parent_node_child.commitments])
                    if cur_node_commitments_tup == parent_node_child_tup:
                        continue
                    print("     brother_node_leaf = ",[e.status.value for e in parent_node_child.commitments],"payoff = ",parent_node_child.payoff,"parent_node_child.ID = ",parent_node_child.ID)
    else:
        for node in final_node.sub_game_path:
            print("node_id = ",node.ID,"final_node = ",[e.status.value for e in node.commitments],"payoff = ",node.payoff,"player = ",node.player)
            node_final_status_result_time_list = list()
            for commitment in node.commitments:
                if commitment.status == CommitmentStatus.SAT or commitment.status == CommitmentStatus.VIO:
                    node_final_status_result_time_list.append((commitment.result,commitment.time_vio))
                elif commitment.status == CommitmentStatus.EXP:
                    node_final_status_result_time_list.append((commitment.result,commitment.time))
            node_final_status_result_time_list = sorted(node_final_status_result_time_list,key=lambda x:x[1])
            if len(node_final_status_result_time_list) != 0:
                print("____action = ",node_final_status_result_time_list[-1][0])
            parent_node = node.parent
            cur_node_commitments_tup = tuple([e.status.value for e in node.commitments])
            for parent_node_child in parent_node.children:
                parent_node_child_tup = tuple([e.status.value for e in parent_node_child.commitments])
                if cur_node_commitments_tup == parent_node_child_tup:
                    continue
                print("     brother_node_leaf = ",[e.status.value for e in parent_node_child.commitments],"payoff = ",parent_node_child.payoff,"parent_node_child.ID = ",parent_node_child.ID)
    print("total_node_num = ",total_node_num)
    
    print("____dependent_graph____ = ",dependent_graph)
    
    app.run(host='127.0.0.1', port=5002,debug=False)