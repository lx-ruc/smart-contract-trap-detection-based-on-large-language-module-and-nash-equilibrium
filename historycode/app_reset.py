from enum import Enum
from collections import deque
import copy
from flask import Flask, render_template, jsonify,json,request
# from flask_sqlalchemy import SQLAlchemy
import json
import sys
import argparse

app = Flask(__name__)

global_time = 10

class CommitmentStatus(Enum):
    ACT = 1
    BAS = 2
    SAT = 3
    EXP = 4
    VIO = 5


# 博弈树节点信息：承诺：commitment，孩子节点列表：children，父节点：parent
class TreeNode:
    _id_counter = 0  # Class-level variable to keep track of IDs
    def __init__(self, commitments, parent=None):
        self.ID = TreeNode._id_counter  # Assign a unique ID to each node
        TreeNode._id_counter += 1  # Increment the ID counter
        self.commitments = commitments
        self.children = []
        self.parent = parent
        self.player = "root"
        self.payoff = None
        self.sub_game_path = []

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


        commitments_cp = copy.deepcopy(self.commitments)
        for i in range(len(commitments_cp)):
            if commitments_cp[i].Prerequisites == None:
                commitments_cp[i].status = CommitmentStatus.BAS
        for player in players:
            for i in range(len(self.commitments)):
                if commitments[i].initiators[0] == player:
                    flag = True
                    or_flag = False
                    and_opration = False
                    if commitments[i].Prerequisites == None:
                        child_node = TreeNode(commitments=copy.deepcopy(commitments_cp),parent=self)
                        child_node.player = player
                        self.children.append(child_node)
                        break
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
                        child_node = TreeNode(commitments=copy.deepcopy(commitments_cp),parent=self)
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
    
    def __hash__(self):
        # Using the hash of commitment tuples and other attributes
        commitments_hash = hash(tuple(
            frozenset((
                commitment.commitment_id,
                commitment.status,
                tuple(commitment.initiators[0]),
                tuple(commitment.receivers[0]),
                tuple(sorted(commitment.Prerequisites.items() if commitment.Prerequisites else [])),
                commitment.time,
                tuple(commitment.Allpayoff) if commitment.Allpayoff else None
            ))
            for commitment in self.commitments
        ))

        return hash((commitments_hash, self.parent, self.player))
    
    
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
            print("values = ",values)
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
    global global_time
    def __init__(self, commitment_id, initiators, receivers, Prerequisites, result, time,payoff = None):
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
        
        print("pre result = ",result,"Prerequisites = ",Prerequisites)
        result_dependent = result[1]
        result = result[0]
        self.result = result
        if result == '':
            self.result = None
        print("result = ",result," result_dependent = ",result_dependent)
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
        if self.time < global_time:
            self.tc = True
        else:
            self.tc = False
        if Prerequisites == '':
            self.status = CommitmentStatus.BAS
            self.p = True
        else:
            self.status = CommitmentStatus.ACT
            self.p = False
        # 用字典存合约之间的依赖关系
        if Prerequisites == '':
            self.Prerequisites = None
        else:
            self.Prerequisites = Prerequisites
        print("self.Prerequisites = ",self.Prerequisites)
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


def get_commitments(commitments_data):
    commitments_init = []
    for commitment_data in commitments_data:
        print("commitment_data = ",commitment_data)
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


# 一定执行的动作，由must()包裹
def must_be_implemented(input_str):
    pattern = r'must\((.*?)\)'
    match = re.search(pattern, input_str)
    return match is not None

# 输入依赖，返回是否被满足
def get_state_change_flag(commitments,Prerequisites):
    print()
    print("____get_state_change_flag_START____")
    print("Prerequisites = ",Prerequisites)
    if not Prerequisites:
        return True
    Prerequisites_list = list()
    or_list = Prerequisites.split(" or ")
    print("or_list = ",or_list)
    # and_list 中存的是当前条件的 id:state
    and_list = list()
    final_flag = False
    not_final = False
    final_status_set = (CommitmentStatus.SAT,CommitmentStatus.EXP,CommitmentStatus.VIO)
    for and_str in or_list:
        temp_dict = dict()
        print("and_str = ",and_str)
        and_element_list = and_str.split(" and ")
        print("and_element_list = ",and_element_list)
        and_flag = True
        for and_element in and_element_list:
            and_element = and_element.split(":")
            temp_dict[int(and_element[0])] = and_element[1]
        print("temp_dict = ",temp_dict)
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
        print("and_flag = ",and_flag,"not_final = ",not_final)
        if and_flag and not_final:
            return None
        if and_flag:
            return True
        final_flag = final_flag or and_flag
    print("____get_state_change_flag_END____")
    print()
    return final_flag


