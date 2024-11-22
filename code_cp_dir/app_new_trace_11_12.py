from enum import Enum
from collections import deque
import copy
#from flask import Flask, render_template, jsonify,json,request
# from flask_sqlalchemy import SQLAlchemy
#import json
#import sys
import argparse
import re
import time
from anytree import RenderTree
from anytree.exporter import UniqueDotExporter
import random
import graph_to_execute_order
import filter_condition
from simulation_functions.snapshot_map import *

class CommitmentStatus(Enum):
    ACT = 1
    BAS = 2
    SAT = 3
    EXP = 4
    VIO = 5
    
time_global = time
ten_thousand_start_time = time_global.time()

class Commitment:
    def __init__(self, commitment_id, initiators, receivers, Prerequisites, result, time,payoff = None):
        global function_map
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
        # self.finalpayoff = None
        
        self.status = CommitmentStatus.ACT
        self.p = False
        
        # function_key = result.split('(')[0]
        
        # snap_shot_id = create_snapshot()
        # execute_and_save_snapshot(function_key,function_map[function_key]['caller'],function_map[function_key]['caller_private_key'],*function_map[function_key]['args'])
        # if filter_condition.filter_prerequisits(Prerequisites) == '' or Prerequisites == None:
        #     if snap_shot_id != False:
        #         self.status = CommitmentStatus.BAS
        #         self.p = True
            
        # else:
        #     self.status = CommitmentStatus.ACT
        #     self.p = False
            
        # revert_to_snapshot(snap_shot_id)
        
            
            
        # 用字典存合约之间的依赖关系
        if filter_condition.filter_prerequisits(Prerequisites) == '' or Prerequisites == None:
            self.Prerequisites = None
        else:
            self.Prerequisites = Prerequisites
            
            
        # 承诺状态的最终收益
        # if self.status == CommitmentStatus.SAT:
        #     if commitments[i].initiators[0] == "player1":
        #         commitments[i].finalpayoff = [-1*int(commitments[i].Allpayoff[0]),1*int(commitments[i].Allpayoff[1])]
        #     else:
        #         commitments[i].finalpayoff = [1*int(commitments[i].Allpayoff[0]),-1*int(commitments[i].Allpayoff[1])]
        # elif self.status == CommitmentStatus.EXP:
        #     self.finalpayoff = self.Allpayoff[1]
        # elif self.status == CommitmentStatus.VIO:
        #     self.finalpayoff = self.Allpayoff[2]
            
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

# 博弈树节点信息：承诺：commitment，孩子节点列表：children，父节点：parent
class TreeNode:
    global time_global
    _id_counter = 0  # Class-level variable to keep track of IDs
    def __init__(self, commitments, parent=None):
        global Commitments
        tree_node_init_start_time = time_global.time()
        self.ID = TreeNode._id_counter  # Assign a unique ID to each node
        TreeNode._id_counter += 1  # Increment the ID counter
        
        if TreeNode._id_counter % 30000==0:
            ten_thousand_end_time = time_global.time()
            print("cur_node.id = ",TreeNode._id_counter,"time = ",ten_thousand_end_time - ten_thousand_start_time)
            
        self.commitments = commitments
        self.children = []
        self.parent = parent
        self.player = "root"
        self.payoff = None
        self.sub_game_path = []
        self.has_target = None
        self.on_EQ_trace = None
        self.node_state = 0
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
        Commitments_len = len(Commitments)
        for i in range(Commitments_len):
            if Commitments[i].Prerequisites == None:
                prerequisits_is_none_index_time_list.append((i,Commitments[i].time_vio))
        prerequisits_is_none_index_time_list = sorted(prerequisits_is_none_index_time_list,key = lambda x:x[1])
        # 创建一个字典，用于存储相同第二个元素的元组列表
        time_dict = {}
        for index, time in prerequisits_is_none_index_time_list:
            if time not in time_dict:
                time_dict[time] = []
            time_dict[time].append((index, time))

        # 筛选出具有相同第二个元素的元组
        # filtered_list = [time_list for time_list in time_dict.values() if len(time_list) > 1]
        # print("filtered_list = ",filtered_list)
        # 如果没有具有相同第二个元素的元组，则保留第二个元素最小的元组
        filtered_list = []
        
        if not filtered_list:
            min_time = min(prerequisits_is_none_index_time_list, key=lambda x: x[1])[1]
            for index, time in prerequisits_is_none_index_time_list:
                if time == min_time:
                    filtered_list.append((index, time))

        filtered_list = filtered_list
        
        for index_time in filtered_list:
            if Commitments[index_time[0]].initiators[0] not in players:
                players.add(Commitments[index_time[0]].initiators[0])
                        
        if len(players) > 1:
            for player in players:
                commitments_cp = self.commitments
                node_child = TreeNode(commitments=commitments_cp,parent=self)
                node_child.player = player
                node_child.parent = self
                node_child.on_EQ_trace = True
                self.children.append(node_child)
                
            self.commitments = [CommitmentStatus.ACT.value for i in range(Commitments_len)]
            # print("self.commitments = ",self.commitments)
        else:
            self.player = list(players)[0]
            self.on_EQ_trace = True
            
        # for child in self.children:
        #     print("child.commitments = ,",child.commitments,"child.player = ",child.player)
            # self.commitments = [1 for i in range(Commitments_len)]
            
        # self.commitments = [1 for i in range(Commitments_len)]
        
        # # for i in range(Commitments_len):
        # #     Commitments[i].status = CommitmentStatus.ACT
        # #     Commitments[i].p = False
        # #     Commitments[i].r = False
        # #     Commitments[i].tc = False
            
        # commitments_cp = []
        # # commitments_cp = create_new_commitments(self.commitments)
        # # for i in range(len(commitments_cp)):
        # #     if commitments_cp[i].Prerequisites == None:
        # #         commitments_cp[i].status = CommitmentStatus.BAS
        
        # for player in players:
        #     for i in range(Commitments_len):
        #         if Commitments[i].initiators[0] == player:
        #             # flag = True
        #             # or_flag = False
        #             # and_opration = False
        #             if Commitments[i].Prerequisites == None or Commitments[i].Prerequisites == '':
        #                 child_node = TreeNode(commitments=commitments_cp,parent=self)
        #                 child_node.player = player
        #                 self.children.append(child_node)
        #                 break
                    
        #             # flag = get_state_change_flag(create_new_commitments(Commitments),Commitments[i].Prerequisites)
        #             # if flag:                               
        #             #     child_node = TreeNode(commitments=commitments_cp,parent=self)
        #             #     child_node.player = player
        #             #     self.children.append(child_node)
        #             #     break
                    
    # 打印树的结构
    def __str__(self, level=0):
        status = list()
        for term in Commitments:
            status.append(term.status)
        ret = "\t" * level + f"{[e for e in status]}" + "\n"+"\n"
        for child in self.children:
            ret += child.__str__(level + 1)
        return ret


def get_node_player(node):
    #print("get_node_player node = ",node.commitments)
    commitments = node.commitments
    players = set()
    prerequisits_is_OK_index_time_list = list()
    commitments_len = len(commitments)
    for i in range(commitments_len):
        if commitments[i] == CommitmentStatus.BAS.value:
            prerequisits_is_OK_index_time_list.append((i,Commitments[i].time_vio))
        if commitments[i] == CommitmentStatus.ACT.value:
            prerequisits_is_OK_index_time_list.append((i,Commitments[i].time))
            
    if not prerequisits_is_OK_index_time_list:
        players.add("leaf")
        # get_leaf_payoff(node)
        return players
    
    prerequisits_is_OK_index_time_list = sorted(prerequisits_is_OK_index_time_list,key = lambda x:x[1])
    # print("prerequisits_is_OK_index_time_list = ",prerequisits_is_OK_index_time_list)
    
    # 创建一个字典，用于存储相同第二个元素的元组列表
    time_dict = {}
    for index, time in prerequisits_is_OK_index_time_list:
        if time not in time_dict:
            time_dict[time] = []
        time_dict[time].append((index, time))

    filtered_list = list()
    # 筛选出具有相同第二个元素的元组

    # 如果没有具有相同第二个元素的元组，则保留第二个元素最小的元组    
    if not filtered_list:
        min_time = min(prerequisits_is_OK_index_time_list, key=lambda x: x[1])[1]
        for index, time in prerequisits_is_OK_index_time_list:
            if time == min_time:
                filtered_list.append((index, time))
        
    
    for index_time in filtered_list:
        if Commitments[index_time[0]].initiators[0] not in players:
            players.add(Commitments[index_time[0]].initiators[0])
            
            
    return players
    
