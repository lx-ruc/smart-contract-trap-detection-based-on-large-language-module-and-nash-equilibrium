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
        # self.finalpayoff = None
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
                self.children.append(node_child)
                
            self.commitments = [CommitmentStatus.ACT.value for i in range(Commitments_len)]
            # print("self.commitments = ",self.commitments)
        else:
            self.player = list(players)[0]
            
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
    # if commitments == [3, 3, 3, 5, 4, 4, 4, 1, 3]:
    #     print("prerequisits_is_OK_index_time_list = ",prerequisits_is_OK_index_time_list)
            
    if not prerequisits_is_OK_index_time_list:
        players.add("leaf")
        get_leaf_payoff(node)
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
    # for time_list in time_dict.values():
    #     if len(time_list) > 1:
    #         filtered_list.append(time_list)
    # filtered_list = [time_list for time_list in time_dict.values() if len(time_list) > 1]
    # print("filtered_list_get_node_player______ = ",filtered_list)
    # print("filtered_list = ",filtered_list)
    # 如果没有具有相同第二个元素的元组，则保留第二个元素最小的元组
    
    if not filtered_list:
        min_time = min(prerequisits_is_OK_index_time_list, key=lambda x: x[1])[1]
        for index, time in prerequisits_is_OK_index_time_list:
            if time == min_time:
                filtered_list.append((index, time))
        
        
    # print("____filtered_list1 = ",filtered_list)
    # filtered_list = filtered_list[0]
    # print("____filtered_list = ",filtered_list)
    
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


# 输入一个节点，返回这个节点的最终状态
# 判断时间变化会不会引起非当前玩家的承诺过期，如果会，则返回None
# 遇到承诺的状态为BAS的就要返回，不能继续对队列中的其他承诺做处理，因为在这个节点需要生成分支
# 这个函数确定当前时间后就不会继续更新
def change_state(node,player_commitments_index_status_time,BAS_position,bas_effect):
    commitments=node.commitments
    # if commitments == [3, 3, 3, 3, 5, 1, 1, 1, 1]: 
    #     print("commitments = ",commitments)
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
            if not Commitments[cur_C_index].Prerequisites:
                # commitments[cur_C_index].p = True
                commitments[cur_C_index] = CommitmentStatus.BAS.value
                flag = get_state_change_flag(commitments,Commitments[cur_C_index].result_Prerequisites)
                # flag == True 前提条件全部满足
                # flag == False 前提条件不被满足
                # flag == None 前提条件有可能被满足
                if flag == True and Commitments[cur_C_index].result=='null':
                    # commitments[cur_C_index].r = True
                    commitments[cur_C_index] = CommitmentStatus.SAT.value
                    for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                        final_status_queue.append(infected_commitment_pr_index[1] - 1)
                elif flag == False and Commitments[cur_C_index].result=='null':
                    # 结果有一个不被满足，状态变成VIO，更新当前时间
                    # commitments[cur_C_index].r = False
                    commitments[cur_C_index] = CommitmentStatus.VIO.value
                    for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                        final_status_queue.append(infected_commitment_pr_index[1] - 1)
                elif flag == None:
                    pass
                continue
            
            flag = get_state_change_flag(commitments,Commitments[cur_C_index].Prerequisites)
            # if commitments == [3, 3, 3, 5, 4, 4, 4, 1, 2]: 
            #     print("commitments = ",commitments,"flag =",flag )
            # 前提条件全部满足，变成就绪态
            if flag == True:
                # commitments[cur_C_index].p = True
                commitments[cur_C_index] = CommitmentStatus.BAS.value
                # 判断能不能直接到达最终态，并考虑把受到影响的承诺加入队列
                # if Commitments[cur_C_index].result_Prerequisites == None and Commitments[cur_C_index].result=='null':
                if get_state_change_flag(commitments,Commitments[cur_C_index].result_Prerequisites) and Commitments[cur_C_index].result=='null':
                    commitments[cur_C_index] = CommitmentStatus.SAT.value
                    for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                        final_status_queue.append(infected_commitment_pr_index[1] - 1)
                    continue
            elif flag == False:
                # 前提条件有一个不满足，变成过期态
                # commitments[cur_C_index].p = False
                commitments[cur_C_index] = CommitmentStatus.EXP.value
                for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                    final_status_queue.append(infected_commitment_pr_index[1] - 1)
            elif flag == None:
                # 前提条件可能被满足，不做处理
                pass
            
        # 前提条件全部满足，变成SAT态
        # 结果事件中有真实动作的不能在这里改变，这个函数只判断前提条件是否被满足/可能被满足
        # 结果事件中有真实动作的会在get_child函数中生成 SAT和VIO节点
        elif commitments[cur_C_index] == CommitmentStatus.BAS.value and Commitments[cur_C_index].result == 'null':
            # 如果r中仅有承诺依赖时可以直接变成SAT，否则会分裂成两个节点，这里不能改变，要加一个条件：真实动作为空
            if get_state_change_flag(commitments,Commitments[cur_C_index].result_Prerequisites) and Commitments[cur_C_index].result == 'null':
                commitments[cur_C_index] = CommitmentStatus.SAT.value
                # commitments[cur_C_index].r = True
                for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                    final_status_queue.append(infected_commitment_pr_index[1] - 1)
                continue
            
            flag = get_state_change_flag(Commitments,commitments[cur_C_index].result_Prerequisites)
            
            # 结果依赖全都被满足，状态变成SAT，更新当前时间
            if flag==True and Commitments[cur_C_index].result=='null':
                commitments[cur_C_index] = CommitmentStatus.SAT.value
                for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                    final_status_queue.append(infected_commitvaluement_pr_index[1] - 1)
                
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
    for i in range(len(commitments)):
        if commitments[i] in final_status_set:
            continue
        elif commitments[i] == CommitmentStatus.ACT.value:
            if not Commitments[i].Prerequisites:
                # commitments[i].p = True
                commitments[i] = CommitmentStatus.BAS.value
                continue
            get_state_change_flag_start_time = time_global.time()
            flag = get_state_change_flag(commitments,Commitments[i].Prerequisites)
            get_state_change_flag_end_time = time_global.time()
            if flag == True:
                commitments[i].p = True
                commitments[i] = CommitmentStatus.BAS.value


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
    
    global Commitments
    Commitments_len = len(Commitments)
    payoff = [0,0]
    for i in range(Commitments_len):
        if node.commitments[i] == CommitmentStatus.SAT.value:
            if Commitments[i].initiators[0] == 'player1':
                payoff[0] -= int(Commitments[i].Allpayoff[0])
                payoff[1] += int(Commitments[i].Allpayoff[1])
            elif Commitments[i].initiators[0] == 'player2':
                payoff[1] -= int(Commitments[i].Allpayoff[1])
                payoff[0] += int(Commitments[i].Allpayoff[0])
    node.payoff = payoff
    