# 输入一个节点，返回它的最终状态
def change_state(node,player_commitments_index_status_time,BAS_position,bas_effect):
    print()
    print("----change_state_start----")
    print("player_commitments_index_status_time = ",player_commitments_index_status_time)
    commitments = node.commitments
    player = node.player
    final_status_queue = deque()
    final_status_set = (CommitmentStatus.SAT,CommitmentStatus.EXP,CommitmentStatus.VIO)
    # 如果有结果可以直接改变的承诺，优先改变这些承诺，再做后续判断
    for i in range(len(commitments)):
        if commitments[i].result_Prerequisites == None and commitments[i].result == 'null':
            final_status_queue.append(i)
            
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
            
        print("False final_status_queue = ",final_status_queue,"dependent_graph[player_commitments_index_status_time[0][0]+1] = ",dependent_graph[player_commitments_index_status_time[0][0]+1])
    print("final_status_queue = ",final_status_queue)
    while final_status_queue:
        cur_C_index = final_status_queue.popleft()
        # 队头节点已经到达最终态的不做处理
        if commitments[cur_C_index].status in final_status_set:
            continue
        elif commitments[cur_C_index].status == CommitmentStatus.ACT:
            flag = get_state_change_flag(commitments,commitments[cur_C_index].Prerequisites)
            if flag == True:
                commitments[cur_C_index].p = True
                commitments[cur_C_index].status = CommitmentStatus.BAS
                if commitments[cur_C_index].result == 'null':
                    result_flag = get_state_change_flag(commitments,commitments[cur_C_index].result_Prerequisites)
                    if result_flag == True:
                        commitments[cur_C_index].r = True
                        commitments[cur_C_index].status = CommitmentStatus.SAT
                        for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                            final_status_queue.append(infected_commitment_pr_index[1] - 1)
                    elif result_flag == False:
                        commitments[cur_C_index].r = False
                        commitments[cur_C_index].status = CommitmentStatus.VIO
                        for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                            final_status_queue.append(infected_commitment_pr_index[1] - 1)
                    elif result_flag == None:
                        pass
                    continue
        elif commitments[cur_C_index].status == CommitmentStatus.BAS and commitments[cur_C_index].result == 'null':
            result_flag = get_state_change_flag(commitments,commitments[cur_C_index].result_Prerequisites)
            if result_flag == True:
                commitments[cur_C_index].r = True
                commitments[cur_C_index].status = CommitmentStatus.SAT
                for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                    final_status_queue.append(infected_commitment_pr_index[1] - 1)
            elif result_flag == False:
                commitments[cur_C_index].r = False
                commitments[cur_C_index].status = CommitmentStatus.VIO
                for infected_commitment_pr_index in dependent_graph[cur_C_index + 1]:
                    final_status_queue.append(infected_commitment_pr_index[1] - 1)
            elif result_flag == None:
                pass
            print("commitments.status = ",[e.status.value for e in commitments])
            print("commitments[cur_C_index].status == CommitmentStatus.BAS cur_C_index = ",cur_C_index,"commitments[cur_C_index].result = ",commitments[cur_C_index].result,"commitments[cur_C_index].result_Prerequisites = ",commitments[cur_C_index].result_Prerequisites)
    new_node = TreeNode(commitments=copy.deepcopy(commitments),parent=node.parent)
    new_node.player = player
    print("node commitments = ",[e.status.value for e in new_node.commitments],"player = ",new_node.player)
    print("----change_state_end----")
    print()
    return new_node
    