def create_new_node(node):
    # print("create_new_node_BEGIN")
    new_node = TreeNode(commitments=node.commitments,parent=node.parent)
    new_node.player = node.player
    new_node.sub_game_path = node.sub_game_path
    new_node.payoff = node.payoff
    new_node.children = node.children
    new_node.sub_game_path = node.sub_game_path
    return new_node

# 解析文件
def parse_commitment_file(file_path,player_map):
    commitments = []
    line_id = 1
    with open(file_path, 'r', encoding='utf-8') as file:
        for line in file:
            # 在合同文件中增加注释等信息
            # 如果文件的开头不是p，是无效信息，则跳过解析这一行
            
            values = line.strip().split(';')

            if len(values) != 6:
                raise Exception(f"line {line_id}'s arguments num is not correct")
            
            commitment_id = str(len(commitments) + 1)
            initiators = values[0].split(',')
            initiators[0] = player_map[values[0]]
            
            if len(initiators) != 1:
                raise Exception(f"line {line_id}'s initiator num is not correct")
            
            receivers = values[1].split(',')
            receivers[0] = player_map[values[1]]
            
            if len(receivers) != 1:
                raise Exception(f"line {line_id}'s receiver num is not correct")
            
            p = values[2]
            
            # 解析,有问题，换成｜
            r = values[3].split('|')
            if len(r) != 2:
                raise Exception(f"line {line_id}'s result num is not correct")
            
            # 时间有两个（act_time_out,bas_time_out）
            time = values[4].split(' ')
            if len(time) != 2:
                raise Exception(f"line {line_id}'s time num is not correct")
            
            payoff = values[5].split(' ')
            if len(payoff) !=2:
                raise Exception(f"line {line_id}'s payoff num is not correct")
            
            commitments.append((commitment_id, initiators, receivers, p, r, time,payoff))
            line_id += 1
    return commitments


# 传入一组承诺和当前需要判断状态变化承诺的依赖条件，返回当前承诺的依赖条件是否都被满足：
# True：全都满足，状态变成SAT
# False：没有满足，状态变成EXP/VIO
# None：有可能被满足，当前承诺状态不变，直接pass
def get_state_change_flag(commitments,Prerequisites):
    Prerequisites = filter_condition.filter_prerequisits(Prerequisites)
    if not Prerequisites:
        return True
    Prerequisites_list = list()
    or_list = Prerequisites.split(" or ")
    and_list = list()
    final_flag = False
    not_final = False
    final_status_set = (CommitmentStatus.SAT.value,CommitmentStatus.EXP.value,CommitmentStatus.VIO.value)
    for and_str in or_list:
        temp_dict = dict()
        and_element_list = and_str.split(" and ")
        and_flag = True
        for and_element in and_element_list:
            
            and_element = and_element.split(":")
            temp_dict[int(and_element[0])] = and_element[1]
        for key,value in temp_dict.items():
            if commitments[key-1] not in final_status_set:
                not_final = True
                # if commitments == [3, 3, 3, 5, 4, 4, 4, 1, 2]: 
                #     print(f"commitments[{key-1}] = {commitments[key-1]}")
                break
        # if commitments == [3, 3, 3, 5, 4, 4, 4, 1, 2]: 
        #     print("not_final = ",not_final)
        for key,value in temp_dict.items():
            key = int(key)-1
            if commitments[key] not in final_status_set or key < 0:
                continue
            if value == 'sat':
                and_flag = and_flag and commitments[key] == CommitmentStatus.SAT.value
            elif value == 'exp':
                and_flag = and_flag and commitments[key] == CommitmentStatus.EXP.value
            elif value == 'vio':
                and_flag = and_flag and commitments[key] == CommitmentStatus.VIO.value
        if and_flag and not_final:
            return None
        if and_flag:
            return True
        final_flag = final_flag or and_flag
    return final_flag

# 生成依赖图
def get_dependent_graph(commitments):
    dependent_graph = {}
    dependent_graph[0] = []
    for commitment in commitments:
        dependent_graph[int(commitment.commitment_id)] = []
    for commitment in commitments:
        
        if not filter_condition.filter_prerequisits(commitment.Prerequisites):
            continue
        
        Prerequisit_list = list()
        or_list = filter_condition.filter_prerequisits(commitment.Prerequisites).split(" or ")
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
        or_list = filter_condition.filter_prerequisits(commitment.result_Prerequisites).split(" or ")
        # and_list 中存的是当前条件的 id:state  
        and_list = list()
        temp_dict = dict()
        for and_str in or_list:
            and_element_list = and_str.split(" and ")
            for and_element in and_element_list:
                and_list.append(and_element)
        for and_element in and_list:
            print("and_list = ",and_list)
            and_element = and_element.split(":")
            temp_dict[int(and_element[0])] = and_element[1]
            
        # 这里结果事件的依赖图追加到了前提条件的依赖图中，可能有问题！！！！
        for key,value in temp_dict.items():
            dependent_graph[key].append((f"p.{key}.{value[0]}",int(commitment.commitment_id)))   
            
    return dependent_graph