# 返回当前节点玩家的孩子节点
# 当前节点只能有一个玩家做动作
# 只有结果事件中有真实动作的才会分裂成多个节点，否则直接改变至最终状态
# 对于时间相同的承诺，如果是同一个玩家做动作，可以一次性把当前玩家的动作完成，否则只能分时处理
# def get_child(commitments,player):
def get_child(node):
    #print("parent node commitments = ",node.commitments,"node.player = ",node.player,"id = ",node.ID)
    global time_global
    init_start_time = time_global.time()
    # 初始化
    global dependent_graph
    global Commitments
    commitments = node.commitments
    player = node.player
    # print("player = ",player)
    player_child_node_list = list()
    player_commitments_index_status_time = list()
    BAS_position = 0
    bas_effect = False
    result_dependent_is_sat = False
    init_end_time = time_global.time()
    # 按时间排序生成当前玩家承诺的有序列表
    sort_start_time = time_global.time()
    # 检查当前玩家能否做动作，如果不能做动作，则直接返回空列表
    
    for i in range(len(commitments)):
        if commitments[i] in (CommitmentStatus.SAT.value,CommitmentStatus.EXP.value,CommitmentStatus.VIO.value):
            # print("continue","i = ",i)
            continue
        if Commitments[i].initiators[0] == player and commitments[i] == CommitmentStatus.ACT.value:
            player_commitments_index_status_time.append((i,commitments[i],Commitments[i].time))
        elif Commitments[i].initiators[0] == player and commitments[i] == CommitmentStatus.BAS.value:
            player_commitments_index_status_time.append((i,commitments[i],Commitments[i].time_vio))
            
    player_commitments_index_status_time = sorted(player_commitments_index_status_time,key=lambda x:x[2])
    
    # 判断当前玩家是否存在就绪态承诺，如果存在，则生成两个节点：sat和vio，如果不存在，则生成一个节点exp
    has_bas_status = False
    # print("player_commitments_index_status_time=",player_commitments_index_status_time)
    for index,status,time in player_commitments_index_status_time:
        if commitments[index] == CommitmentStatus.BAS.value:
            has_bas_status = True
            flag = True
            # 结果事件不为空时 表明有真实动作 此时bas_effect = True 否则直接原地修改状态
            if Commitments[index].result != 'null':
                if Commitments[index].result_Prerequisites == None:
                    bas_effect = True
                    break
                get_state_change_flag_start_time = time_global.time()
                flag = get_state_change_flag(commitments,Commitments[index].result_Prerequisites)
                get_state_change_flag_end_time = time_global.time()
                if flag:
                    bas_effect = True
                    # print("____bas_effect")
                    break
        BAS_position += 1
    # print("BAS_position = ",BAS_position)
    # 只要有BAS状态而且result中有真实动作，就要生成两个节点，这里少一个判断逻辑
    # change_state函数可能会返回none，代表当前节点没有孩子节点，因为它做动作会导致时间小于当前时间的另一个玩家的承诺过期
    # build_tree中，如果一个节点没有孩子节点而且没有到达最终态，则这个节点不应该存在
    create_and_change_state_start_time = time_global.time()
    # cur_player_action_time = player_commitments_index_status_time[BAS_position][2]
    # has_action_flag = cur_player_has_actions(node,player,cur_player_action_time)
    
    if bas_effect:
        cur_time = player_commitments_index_status_time[BAS_position][2]
        # print("cur_time = ",cur_time)
        sat_child_node_start_time = time_global.time()
        sat_commitments = [e for e in commitments]
        sat_child_node = TreeNode(commitments=sat_commitments)
        sat_child_node.commitments[player_commitments_index_status_time[BAS_position][0]] = CommitmentStatus.SAT.value
        change_state(node=sat_child_node,player_commitments_index_status_time=player_commitments_index_status_time,BAS_position=BAS_position,bas_effect=bas_effect)
        #print("sat_child_node.commitments = ",sat_child_node.commitments)
        players = get_node_player(sat_child_node)
        players = list(players)
        if len(players) == 0 or len(players)>2:
            print("____len(players) == 0 or 2+____")
        else:
            sat_child_node.player = players[0]
            if len(players) == 2:
                sat_child_node_other_player = TreeNode(commitments=sat_commitments)
                sat_child_node_other_player.player = players[1]
                player_child_node_list.append(sat_child_node_other_player)
                
        #print("sat players = ",players)
        player_child_node_list.append(sat_child_node)
        
        must_executed = must_be_implemented(Commitments[player_commitments_index_status_time[BAS_position][0]].result)
        if not must_executed:
            vio_child_node_start_time = time_global.time()
            vio_commitments = [e for e in commitments]
            vio_child_node = TreeNode(commitments=vio_commitments)
            vio_child_node.commitments[player_commitments_index_status_time[BAS_position][0]] = CommitmentStatus.VIO.value
            vio_child_node_end_time = time_global.time()
            vio_change_state_start_time = time_global.time()
            change_state(node=vio_child_node,player_commitments_index_status_time=player_commitments_index_status_time,BAS_position=BAS_position,bas_effect=bas_effect)
            
            vio_change_state_end_time = time_global.time()
            players = get_node_player(vio_child_node)
            players = list(players)
            if len(players) == 0 or len(players)>2:
                print("____len(players) == 0 or 2+____")
            else:
                vio_child_node.player = players[0]
                if len(players) == 2:
                    vio_child_node_other_player = TreeNode(commitments=vio_commitments)
                    vio_child_node_other_player.player = players[1]
                    player_child_node_list.append(vio_child_node_other_player)
                    
            #print("vio_child_node.commitments = ",vio_child_node.commitments)
            #print("vio players = ",players)
            player_child_node_list.append(vio_child_node)
            
    create_and_change_state_end_time = time_global.time()
    # for child in player_child_node_list:
    #     print("get_child,child.commitments = ",child.commitments)
    # print("_______get_child_end_____")
    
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