# 返回当前节点玩家的孩子节点
# 当前节点只能有一个玩家做动作
# 只有结果事件中有真实动作的才会分裂成多个节点，否则直接改变至最终状态
def get_child(node):
    # 初始化
    global dependent_graph
    player_child_node_list = list()
    player_commitments_index_status_time = list()
    player = node.player
    commitments = node.commitments
    BAS_position = 0
    bas_effect = False
    result_dependent_is_sat = False
    print()
    print(f"----get_child----start----commitments = {[e.status.value for e in node.commitments]},player = {node.player}")
    # 按时间排序生成当前玩家承诺的有序列表
    for i in range(len(commitments)):
        if commitments[i].status in (CommitmentStatus.SAT,CommitmentStatus.EXP,CommitmentStatus.VIO):
            continue
        if commitments[i].initiators[0] == player and commitments[i].status == CommitmentStatus.ACT:
            player_commitments_index_status_time.append((i,commitments[i].status,commitments[i].time))
        elif commitments[i].initiators[0] == player and commitments[i].status == CommitmentStatus.BAS:
            player_commitments_index_status_time.append((i,commitments[i].status,commitments[i].time_vio))
    player_commitments_index_status_time = sorted(player_commitments_index_status_time,key=lambda x:x[2])
    print("player_commitments_index_status_time = ",player_commitments_index_status_time)
    # 判断当前玩家是否存在就绪态承诺，如果存在，则生成两个节点：sat和vio，如果不存在，则生成一个节点exp
    print(f"commitments[player_commitments_index_status_time[0][0]].result = {commitments[player_commitments_index_status_time[0][0]].result}")
    has_bas_status = False
    for index,status,time in player_commitments_index_status_time:
        print(f"____index = {index},status = {status.value},time = {time},commitments[index].status = {commitments[index].status},commitments[index].result = {commitments[index].result}____")
        if commitments[index].status == CommitmentStatus.BAS:
            has_bas_status = True
            flag = True
            # 结果事件不为空时 表明有真实动作 此时bas_effect = True 否则直接原地修改状态
            if commitments[index].result != 'null':
                if commitments[index].result_Prerequisites == None:
                    bas_effect = True
                    break
                for key,value in commitments[index].result_Prerequisites.items():
                    if key == 0:
                        continue
                    print("index = ",index,"commitments[index].result_Prerequisites.items() = ",commitments[index].result_Prerequisites.items())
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
                    bas_effect = True
                    break
        BAS_position += 1
    print("BAS_position = ",BAS_position,"bas_effect = ",bas_effect,"has_bas_status = ",has_bas_status)
    # 只要有BAS状态而且result中有真实动作，就要生成两个节点，这里少一个判断逻辑
    if bas_effect:
        print("____bas_effect = True____")
        sat_child_node = TreeNode(commitments=commitments)
        sat_child_node.commitments[player_commitments_index_status_time[BAS_position][0]].status = CommitmentStatus.SAT
        print("sat_child_node before change state = ",[e.status.value for e in sat_child_node.commitments])
        sat_child_node = change_state(node=copy.deepcopy(sat_child_node),player_commitments_index_status_time=player_commitments_index_status_time,BAS_position=BAS_position,bas_effect=bas_effect)
        print("sat_child_node after change state = ",[e.status.value for e in sat_child_node.commitments])
        player_child_node_list.append(sat_child_node)
        # 这里的commitment加一个tag，如果tag成立就跳过生成vio节点，result_Prerequisites[key]==0时代表一定执行成功
        must_executed = False
        if commitments[player_commitments_index_status_time[BAS_position][0]].result_Prerequisites:
            for key,value in commitments[player_commitments_index_status_time[BAS_position][0]].result_Prerequisites.items():
                if key == 0 and value == 'sat':
                    must_executed = True
        if not must_executed:
            print("must_executed = ",must_executed)
            vio_child_node = TreeNode(commitments=commitments)
            vio_child_node.commitments[player_commitments_index_status_time[BAS_position][0]].status = CommitmentStatus.VIO
            print("vio_child_node before change state = ",[e.status.value for e in vio_child_node.commitments])
            vio_child_node = change_state(node=vio_child_node,player_commitments_index_status_time=player_commitments_index_status_time,BAS_position=BAS_position,bas_effect=bas_effect)
            print("vio_child_node after change state = ",[e.status.value for e in vio_child_node.commitments])
            player_child_node_list.append(vio_child_node)
    else:
        # 当前玩家没有bas状态的承诺，只能使某个承诺过期
        if not has_bas_status:
            exp_child_node = change_state(node=node,player_commitments_index_status_time=player_commitments_index_status_time,BAS_position=BAS_position,bas_effect=bas_effect)
            player_child_node_list.append(exp_child_node)
        # 当前玩家有bas状态的承诺，但是没有真实事件，不应该分裂成两个节点，直接原地修改状态
        # 原地修改后的节点承诺中如果还有玩家可以做动作，则变更节点的玩家归属，并判断是否分裂
        else:
            print("----get_child_end return none----")
            return None
    print("----get_child_end----")
    print()
    for node in player_child_node_list:
        print("get child return player_child_node = ",[e.status.value for e in node.commitments])
    print("get child return")
    return player_child_node_list