# 输入一个节点，返回这个节点的最终状态
# 判断时间变化会不会引起非当前玩家的承诺过期，如果会，则返回None
# 遇到承诺的状态为BAS的就要返回，不能继续对队列中的其他承诺做处理，因为在这个节点需要生成分支
# 这个函数确定当前时间后就不会继续更新
def change_state_bas(node,player_commitments_index_status_time,BAS_position,bas_effect):
    # print("______change_state_begin______ = ",node.commitments)
    # 记录node的回滚ID，状态改变结束后回滚到初始状态
    state_init_snap_shot_id = node.node_state

    commitments=node.commitments
    player=node.player
    parent=node.parent
    global time_global
    global Commitments
    global dependent_graph
    final_status_queue = deque()
    final_status_set = (CommitmentStatus.SAT.value,CommitmentStatus.EXP.value,CommitmentStatus.VIO.value)
    # 如果有结果可以直接改变的承诺，优先改变这些承诺，再做后续判断
    # init_start_time = time_global.time()
    # print("____change_state,args:bas_effect = ",bas_effect,"BAS_position = ",BAS_position,"player_commitments_index_status_time = ",player_commitments_index_status_time)
    if bas_effect:
        # print("bas=true")
        # 初始化当前时间、备份当前承诺、改变当前承诺的状态
        cur_time = player_commitments_index_status_time[BAS_position][2]
        # 由于当前承诺状态改变而影响的承诺加入队列
        for infected_commitment_pr_index in dependent_graph[player_commitments_index_status_time[BAS_position][0]+1]:
            final_status_queue.append(infected_commitment_pr_index[1] - 1)
            
    
    # else:
    #     # print("bas=false")
    #     cur_time = player_commitments_index_status_time[0][2]
    #     if commitments[player_commitments_index_status_time[0][0]] == CommitmentStatus.ACT.value:
    #         commitments[player_commitments_index_status_time[0][0]] = CommitmentStatus.EXP.value
    #     elif commitments[player_commitments_index_status_time[0][0]] == CommitmentStatus.BAS.value:
    #         commitments[player_commitments_index_status_time[0][0]] = CommitmentStatus.VIO.value
    #     for infected_commitment_pr_index in dependent_graph[player_commitments_index_status_time[0][0]+1]:
            # final_status_queue.append(infected_commitment_pr_index[1] - 1)
            
            
    # init_end_time = time_global.time()
    # change_state_while_start_time = time_global.time()
    # print("final_status_queue = ",final_status_queue)
    
    
    while final_status_queue:
        cur_C_index = final_status_queue.popleft()
        # 队头节点已经到达最终态的不做处理     
        if commitments[cur_C_index] in final_status_set:
            continue
        elif commitments[cur_C_index] == CommitmentStatus.ACT.value:
            # 如果前提条件是空，原地判断能否到达满足态
            # if not filter_condition.filter_prerequisits(Commitments[cur_C_index].Prerequisites):
            #     # todo：直接模拟执行当前函数，看能否执行成功，执行成功就把当前节点的node_state改为最新的snap_shot_id
            #     function_key = index_to_function_name[cur_C_index]
            #     snap_shot_id = create_snapshot()
            #     execute_result_snapshot = execute_and_save_snapshot(function_key,function_map[function_key]['caller'],function_map[function_key]['caller_private_key'],*function_map[function_key]['args'])
            #     if execute_result_snapshot != False:
            #         node.node_state = execute_result_snapshot
            #         state_init_snap_shot_id = execute_result_snapshot
            #         commitments[cur_C_index] = CommitmentStatus.SAT.value
            #         continue
            #     else:
            #         continue
                
            #     # todo:原来的判断逻辑删掉？
            #     # commitments[cur_C_index].p = True
            #     commitments[cur_C_index] = CommitmentStatus.BAS.value
            #     flag = get_state_change_flag(commitments,Commitments[cur_C_index].result_Prerequisites)
            #     # flag == True 前提条件全部满足
            #     # flag == False 前提条件不被满足
            #     # flag == None 前提条件有可能被满足
            #     if flag == True and Commitments[cur_C_index].result=='null':
            #         # commitments[cur_C_index].r = True
            #         commitments[cur_C_index] = CommitmentStatus.SAT.value
            #         for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
            #             final_status_queue.append(infected_commitment_pr_index[1] - 1)
            #     elif flag == False and Commitments[cur_C_index].result=='null':
            #         # 结果有一个不被满足，状态变成VIO，更新当前时间
            #         # commitments[cur_C_index].r = False
            #         commitments[cur_C_index] = CommitmentStatus.VIO.value
            #         for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
            #             final_status_queue.append(infected_commitment_pr_index[1] - 1)
            #     elif flag == None:
            #         pass
            #     continue
            
            flag = get_state_change_flag(commitments,filter_condition.filter_prerequisits(Commitments[cur_C_index].Prerequisites))
            # if commitments == [3, 3, 3, 5, 4, 4, 4, 1, 2]: 
            #     print("commitments = ",commitments,"flag =",flag )
            # todo:前提条件全部满足，并且模拟执行成功，变成就绪态后回滚
            if flag == True:
                function_key = index_to_function_name[cur_C_index]
                snap_shot_id = create_snapshot()
                execute_result_snapshot = execute_and_save_snapshot(function_key,function_map[function_key]['caller'],function_map[function_key]['caller_private_key'],*function_map[function_key]['args'])
                
                if execute_result_snapshot != False:
                    commitments[cur_C_index] = CommitmentStatus.BAS.value
                    # if node.commitments == [3,3,3,2,2,4]:
                    #     player1_leaf_node_balance =  get_payoff(address_map[reversed_map['player1']]) - init_balance['player1']
                    #     player2_leaf_node_balance =  get_payoff(address_map[reversed_map['player2']]) - init_balance['player2']
                    #     print("node = ",node.commitments,"player1_leaf_node_balance = ",player1_leaf_node_balance,"player2_leaf_node_balance = ",player2_leaf_node_balance)
                    revert_to_snapshot(snap_shot_id)
                    # if node.commitments == [3,3,3,2,2,4]:
                    #     player1_leaf_node_balance =  get_payoff(address_map[reversed_map['player1']]) - init_balance['player1']
                    #     player2_leaf_node_balance =  get_payoff(address_map[reversed_map['player2']]) - init_balance['player2']
                    #     print("node = ",node.commitments,"player1_leaf_node_balance = ",player1_leaf_node_balance,"player2_leaf_node_balance = ",player2_leaf_node_balance)
                    continue
                else:
                    if node.commitments == [3,3,3,2,2,1]:
                        player1_leaf_node_balance =  get_payoff(address_map[reversed_map['player1']]) - init_balance['player1']
                        player2_leaf_node_balance =  get_payoff(address_map[reversed_map['player2']]) - init_balance['player2']
                        print("exp node = ",node.commitments,"player1_leaf_node_balance = ",player1_leaf_node_balance,"player2_leaf_node_balance = ",player2_leaf_node_balance)
                    commitments[cur_C_index] = CommitmentStatus.EXP.value
                    if node.commitments == [3,3,3,2,2,4]:
                        player1_leaf_node_balance =  get_payoff(address_map[reversed_map['player1']]) - init_balance['player1']
                        player2_leaf_node_balance =  get_payoff(address_map[reversed_map['player2']]) - init_balance['player2']
                        print("node = ",node.commitments,"player1_leaf_node_balance = ",player1_leaf_node_balance,"player2_leaf_node_balance = ",player2_leaf_node_balance)
                    
                # commitments[cur_C_index] = CommitmentStatus.BAS.value
                # 判断能不能直接到达最终态，并考虑把受到影响的承诺加入队列
                # if Commitments[cur_C_index].result_Prerequisites == None and Commitments[cur_C_index].result=='null':
                # todo:结果事件一定是一个函数，不会为空，这里的逻辑不会生效
                if get_state_change_flag(commitments,Commitments[cur_C_index].result_Prerequisites) and Commitments[cur_C_index].result=='null':
                    commitments[cur_C_index] = CommitmentStatus.SAT.value
                    for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                        final_status_queue.append(infected_commitment_pr_index[1] - 1)
                    # continue
                
            elif flag == False:
                # 前提条件有一个不满足，变成过期态
                # commitments[cur_C_index].p = False
                if node.commitments == [3,3,3,2,2,1]:
                    player1_leaf_node_balance =  get_payoff(address_map[reversed_map['player1']]) - init_balance['player1']
                    player2_leaf_node_balance =  get_payoff(address_map[reversed_map['player2']]) - init_balance['player2']
                    print("node = ",node.commitments,"player1_leaf_node_balance = ",player1_leaf_node_balance,"player2_leaf_node_balance = ",player2_leaf_node_balance)
                commitments[cur_C_index] = CommitmentStatus.EXP.value
                if node.commitments == [3,3,3,2,2,4]:
                    player1_leaf_node_balance =  get_payoff(address_map[reversed_map['player1']]) - init_balance['player1']
                    player2_leaf_node_balance =  get_payoff(address_map[reversed_map['player2']]) - init_balance['player2']
                    print("node = ",node.commitments,"player1_leaf_node_balance = ",player1_leaf_node_balance,"player2_leaf_node_balance = ",player2_leaf_node_balance)
                for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                    final_status_queue.append(infected_commitment_pr_index[1] - 1)
                    
            elif flag == None:
                # 前提条件可能被满足，不做处理
                pass
            
        # 前提条件全部满足，变成SAT态
        # 结果事件中有真实动作的不能在这里改变，这个函数只判断前提条件是否被满足/可能被满足
        # 结果事件中有真实动作的会在get_child函数中生成 SAT和VIO节点
        # todo:结果事件一定是一个函数，不会为空，这里的逻辑不会生效
        elif commitments[cur_C_index] == CommitmentStatus.BAS.value and Commitments[cur_C_index].result == 'null':
            # 如果r中仅有承诺依赖时可以直接变成SAT，否则会分裂成两个节点，这里不能改变，要加一个条件：真实动作为空
            if get_state_change_flag(commitments,filter_condition.filter_prerequisits(Commitments[cur_C_index].result_Prerequisites)) and Commitments[cur_C_index].result == 'null':
                function_key = index_to_function_name[cur_C_index]
                execute_result_snapshot = execute_and_save_snapshot(function_key,function_map[function_key]['caller'],function_map[function_key]['caller_private_key'],*function_map[function_key]['args'])
                if snap_shot_id != False:
                    execute_result_snapshot[cur_C_index] = CommitmentStatus.SAT.value
                    node.node_state = execute_result_snapshot
                    continue
                # commitments[cur_C_index].r = True
                for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                    final_status_queue.append(infected_commitment_pr_index[1] - 1)
                continue
            
            flag = get_state_change_flag(Commitments,filter_condition.filter_prerequisits(commitments[cur_C_index].result_Prerequisites))
            
            # 结果依赖全都被满足，状态变成SAT，更新当前时间
            if flag==True and Commitments[cur_C_index].result=='null':
                commitments[cur_C_index] = CommitmentStatus.SAT.value
                for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                    final_status_queue.append(infected_commitment_pr_index[1] - 1)
                
            elif flag == False and commitments[cur_C_index].result=='null':
                # 结果依赖有一个不被满足，状态变成VIO，更新当前时间
                # commitments[cur_C_index].r = False
                commitments[cur_C_index] = CommitmentStatus.VIO.value
                for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                    final_status_queue.append(infected_commitment_pr_index[1] - 1)
                
                # 结果有真实事件/有一个依赖可能被满足，不做处理
            elif flag == None:
                pass

    
    for i in range(len(commitments)):
        if commitments[i] in final_status_set:
            continue
        if commitments[i] == CommitmentStatus.ACT.value and Commitments[i].time < cur_time:
            commitments[i] = CommitmentStatus.EXP.value
            for infected_commitment_pr_index in dependent_graph[i+1]:
                final_status_queue.append(infected_commitment_pr_index[1]-1)
        elif commitments[i] == CommitmentStatus.BAS.value and Commitments[i].time_vio < cur_time:
            commitments[i] = CommitmentStatus.VIO.value
            for infected_commitment_pr_index in dependent_graph[i+1]:
                final_status_queue.append(infected_commitment_pr_index[1]-1)
          
                    
    # 受到影响的承诺才会改变状态，没有受到影响的承诺，如果前提条件被满足，状态也不会改变
    # 需要加一个判断逻辑：每当有一个承诺的状态改变，就要检查所有承诺的状态能否被影响
    # todo：这里的循环判断会模拟执行好多次
    for i in range(len(commitments)):
        if commitments[i] in final_status_set:
            continue
        elif commitments[i] == CommitmentStatus.ACT.value:
            if not filter_condition.filter_prerequisits(Commitments[i].Prerequisites):
                function_key = index_to_function_name[i]
                snap_shot_id = create_snapshot()
                execute_result_snapshot = execute_and_save_snapshot(function_key,function_map[function_key]['caller'],function_map[function_key]['caller_private_key'],*function_map[function_key]['args'])
                if execute_result_snapshot != False:
                    commitments[i] = CommitmentStatus.BAS.value
                    revert_to_snapshot(snap_shot_id)
                # commitments[i].p = True
                continue
            flag = get_state_change_flag(commitments,filter_condition.filter_prerequisits(Commitments[i].Prerequisites))
            if flag == True:
                function_key = index_to_function_name[i]
                snap_shot_id = create_snapshot()
                execute_result_snapshot = execute_and_save_snapshot(function_key,function_map[function_key]['caller'],function_map[function_key]['caller_private_key'],*function_map[function_key]['args'])
                if execute_result_snapshot != False:
                    commitments[i] = CommitmentStatus.BAS.value
                    revert_to_snapshot(snap_shot_id)
                else:
                    commitments[i] = CommitmentStatus.EXP.value
    # if node.commitments == [3,3,3,2,2,4]:
    # player1_leaf_node_balance =  get_payoff(address_map[reversed_map['player1']]) - init_balance['player1']
    # player2_leaf_node_balance =  get_payoff(address_map[reversed_map['player2']]) - init_balance['player2']
    # print("final  node = ",node.commitments,"player1_leaf_node_balance = ",player1_leaf_node_balance,"player2_leaf_node_balance = ",player2_leaf_node_balance)
        

                
    # print("______change_state_end______ = ",node.commitments)