def update_tree(node,obj_commitments):
    cur_node = node
    while cur_node and all_chilren_has_payoff(cur_node):
        update_sub_tree_max_payoff(cur_node,obj_commitments)
        cur_node = cur_node.parent


# 如果有多个孩子节点的收益相同，且是子树的纳什均衡，则全部保留，返回一个列表
def update_sub_tree_max_payoff(node,obj_commitments):
    if node.player == 'root':
        return
    children = node.children
    player = node.player
    max_index = 0
    sub_EQ = None
    max_payoff_index_list = list()
    # print("______node.player = ",node.player,"len(children) = ",len(children))
    if player == "player1":
        for i in range(0,len(children)):
            # print("children[i].payoff = ",children[i].payoff,"children[max_index].payoff[0] = ",children[max_index].payoff[0])
            if children[i].payoff[0] >= children[max_index].payoff[0]:
                max_index = i 
                # print("max_index = ",max_index)
                sub_EQ = children[max_index].payoff
                # print("sub_EQ = ",sub_EQ)
        # print("____sub_EQ = ",sub_EQ,"____")
    elif player == "player2":
        for i in range(0,len(children)):
            if children[i].payoff[1] >= children[max_index].payoff[1]:
                max_index = i 
                sub_EQ = children[max_index].payoff
    
            
    node.children[max_index].payoff = sub_EQ
    
    for i in range(len(children)):
        if children[i].commitments == obj_commitments or children[i].has_target:
            max_payoff_index_list.append(i)
            node.has_target = True
        elif children[i].payoff == sub_EQ:
            max_payoff_index_list.append(i)
            # children[i].on_EQ_trace = True
    
    remove_non_children(node,max_payoff_index_list)
    #print("______max_payoff_index_list = ",max_payoff_index_list)
    node.payoff = sub_EQ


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