# 判断是否为最终状态，如果是则返回收益payoff
def is_final(commitments):
    flag = True
    position = -1
    for i in range(len(commitments)):
        flag = flag and commitments[i].status in (CommitmentStatus.EXP,CommitmentStatus.VIO,CommitmentStatus.SAT)
        if commitments[i].status == CommitmentStatus.SAT:
            if commitments[i].initiators[0] == "player1":
                commitments[i].finalpayoff = [-1*int(commitments[i].Allpayoff[0]),1*int(commitments[i].Allpayoff[1])]
            else:
                commitments[i].finalpayoff = [1*int(commitments[i].Allpayoff[0]),-1*int(commitments[i].Allpayoff[1])]
            print("i = ",i,"commitments[i].finalpayoff = ",commitments[i].finalpayoff)
        elif commitments[i].status == CommitmentStatus.EXP:
            commitments[i].finalpayoff = [0,0]
        elif commitments[i].status == CommitmentStatus.VIO:
            commitments[i].finalpayoff = [0,0]
    for i in range(len(commitments)):
        if commitments[i].status not in (CommitmentStatus.EXP,CommitmentStatus.VIO,CommitmentStatus.SAT):
            position = i -1
            break
    if flag:
        return True,commitments,position
    else:
        return False,commitments,position


def player_has_actions(commitments,player):
    # print("____player_has_actions____START")
    # print("player_has_actions commitments[i].status = ",[e.status.value for e in commitments],"player = ",player)
    for i in range(len(commitments)):
        if commitments[i].status in (CommitmentStatus.EXP,CommitmentStatus.VIO,CommitmentStatus.SAT):
            # print("Continue: commitment_id = ",i+1,"commitments[i].status = ",commitments[i].status.value)
            continue
        if commitments[i].initiators[0] == player and commitments[i].status == CommitmentStatus.BAS:
            # print("player has bas status commitments[i].status = ",[e.status.value for e in commitments],"player = ",player)
            return True
    # print("player doesn't has bas status commitments[i].status = ",[e.status.value for e in commitments],"player = ",player)
    # print("____player_has_actions____END")
    return False
    