def must_be_implemented(input_str):
    pattern = r'must\((.*?)\)'
    match = re.search(pattern, input_str)
    return match is not None

# def cur_player_has_actions(node,player,cur_player_action_time):
#     commitments = node.commitments
    
#     for i in range(len(commitments)):
#         if commitments[i] in (CommitmentStatus.SAT.value,CommitmentStatus.EXP.value,CommitmentStatus.VIO.value):
#             # print("continue","i = ",i)
#             continue
#         if Commitments[i].initiators[0] == player and commitments[i] == CommitmentStatus.ACT.value:
#             player_commitments_index_status_time.append((i,commitments[i],Commitments[i].time))
#         elif Commitments[i].initiators[0] == player and commitments[i] == CommitmentStatus.BAS.value:
#             player_commitments_index_status_time.append((i,commitments[i],Commitments[i].time_vio))
            
#     return True

def get_leaf_payoff(node):
    # if node.player != 'leaf':
    #     print("not leaf node")
    #     return None
    global player_map
    global Commitments
    global reversed_map
    global init_balance
    Commitments_len = len(Commitments)
    payoff = [0,0]
    # todo：收益直接查
    # 回滚到当前叶子结点的状态，计算和根节点的收益之差
    revert_to_snapshot(node.node_state)
    player1_leaf_node_balance =  get_payoff(address_map[reversed_map['player1']]) - init_balance['player1']
    player2_leaf_node_balance =  get_payoff(address_map[reversed_map['player2']]) - init_balance['player2']
    payoff = [player1_leaf_node_balance,player2_leaf_node_balance]
    # todo:原来的计算收益逻辑
    # for i in range(Commitments_len):
    #     if node.commitments[i] == CommitmentStatus.SAT.value:
    #         if Commitments[i].initiators[0] == 'player1':
    #             payoff[0] -= int(Commitments[i].Allpayoff[0])
    #             payoff[1] += int(Commitments[i].Allpayoff[1])
    #         elif Commitments[i].initiators[0] == 'player2':
    #             payoff[1] -= int(Commitments[i].Allpayoff[1])
    #             payoff[0] += int(Commitments[i].Allpayoff[0])
                
    node.payoff = payoff
    
    
    