def get_commitments_str(commitments):
    commitments_str = ""
    for commitment in commitments:
        commitments_str += str(commitment)
    return commitments_str

def print_all_paths(root):
    if not root:
        return

    stack = [(root, [str((get_commitments_str(root.commitments), root.player, root.payoff, root.on_EQ_trace))])]

    while stack:
        node, path = stack.pop()

        if not node.children:
            print(' -> '.join(path))

        for child in reversed(node.children):
            stack.append((child, path + [str((get_commitments_str(child.commitments), child.player, child.payoff, child.on_EQ_trace))]))
            

def build_tree(Commitments,obj_commitments):
    global time_global
    commitments = [e.status.value for e in Commitments]
    # print("commitments = ",commitments)
    node_root = TreeNode(commitments=commitments)
    node_root.init()
    print("node_root.ID = ",node_root.ID,"commitments = ",node_root.commitments,"player = ",node_root.player)
    
    # print("init_nodes = ",init_nodes)
    stack = list()

    if not node_root.children:
        stack.append(node_root)
    else:
        for child in node_root.children:
            stack.append(child)
    
    while stack:
        # for stack_node in stack:
        #     print("stack node.id = ",stack_node.ID)
        node = stack.pop()
        
        #print("node.commitments = ",node.commitments,"node.payoff = ",node.payoff)
        children = get_child(node)
        for child in children:
            node.add_child(child)
            if not child.player == 'leaf':
                stack.append(child)
                child.parent = node   
            # if child.commitments ==[3, 3,3,3,3,3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 4, 3, 4, 3, 4,4,4]:
            #         print("node_commitment _________________")
                
        update_tree(node,obj_commitments) 
        # if all_chilren_has_payoff(node):
        #     update_sub_tree_max_payoff(node)
        #print("______________")
        # print("stack node.player = ",node.player,"node.id = ",node.ID,"children = ",node.children)
        # print(node.commitments)
        # for child in node.children:
        #     stack.append(child)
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
                
    
        
    
def parse_arguments():
    parser = argparse.ArgumentParser(description='Run the Flask app with optional file path argument.')
    parser.add_argument('-u', '--file_path', help='Path to the file to be processed.')
    return parser.parse_args()


@app.route('/')
def render_tree_page():
    return render_template('index_new.html')

@app.route('/get_tree_data', methods=['GET'])
def get_tree_data():
    global Commitments
    tree_root = build_tree(Commitments=Commitments,obj_commitments=[])
    tree_data = json.dumps({'tree_data': convert_tree_to_dict(tree_root)})
    print("tree_data = ",tree_data)    
    return tree_data

def convert_tree_to_dict(node):
    node_data = {
        'name': f"{node.commitments}",  # Use a relevant attribute as the name
        'data': node.commitments,
        'children': [convert_tree_to_dict(child) for child in node.children],
        'player' : f"{node.player}",
        'depth' : depth,
        'width' : width,
        'total_node_num' : total_node_num,
        'payoff': f"{node.payoff}"
    }
    return node_data

if __name__ == '__main__':
    args = parse_arguments()
    file_path = args.file_path
    commitments_data = parse_commitment_file(file_path)
    Commitments = get_commitments(commitments_data)
    #print("Commitments.Allpayoff = ",Commitments[0].Allpayoff)
    dependent_graph = get_dependent_graph(Commitments)
    # obj_commitments =[3, 3,3,3,3,3, 3,3, 3, 3, 3, 3, 3, 3, 3, 3, 4, 3, 4, 3, 4,4,4]
    # obj_commitments = [3, 3, 3, 3, 3, 3, 3, 3, 4, 4]
    obj_commitments =[]
    
    root = build_tree(Commitments,obj_commitments)
    depth,width,total_node_num = tree_properties(root)
    # find_EQ_trace(root)
    print_all_paths(root)
    print("len = ",len(obj_commitments))
    
    app.run(host='127.0.0.1', port=5000,debug=False)
    
#    postorder_traversal(root)


# for commitment in commitments:
#     # print(commitment.status.value,commitment.initiators,commitment.receivers)
#     print("id=",commitment.commitment_id,"commitments.payoff = ",commitment.Allpayoff,"commitments.status = ",commitment.status,"commitments.player =",commitment.initiators[0],"commitment.Prerequisites = ",commitment.Prerequisites,"commitments.result = ",commitment.result,"commitments.p =",commitment.p,"commitments.r = ",commitment.r)
#     print("commitments.payoff = ",commitment.Allpayoff)