# 构建博弈树
# 初始化一个全是ACT状态的根节点，然后分裂成各玩家的状态节点
# 如果有一个节点存在k个玩家的动作，这个节点复制k份，全都作为父节点的孩子
def build_tree(commitments):
    root = TreeNode(commitments=commitments,parent=None)
    root.init()
    queue = deque()
    # 如果root的孩子节点中只有一个玩家可以做动作，则直接把这个孩子作为root入队
    # 否则保留root，把root的孩子节点入队
    if len(root.children) == 1:
        root = root.children[0]
        queue.append(root)
    else:
        for child in root.children:
            queue.append(child)
    pop = 0
    while queue:
        print("queue_size = ",len(queue))
        for queue_node in queue:
            print("node.commitments = ",[e.status.value for e in queue_node.commitments],"node.player = ",queue_node.player)
        pop += 1
        other_players = set()
        left_players = set()
        cur_node = queue.popleft()
        # 遍历未到达最终态的承诺的玩家
        for commitment in cur_node.commitments:
            if commitment.status in (CommitmentStatus.EXP,CommitmentStatus.VIO,CommitmentStatus.SAT):
                continue
            if commitment.initiators[0] not in left_players:
                left_players.add(commitment.initiators[0])
        # 输入当前节点，返回它的所有孩子节点
        print("____cur_node_status = ",[e.status.value for e in cur_node.commitments])
        cur_node_children = get_child(copy.deepcopy(cur_node))
        for cur_node_child in cur_node_children:
            print("____cur_node_child_commitments status = ",[e.status.value for e in cur_node_child.commitments])
        # 如果当前节点的玩家没有真实动作，则不应该分裂成两个节点，直接原地修改当前节点
        if cur_node_children == None:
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
            print("before cur_node_temp change_state: cur_node_temp.commitments = ",[e.status.value for e in cur_node.commitments])
            cur_node_temp = change_state(node=cur_node,player_commitments_index_status_time=player_commitments_index_status_time,BAS_position=BAS_position,bas_effect=bas_effect)
            print("after cur_node_temp change_state: cur_node_temp.commitments = ",[e.status.value for e in cur_node.commitments])
            isfinal,payoff_commitments,position = is_final(copy.deepcopy(cur_node_temp.commitments))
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
                    new_node = copy.deepcopy(cur_node)
                    new_node.player = player
                    new_node.parent = cur_node.parent
                    queue.append(new_node)
            continue
        for cur_node_child in cur_node_children:
            cur_node_child.player = cur_node.player
            cur_node_child.parent = cur_node
            isfinal,payoff_commitments,position = is_final(copy.deepcopy(cur_node_child.commitments))
            if isfinal:
                player1_payoff = 0
                player2_payoff = 0
                for commitment in payoff_commitments:
                    player1_payoff += commitment.finalpayoff[0]
                    player2_payoff += commitment.finalpayoff[1]
                cur_node_child.commitments = payoff_commitments
                cur_node_child.payoff = (player1_payoff,player2_payoff)
                cur_node.add_child(cur_node_child)
                print("----build_tree---- cur_node_child.payoff = ",cur_node_child.payoff,"cur_node_child.commitments = ",[e.status.value for e in cur_node_child.commitments],"player = ",cur_node_child.player)
            else:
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
                if has_cur_node_player and player_has_actions(cur_node_child.commitments,cur_node_child.player):
                    cur_node_child_cp = copy.deepcopy(cur_node_child)
                    cur_node.add_child(cur_node_child_cp)
                    queue.append(cur_node_child_cp)
                if not only_one_player:
                    for other_player in other_players:
                        if player_has_actions(cur_node_child.commitments,other_player):
                            cur_node_child.player = other_player
                            other_player_child = copy.deepcopy(cur_node_child)                            
                            cur_node.add_child(other_player_child)       
                            queue.append(other_player_child)             
        # for result_commitments in result_commitments_list:
        #     # 如果是最终态，不需要生成新的分支，不入队,直接给出收益
        #     isfinal,payoff_commitments,position = is_final(copy.deepcopy(result_commitments))
        #     if isfinal:
        #         cur_node.add_child(TreeNode(commitments=payoff_commitments,parent=cur_node))
        #     # 如果不是最终态，入队
        #     else:
        #         child = TreeNode(commitments=payoff_commitments,parent=cur_node)
        #         cur_node.add_child(child)
        #         queue.append(child) 
    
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
    print("----find_sub_tree_max_payoff-START----")
    children = node.children
    for child in children:
        print("child_commitemnts = ",[e.status.value for e in child.commitments])
    player = node.player
    print("player = ",player)
    max_index = 0
    sub_EQ = None
    if player == "player1":
        for i in range(len(children)):
            print("____i = ",i,"children[i] = ",children[i],"children[i].payoff = ",children[i].payoff)
            if children[i].payoff[0] >= children[max_index].payoff[0]:
                max_index = i 
                sub_EQ = children[max_index].payoff
        print("player1 sub_EQ = ",sub_EQ)
    elif player == "player2":
        for i in range(len(children)):
            print("player2 child commitments = ",[e.status.value for e in children[i].commitments],"player = ",children[i].player,"payoff = ",children[i].payoff)
            if children[i].children:
                for child in children[i].children:
                    print("child.payoff = ",child.payoff,"child.commitments = ",[e.status.value for e in child.commitments],"player = ",child.player)
            print("____i = ",i,"children[i] = ",children[i],"children[i].payoff = ",children[i].payoff)
            if children[i].payoff[1] >= children[max_index].payoff[1]:
                max_index = i 
                sub_EQ = children[max_index].payoff
        print("player2 sub_EQ = ",sub_EQ)
    else:
        print("player error!")
    node.children[max_index].payoff = sub_EQ
    print("node.children[max_index].payoff = ",node.children[max_index].payoff)
    print("----find_sub_tree_max_payoff-END----")
    return node.children[max_index]