# 返回当前节点玩家的孩子节点
# 当前节点只能有一个玩家做动作
# 只有结果事件中有真实动作的才会分裂成多个节点，否则直接改变至最终状态
# 对于时间相同的承诺，如果是同一个玩家做动作，可以一次性把当前玩家的动作完成，否则只能分时处理
# def get_child(commitments,player):
def get_child_bas(node):
    global time_global
    init_start_time = time_global.time()
    # 初始化
    global dependent_graph
    global Commitments
    global index_to_function_name
    global function_map
    commitments = node.commitments
    player = node.player
    player_child_node_list = list()
    player_commitments_index_status_time = list()
    BAS_position = 0
    bas_effect = False
    result_dependent_is_sat = False
    
    # 按时间排序生成当前玩家承诺的有序列表
    # 检查当前玩家能否做动作，如果不能做动作，则直接返回空列表
    for i in range(len(commitments)):
        if commitments[i] in (CommitmentStatus.SAT.value,CommitmentStatus.EXP.value,CommitmentStatus.VIO.value):
            continue
        if Commitments[i].initiators[0] == player and commitments[i] == CommitmentStatus.ACT.value:
            player_commitments_index_status_time.append((i,commitments[i],Commitments[i].time))
        elif Commitments[i].initiators[0] == player and commitments[i] == CommitmentStatus.BAS.value:
            player_commitments_index_status_time.append((i,commitments[i],Commitments[i].time_vio))
            
    player_commitments_index_status_time = sorted(player_commitments_index_status_time,key=lambda x:x[2])
    
    # 判断当前玩家是否存在就绪态承诺，如果存在，则生成两个节点：sat和vio，如果不存在，则生成一个节点exp
    has_bas_status = False
    
    # 现在一定是顺序执行，只要找到第一个不是最终态的承诺判断状态即可
    for index,status,time in player_commitments_index_status_time:
        if commitments[index] in (CommitmentStatus.SAT.value,CommitmentStatus.EXP.value,CommitmentStatus.VIO.value):
            BAS_position += 1
        else:
            if commitments[index] == CommitmentStatus.BAS.value:
                bas_effect = True
            else:
                bas_effect = False
            break
    
    # 老版本BAS_position 
    # for index,status,time in player_commitments_index_status_time:
    #     if commitments[index] == CommitmentStatus.BAS.value:
    #         has_bas_status = True
    #         flag = True
    #         # 结果事件不为空时 表明有真实动作 此时bas_effect = True 否则直接原地修改状态
    #         if Commitments[index].result != 'null':
    #             if Commitments[index].result_Prerequisites == None:
    #                 bas_effect = True
    #                 break
    #             flag = get_state_change_flag(commitments,Commitments[index].result_Prerequisites)
    #             if flag:
    #                 bas_effect = True
    #                 break
    #     BAS_position += 1
    
    
    # 只要有BAS状态而且result中有真实动作，就要生成两个节点，这里少一个判断逻辑
    # change_state函数可能会返回none，代表当前节点没有孩子节点，因为它做动作会导致时间小于当前时间的另一个玩家的承诺过期
    # build_tree中，如果一个节点没有孩子节点而且没有到达最终态，则这个节点不应该存在
    # create_and_change_state_start_time = time_global.time()
    # print("bas_effect = ",bas_effect)
    if bas_effect:
        cur_time = player_commitments_index_status_time[BAS_position][2]
        sat_commitments = [e for e in commitments]
        sat_child_node = TreeNode(commitments=sat_commitments)
        sat_child_node.parent = node
        # print("sat_child_node_____ = ",sat_child_node.commitments)
        # todo :执行函数，bas_position位置的函数，把snap_shot_id赋值给sat_child_node.node_state
        # for key, value in function_map.items():
        #     execute_and_save_snapshot(key, value['caller'], value['caller_private_key'], *value['args'])
        sat_function_key = index_to_function_name[player_commitments_index_status_time[BAS_position][0]]
        sat_snap_shot_id = execute_and_save_snapshot(sat_function_key,function_map[sat_function_key]['caller'],function_map[sat_function_key]['caller_private_key'],*function_map[sat_function_key]['args'])
        if node.commitments == [3, 3, 5, 2, 2, 4]:
            print("________node.state = ",node.node_state)
        # 模拟执行成功，把当前区块的状态记录在节点上，生成一个sat状态的节点
        if sat_snap_shot_id != False:
            sat_child_node.commitments[player_commitments_index_status_time[BAS_position][0]] = CommitmentStatus.SAT.value
            sat_child_node.node_state = sat_snap_shot_id
            print("sat_child_node.state = ",sat_child_node.node_state)
            print("parent node id = ",node.node_state)
            sat_child_node.parent = node
            
            change_state(node=sat_child_node,player_commitments_index_status_time=player_commitments_index_status_time,BAS_position=BAS_position,bas_effect=bas_effect)
            if sat_child_node.commitments == [3, 3, 5, 3, 2, 4]:
                    print("______[3, 3, 5, 3, 2, 4]________")
                    print("parent node id = ",node.node_state)
                    print("sat_child_node.commitments = ",sat_child_node.node_state)
                    player1_leaf_node_balance =  get_payoff(address_map[reversed_map['player1']]) - init_balance['player1']
                    player2_leaf_node_balance =  get_payoff(address_map[reversed_map['player2']]) - init_balance['player2']
                    print("node = ",node.commitments,"player1_leaf_node_balance = ",player1_leaf_node_balance,"player2_leaf_node_balance = ",player2_leaf_node_balance)
            players = get_node_player(sat_child_node)
            players = list(players)
            
            
            if len(players) == 0 or len(players)>2:
                print("____len(players) == 0 or 2+____")
            else:
                sat_child_node.player = players[0]
                if len(players) == 2:
                    sat_child_node_other_player = TreeNode(commitments=sat_commitments)
                    sat_child_node_other_player.player = players[1]
                    sat_child_node_other_player.node_state = sat_snap_shot_id
                    sat_child_node_other_player.parent = node
                    player_child_node_list.append(sat_child_node_other_player)
                    
            player_child_node_list.append(sat_child_node)
        
        # 模拟执行失败，当前节点的区块状态继承父节点，生成一个vio状态的节点
        # else:
            print("___111___sat_child_node.node_state = ",sat_child_node.node_state)
            # todo :执行错误
            # sat_child_node.node_state = sat_child_node.parent.node_state
            must_executed = must_be_implemented(Commitments[player_commitments_index_status_time[BAS_position][0]].result)
            if not must_executed:
                vio_commitments = [e for e in commitments]
                vio_child_node = TreeNode(commitments=vio_commitments)
                vio_child_node.parent = node
                vio_child_node.commitments[player_commitments_index_status_time[BAS_position][0]] = CommitmentStatus.VIO.value
                vio_child_node.node_state = vio_child_node.parent.node_state
                
                if vio_child_node.commitments == [3, 3, 5, 5, 2, 4]:
                    print("______[3, 3, 5, 5, 2, 4]________")
                    print("parent node id = ",node.node_state)
                    print("vio_child_node.state = ",vio_child_node.node_state)
                    print("sat_child_node.state = ",sat_child_node.node_state)
                    
                    revert_to_snapshot(sat_child_node.node_state)
                    # revert_to_snapshot(sat_child_node.node_state)
                    revert_to_snapshot(vio_child_node.node_state)
                    player1_leaf_node_balance =  get_payoff(address_map[reversed_map['player1']]) - init_balance['player1']
                    player2_leaf_node_balance =  get_payoff(address_map[reversed_map['player2']]) - init_balance['player2']
                    print("node = ",vio_child_node.commitments,"player1_leaf_node_balance = ",player1_leaf_node_balance,"player2_leaf_node_balance = ",player2_leaf_node_balance)
                    
                change_state(node=vio_child_node,player_commitments_index_status_time=player_commitments_index_status_time,BAS_position=BAS_position,bas_effect=bas_effect)
                players = get_node_player(vio_child_node)
                players = list(players)
                if len(players) == 0 or len(players)>2:
                    print("____len(players) == 0 or 2+____")
                else:
                    vio_child_node.player = players[0]
                    if len(players) == 2:
                        vio_child_node_other_player = TreeNode(commitments=vio_commitments)
                        vio_child_node_other_player.player = players[1]
                        vio_child_node_other_player.node_state = vio_child_node.parent.node_state
                        vio_child_node_other_player.parent = node
                        player_child_node_list.append(vio_child_node_other_player)
                player_child_node_list.append(vio_child_node)
                
    return player_child_node_list

def change_parent(node,change_index,change_state):
    while node.parent is not None:
        node = node.parent
        # if get_state_change_flag(node.commitments,filter_condition.filter_prerequisits(Commitments[change_index].Prerequisites)):
            # if change_state == CommitmentStatus.SAT.value:
            #     node.commitments[change_index] = CommitmentStatus.BAS.value
            # else:
            #     node.commitments[change_index] = CommitmentStatus.EXP.value
        # else:
        #     break

def change_state(node,change_index):
    player=node.player
    parent=node.parent
    global time_global
    global Commitments
    global dependent_graph
    final_status_queue = deque()
    final_status_set = (CommitmentStatus.SAT.value,CommitmentStatus.EXP.value,CommitmentStatus.VIO.value)
    commitments = node.commitments
    
    
    cur_time = Commitments[change_index].time_vio
    # 由于当前承诺状态改变而影响的承诺加入队列
    for infected_commitment_pr_index in dependent_graph[change_index+1]:
        final_status_queue.append(infected_commitment_pr_index[1] - 1)
    
    
    while final_status_queue:
        cur_C_index = final_status_queue.popleft()
        # 队头节点已经到达最终态的不做处理
        if commitments[cur_C_index] in final_status_set:
            continue
        elif commitments[cur_C_index] == CommitmentStatus.ACT.value:
            flag = get_state_change_flag(commitments,filter_condition.filter_prerequisits(Commitments[cur_C_index].Prerequisites))
            # todo:前提条件不满足，变成过期态
            if flag == False:
                commitments[cur_C_index] = CommitmentStatus.EXP.value
                change_parent(node,cur_C_index,CommitmentStatus.EXP.value)
                cur_time = Commitments[cur_C_index].time
                for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                    final_status_queue.append(infected_commitment_pr_index[1] - 1)
            elif flag == None:
                # 前提条件可能被满足，不做处理
                pass
    
    # todo:扫一遍因为时间过期的承诺
    # for i in range(len(commitments)):
    #     if commitments[i] in final_status_set:
    #         continue
    #     if commitments[i] == CommitmentStatus.ACT.value and Commitments[i].time < cur_time:
    #         commitments[i] = CommitmentStatus.EXP.value
                    
                    

def get_child(node):
    # 初始化
    global time_global
    global dependent_graph
    global Commitments
    global index_to_function_name
    global function_map
    global obj_commitments
    
    player_child_node_list = list()
    commitments = node.commitments
    change_index = 0
    print("get_child_commitments = ",node.commitments)
    if node.commitments == [3, 3, 3, 3, 3, 1]:
        print("node.commitments == [3, 3, 3, 3, 3, 1]: ________get_child node.commitments = ",node.commitments)
    # 找到第一个时间最近且不是最终态的承诺下标
    for i in range(0,len(commitments)):
        if commitments[i] in (CommitmentStatus.SAT.value,CommitmentStatus.EXP.value,CommitmentStatus.VIO.value):
            continue
        elif commitments[i] == CommitmentStatus.ACT.value:
            change_index = i
            break
        else:
            raise Exception("get child cur index is bas")
    if node.commitments == [3, 3, 3, 3, 3, 1]:
        print("if node.commitments == [3, 3, 3, 3, 3, 1]: change_index = ",change_index)
    # 记录当前的balance，看当前承诺的前提是否全部满足
    prerequisits_is_true = get_state_change_flag(commitments,filter_condition.filter_prerequisits(Commitments[change_index].Prerequisites))
    player1_vio_node_balance =  get_payoff(address_map[reversed_map['player1']]) - init_balance['player1']
    player2_vio_node_balance =  get_payoff(address_map[reversed_map['player2']]) - init_balance['player2']
    if node.commitments == [3, 3, 3, 3, 3, 1]:
        print("if node.commitments == [3, 3, 3, 3, 3, 1]: prerequisits_is_true = ",prerequisits_is_true)
    if prerequisits_is_true:
        function_key = index_to_function_name[change_index]
        snap_shot_id = execute_and_save_snapshot(function_key,function_map[function_key]['caller'],function_map[function_key]['caller_private_key'],*function_map[function_key]['args'])
        if node.commitments == [3, 3, 3, 3, 3, 1]:
            print("if node.commitments == [3, 3, 3, 3, 3, 1]: snap_shot_id = ",snap_shot_id,"function_key = ",function_key)
        # 执行成功，生成两个节点sat和vio，sat的balance是执行成功的balance，vio的balance是执行之前的balance
        # 当前节点的所有承诺都判断一次显式依赖是否满足，如果不满足，则将当前节点的承诺状态改为exp
        # 回溯祖先节点，对应位置的承诺状态改为bas，直到显式依赖不满足
        if snap_shot_id != False:
        # if True:
            sat_commitments = [e for e in commitments]
            sat_child_node = TreeNode(commitments=sat_commitments)
            sat_child_node.parent = node
            sat_child_node.commitments[change_index] = CommitmentStatus.SAT.value
            sat_child_node.node_state = snap_shot_id
            sat_child_node.player = node.player
            change_parent(node=sat_child_node,change_index=change_index,change_state=CommitmentStatus.SAT.value)
            change_state(node=sat_child_node,change_index=change_index)
            players = get_node_player(sat_child_node)
            players = list(players)
            
            if len(players) == 0 or len(players)>2:
                print("____len(players) == 0 or 2+____")
            else:
                sat_child_node.player = players[0]
                if sat_child_node.player == 'leaf':
                    player1_sat_node_balance =  get_payoff(address_map[reversed_map['player1']]) - init_balance['player1']
                    player2_sat_node_balance =  get_payoff(address_map[reversed_map['player2']]) - init_balance['player2']
                    payoff = [player1_sat_node_balance,player2_sat_node_balance]
                    sat_child_node.payoff = payoff
                    
                if len(players) == 2:
                    sat_child_node_other_player = TreeNode(commitments=sat_commitments)
                    sat_child_node_other_player.player = players[1]
                    sat_child_node_other_player.node_state = snap_shot_id
                    sat_child_node_other_player.parent = node
                    player_child_node_list.append(sat_child_node_other_player)

            player_child_node_list.append(sat_child_node)
            
            # 不是must，生成vio节点
            must_executed = must_be_implemented(Commitments[change_index].result)
            if not must_executed:
                vio_commitments = [e for e in commitments]
                vio_child_node = TreeNode(commitments=vio_commitments)
                vio_child_node.parent = node
                vio_child_node.commitments[change_index] = CommitmentStatus.VIO.value
                vio_child_node.node_state = node.node_state
                vio_child_node.player = node.player
                
                change_state(node=vio_child_node,change_index=change_index)
                
                players = get_node_player(vio_child_node)
                players = list(players)
                if len(players) == 0 or len(players)>2:
                    print("____len(players) == 0 or 2+____")
                else:
                    vio_child_node.player = players[0]
                    if vio_child_node.player == 'leaf':
                        vio_child_node.payoff = [player1_vio_node_balance,player2_vio_node_balance]
                    if len(players) == 2:
                        vio_child_node_other_player = TreeNode(commitments=vio_commitments)
                        vio_child_node_other_player.player = players[1]
                        vio_child_node_other_player.node_state = vio_child_node.parent.node_state
                        vio_child_node_other_player.parent = node
                        player_child_node_list.append(vio_child_node_other_player)
                
                player_child_node_list.append(vio_child_node) 
    # 执行失败，原地修改当前节点的承诺状态为exp
        else:
            cur_commitment = [e for e in node.commitments]
            node.commitments[change_index] = CommitmentStatus.EXP.value
            change_parent(node=node,change_index=change_index,change_state=CommitmentStatus.EXP.value)
            players = get_node_player(node)
            players = list(players)
            node.player = players[0]
            if node.player == 'leaf':
                node.payoff = [player1_vio_node_balance,player2_vio_node_balance]
                cur_node = node.parent
                print("_______cur_node = ",cur_node.commitments,"all_chilren_has_payoff(cur_node) = ",all_chilren_has_payoff(cur_node))
                while cur_node and all_chilren_has_payoff(cur_node):
                    update_sub_tree_max_payoff(cur_node)
                    cur_node = cur_node.parent
            return []
            
    else:
        raise Exception("get child prerequisits is false","commitments = ",commitments)
    
    print("get_child end")
    for child in player_child_node_list:
        print("____child = ",child.commitments)
    return player_child_node_list
    
    
    