# 非递归，双栈后序遍历博弈树，计算子subEQ，每一个节点都保存路径
def postorder_traversal(root):
    print("----postorder_traversal----Start")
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
        print("post_order_traversal cur_node.commitments = ",[e.status.value for e in cur_node.commitments],"payoff = ",cur_node.payoff,"player = ",cur_node.player)
        if cur_node.children:
            for child in cur_node.children:
                print("post order traversal cur_node.child.commitments = ",[e.status.value for e in child.commitments],"pay off = ",child.payoff)
        # 如果是根节点，没有player属性，无法判断孩子节点的max_payoff，所有孩子的path都append进根节点的path，然后返回
        if cur_node.player == "root":
            for child in cur_node.children:
                cur_node.sub_game_path.append(child.sub_game_path)
            return cur_node
        
        sub_EQ_node = find_sub_tree_max_payoff(cur_node)
        cur_node.sub_game_path.append(cur_node)
        cur_node.payoff = sub_EQ_node.payoff
        if not sub_EQ_node.sub_game_path:
            cur_node.sub_game_path.append(sub_EQ_node)
        else:
            for sub_game_path_node in sub_EQ_node.sub_game_path:
                cur_node.sub_game_path.append(sub_game_path_node)
    print("----postorder_traversal----End")
    return root


# file_path = "real_contract.txt"
# commitments_data = parse_commitment_file(file_path)
# print("commitment_data = ",commitments_data)
# commitments = get_commitments(commitments_data)


    
# dependent_graph = get_dependent_graph(commitments)
# print(dependent_graph)
# try:
#     sorted_result = topological_sort(dependent_graph,commitments)
#     print("Topological Sort Result:", sorted_result)
# except ValueError as e:
#     print(f"Error: {e}")
# print("dependent graph = ",dependent_graph)
# tree_root = build_tree(commitments=commitments)

    
# depth,width,total_node_num = tree_properties(tree_root)

# final_node = postorder_traversal(tree_root)
# print("final node = ",final_node)
# for node in final_node.sub_game_path:
#     print("final_node = ",[e.status.value for e in node.commitments])

# for node_list in final_node.sub_game_path:
#     for node in node_list:
#         print("final_node = ",[e.status.value for e in node.commitments])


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
    print("tree_data = ",tree_data)    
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
    print("graph_data = ",graph_data)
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
    print("args = ",args.file_path)
    file_path = args.file_path
    commitments_data = parse_commitment_file(file_path)
    print("commitment_data = ",commitments_data)
    commitments = get_commitments(commitments_data)
    for commitment in commitments:
        print("All pay off = ",commitment.Allpayoff)
    dependent_graph = get_dependent_graph(commitments)
    tree_root = build_tree(commitments=commitments)
    depth,width,total_node_num = tree_properties(tree_root)
    final_node = postorder_traversal(tree_root)
    print("final node = ",final_node,"len = ",len(final_node.sub_game_path))
    if len(final_node.sub_game_path) > 1:
        for nodes in final_node.sub_game_path:
            for node in nodes:
                print("final_node = ",[e.status.value for e in node.commitments])
    else:
        for node in final_node.sub_game_path:
            print("final_node = ",[e.status.value for e in node.commitments])
    app.run(host='127.0.0.1', port=5001,debug=False)