# 转换成第一个commitments类
def get_commitments(commitments_data):
    commitments_init = []
    for commitment_data in commitments_data:
        commitments_init.append(Commitment(*commitment_data))
    return commitments_init

# 判断所有孩子节点都有收益
def all_chilren_has_payoff(node):
    if not node.children:
        return False
    for child in node.children:
        if child.payoff == None:
            return False
    return True

def remove_non_children(node,max_payoff_index_list):
    children = node.children
    # eq_children = []
    cur_index = 0
    index = 0
    length = len(children)
    while index < length:
        value = children[cur_index]
        if index not in set(max_payoff_index_list):
            children.remove(value)
            # eq_children.append(value)
        else:
            cur_index += 1
        index += 1
    del children


#保留纳什均衡路径和目标节点路径
def update_tree(node):
    global obj_commitments
    cur_node = node
    if cur_node.commitments == [3,3,3,3,1,1]:
        print("____cur_node = [3,3,3,3,1,1]: all_chilren_has_payoff(cur_node) = ",all_chilren_has_payoff(cur_node))
        for child in cur_node.children:
            print("____[3,3,3,3,1,1] child = ",child.commitments,"payoff = ",child.payoff)
        
    while cur_node and all_chilren_has_payoff(cur_node):
        # if cur_node.commitments == [3,3,3,1,1,1]:
        #     print("____update_tree cur_node = [3,3,3,1,1,1] ",cur_node.commitments,"all_chilren_has_payoff = ",all_chilren_has_payoff(cur_node))
        #     for child in cur_node.children:
        #         print("____child = ",child.commitments,"payoff = ",child.payoff)
            
        update_sub_tree_max_payoff(cur_node)
        
        cur_node = cur_node.parent
        # print('update_tree cur_node   =',cur_node.commitments,"payoff = ",cur_node.payoff)




# 如果有多个孩子节点的收益相同，且是子树的纳什均衡，则全部保留，返回一个列表
def update_sub_tree_max_payoff(node):
    global obj_commitments
    if node.player == 'root':
        return
    children = node.children
    player = node.player
    max_index = 0
    sub_EQ = None
    max_payoff_index_list = list()
    if player == "player1":
        for i in range(0,len(children)):
            if children[i].payoff[0] >= children[max_index].payoff[0]:
                max_index = i 
                sub_EQ = children[max_index].payoff
    elif player == "player2":
        for i in range(0,len(children)):
            if children[i].payoff[1] >= children[max_index].payoff[1]:
                max_index = i 
                sub_EQ = children[max_index].payoff   
            
    node.children[max_index].payoff = sub_EQ
    
    for i in range(len(children)):
        if children[i].payoff == sub_EQ:
            max_payoff_index_list.append(i)
            children[i].on_EQ_trace = True 
            
        if children[i].commitments == obj_commitments or children[i].has_target:
            if not i in max_payoff_index_list:
                max_payoff_index_list.append(i)
            if children[i].commitments == obj_commitments:
                children[i].has_target = True
            node.has_target = True
    remove_non_children(node,max_payoff_index_list)
    # print("node = ",node.commitments,"payoff = ",node.payoff)
    node.payoff = sub_EQ




#保留收益大于0的节点
def update_positive_tree(node):
    cur_node = node
    while cur_node and all_chilren_has_payoff(cur_node):
        update_sub_tree_positive_payoff(cur_node)
        cur_node = cur_node.parent

# 保留payoff都大于0的节点
def update_sub_tree_positive_payoff(node):
    if node.player == 'root':
        return
    
    children = node.children
    positive_payoff_index_list = list()
    positive_payoff = []
    negative_payoff = []
    for i in range(0,len(children)):
        if children[i].payoff[0] > 0 and children[i].payoff[1] > 0:
            positive_payoff_index_list.append(i)
            positive_payoff = children[i].payoff
        else:
            negative_payoff = children[i].payoff
            
    remove_non_children(node,positive_payoff_index_list) 
    
    if positive_payoff:
        node.payoff = positive_payoff
    else:
        node.payoff = negative_payoff


def del_child(node):
    if all_chilren_has_payoff(node):
        max_payoff_children = update_sub_tree_max_payoff(node)
        for child in node.children:
            child.parent = None
        

# def postorder_traversal(root):
    
#     if not root:
#         return []

#     Node_Stack = [root]  # 用于保存节点
#     Result_Stack = []  # 用于保存遍历结果

#     while Node_Stack:
#         node = Node_Stack.pop()
#         Result_Stack.append(node)
#         for child in node.children:
#             Node_Stack.append(child)

#     while Result_Stack:
#         cur_node = Result_Stack.pop()
#         print("commmitments = ",cur_node.commitments,"payoff = ",cur_node.payoff,"cur_node.ID = ",cur_node.ID,"player = ",cur_node.player)
#         # 如果是根节点，没有player属性，无法判断孩子节点的max_payoff，所有孩子的path都append进根节点的path，然后返回
        
#     return root



# def print_all_paths(root):
#     if not root:
#         return

#     stack = [(root, [str((get_commitments_str(root.commitments), root.player, root.payoff, root.on_EQ_trace))])]

#     while stack:
#         node, path = stack.pop()

#         if not node.children:
#             print(' -> '.join(path))

#         for child in reversed(node.children):
#             stack.append((child, path + [str((get_commitments_str(child.commitments), child.player, child.payoff, child.on_EQ_trace))]))
            

def build_tree(Commitments,build_tree_method):
    global time_global
    global reversed_map
    global address_map
    global obj_commitments
    
    commitments = [e.status.value for e in Commitments]
    node_root = TreeNode(commitments=commitments)
    # 创建根节点的快照
    node_root.node_state = create_snapshot()
    
    node_root.init()
    # print("node_root.ID = ",node_root.ID,"commitments = ",node_root.commitments,"player = ",node_root.player)
    # print("init_nodes = ",init_nodes)
    stack = list()

    if not node_root.children:
        stack.append(node_root)
    else:
        for child in node_root.children:
            stack.append(child)
    
    while stack:
        node = stack.pop()
        if node.parent and node.node_state != node.parent.node_state:
            # node.node_state = create_snapshot()
            revert_to_snapshot(node.node_state)
        # print("node = ",node.commitments,"player = ",node.player)
        
        children = get_child(node)
        
        
        
        for child in children:
            print("node.child = ",child.commitments)
            node.add_child(child)
            if child.commitments == [3,3,3,5,2,1]:
                print("_________child.commitmeth = [3,3,3,5,2,1],child.player = ",child.player)
            if not child.player == 'leaf':
                stack.append(child)
            # elif child.player == 'leaf':
            #     pass
        if node.commitments == [3,3,5,3,2,4]:
            print("build tree__ ____cur_node = [3,3,5,3,2,4]: all_chilren_has_payoff(cur_node) = ",node.commitments,"node.player = ",node.player)
        
        if build_tree_method=='find_subEQ_with_obj':
            update_tree(node)
        elif build_tree_method=='get_all_positive_path':
            update_positive_tree(node)
        else:
            raise Exception("build_tree_method error")
        
        
    return node_root



# def find_EQ_trace(root):
#     root.on_EQ_trace = True
#     node_list = [root]
#     while node_list:
#         for node in node_list:
#             node_list.pop()
#             children = node.children
#             player = node.player
#             max_index = 0
#             if player == "player1":
#                 for i in range(0,len(children)):
#                     # print("children[i].payoff = ",children[i].payoff,"children[max_index].payoff[0] = ",children[max_index].payoff[0])
#                     if children[i].payoff[0] >= children[max_index].payoff[0]:
#                         max_index = i 
#                         # print("max_index = ",max_index)
#                         sub_EQ = children[max_index].payoff
#                         # print("sub_EQ = ",sub_EQ)
#                 # print("____sub_EQ = ",sub_EQ,"____")
#             elif player == "player2":
#                 for i in range(0,len(children)):
#                     if children[i].payoff[1] >= children[max_index].payoff[1]:
#                         max_index = i 
#                         sub_EQ = children[max_index].payoff
            
#             max_child_list = []
#             for i in range(len(children)):
#                 if children[i].payoff == sub_EQ:
#                     max_child_list.append(children[i])
                    
#             for child in max_child_list:
#                 child.on_EQ_trace = True
#                 node_list.append(child)
                
def check_commitments(Commitments,dependent_graph):
    for index in range(len(Commitments)):
        if Commitments[index].time > Commitments[index].time_vio:
            cur_id = index+1
            raise Exception(f"Commitment {cur_id}'s ready_time > complited_time")
        
    dependent_dict = {}
    for commitment_id,infected_tuples in dependent_graph.items():
        if not infected_tuples:
            continue
        for infected_tuple in infected_tuples:
            if not infected_tuple[1] in dependent_dict.keys():
                dependent_dict[infected_tuple[1]] = Commitments[commitment_id-1].time_vio
            else:
                if Commitments[commitment_id-1].time_vio > dependent_dict[infected_tuple[1]]:
                    dependent_dict[infected_tuple[1]] = Commitments[commitment_id-1].time_vio
    
    for commitment_id,time_vio in dependent_dict.items():
        if Commitments[commitment_id-1].time < time_vio:
            raise Exception(f"Commitment {commitment_id}'s time is not valid, time > {time_vio}")
    # print("check_commitments dependent_dict = ",dependent_dict)

    return True

def get_obj_commitments(sat_num,Commitments):
    obj_commitments = []
    final_payoff = [0,0]
    for i in range(sat_num):
        obj_commitments.append(3)
        if Commitments[i].initiators[0]=='player1':
            final_payoff[0] -= int(Commitments[i].Allpayoff[0])
            final_payoff[1] += int(Commitments[i].Allpayoff[1])
        elif Commitments[i].initiators[0]=='player2':
            final_payoff[1] -= int(Commitments[i].Allpayoff[1])
            final_payoff[0] += int(Commitments[i].Allpayoff[0])
            
    for i in range(len(Commitments) - sat_num):
        obj_commitments.append(4)
    if sat_num == 0:
        return [], [0,0]
    else:
        return obj_commitments,final_payoff


    
    
def parse_arguments():
    parser = argparse.ArgumentParser(description='Run the Flask app with optional file path argument.')
    parser.add_argument('-u', '--file_path', help='Path to the contract file to be processed.')
    parser.add_argument('-n', '--number', type=int, help='object status:the first n states are all sat,and the rest are all 4')
    parser.add_argument('-m', '--method', help='build tree method: get_all_positive_path or find_subEQ_with_obj')
    return parser.parse_args()

# 构造玩家映射关系
# 第一行的第一个玩家是player1，第二个玩家是player2
def extract_player_from_file(commitments_file_path):
    player_map = {}
    with open(commitments_file_path, 'r') as file:
        first_line = file.readline()
        parts = first_line.strip().split(';')
        player_map[parts[0]] = 'player1'
        player_map[parts[1]] = 'player2'
    return player_map


if __name__ == '__main__':
    
    args = parse_arguments()
    input_file = "/Users/lixin/subgameEQ/contract_dir/contract_solidity/commitments.txt"  # 输入文件
    output_file = "./output.txt"  # 输出文件

    file_path = args.file_path
    sat_number = args.number
    build_tree_method = args.method
    player_map = extract_player_from_file(input_file)
    reversed_map = dict(zip(player_map.values(), player_map.keys()))
    commitments_data = parse_commitment_file(file_path, player_map)
    init_balance = {}
    print("function map = ",function_map)
    # get_payoff()
    player1_address = address_map[reversed_map['player1']]
    player2_address = address_map[reversed_map['player2']]
    init_balance['player1'] = get_payoff(player1_address)
    init_balance['player2'] = get_payoff(player2_address)

    
    Commitments = get_commitments(commitments_data)
    dependent_graph = get_dependent_graph(Commitments)
    index_to_function_name = index_to_function_name(file_path)
    check_commitments(Commitments=Commitments,dependent_graph=dependent_graph)
    # obj_commitments,payoff = get_obj_commitments(sat_num=sat_number,Commitments=Commitments)
    
    obj_commitments = [3,3,3,3,3,5]
    root = build_tree(Commitments,build_tree_method)
    
    
    
    # print(root.commitments)
    #find_EQ_trace(root)
    #print_all_paths(root)


    def get_commitments_str(commitments):
        commitments_str = ""
        for commitment in commitments:
            commitments_str += str(commitment)
        return commitments_str


    # 打印树形结构
    for pre, fill, node in RenderTree(root):
        print("%s%s" % (pre, str((get_commitments_str(node.commitments), node.player, node.payoff, node.on_EQ_trace))))

    # print("obj_commitments = ",obj_commitments,"pay_off = ",payoff)


    # 定义一个函数来生成每个节点的标签
    #def node_label(node):
    #    node_attr = 'shape="rect"'
    #    if not node.on_EQ_trace:
    #        node_attr = node_attr + ',style="filled",fillcolor="lightyellow"'
    #    label = 'label="%s"' % f'{get_commitments_str(node.commitments)}\n{node.player} {node.payoff} {node.on_EQ_trace}'         
    #    return node_attr + ',' + label
    
    state_width = 15 #状态每一行的最大承诺数量
    def get_commitments_html(commitments):
        index = 1
        commitments_html = '<b>'
        for commitment in commitments:
            if commitment == 1:
                commitments_html += f'<font color="#5CB3FF">{commitment}</font>'
            elif commitment ==2:
                commitments_html += f'<font color="#48CCCD">{commitment}</font>'
            elif commitment ==3:
                commitments_html += f'<font color="#347235">{commitment}</font>'
            elif commitment ==4:
                commitments_html += f'<font color="#C68E17">{commitment}</font>'
            elif commitment ==5:
                commitments_html += f'<font color="#C34A2C">{commitment}</font>'
    
            if index%state_width == 0:
                commitments_html += '<br/>'
            index+=1
        commitments_html = commitments_html + '</b>'
        return commitments_html
    
    
    # 定义一个函数来设置节点的属性，包括带颜色的HTML标签
    def nodeattrfunc(node):
        global player_map
        global reversed_map
        reversed_map['leaf'] = 'leaf'
        node_attr = 'shape="box",color="gray"'
        if node.has_target:
            node_attr += 'style="rounded,filled",fillcolor="lightyellow"'
            if not node.on_EQ_trace:
                node_attr += 'color="red"'
        else:
            node_attr += 'style="rounded"'

        label = f'{get_commitments_html(node.commitments)}<br/>{reversed_map[node.player]}&nbsp;{node.payoff}'
        return node_attr + f'label=<{label}>'
    
    def get_action(node,child):
        commitments = node.commitments
        action = ''
        for i in range(0,len(commitments)):
            if commitments[i] == CommitmentStatus.BAS.value:
                if child.commitments[i] == CommitmentStatus.BAS.value:
                    continue
                elif child.commitments[i] == CommitmentStatus.SAT.value:
                    action = f'{i+1}:sat'
                elif child.commitments[i] == CommitmentStatus.VIO.value:
                    action = f'{i+1}:vio'
        return action

    # 定义一个函数来设置边的属性，例如颜色、样式和标签
    def edgeattrfunc(node,child):
        action = f'<i>{get_action(node,child)}</i>'
        return f'label=<{action}>'

    dotExporter = UniqueDotExporter(root, nodeattrfunc=nodeattrfunc, edgeattrfunc=edgeattrfunc)
    dotExporter.to_picture("tree.svg")