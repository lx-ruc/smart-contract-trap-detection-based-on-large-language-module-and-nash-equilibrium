from collections import deque
import heapq

# LLM识别合约，给出函数调用图
# graph = {
#     "pause": ["unpause","approve"],
#     "unpause": ["transferFrom", "transfer", "batchTransfer"],
#     "approve": ["transferFrom"],
#     "transferFrom": [],
#     "transfer": [],
#     "batchTransfer": []
# }

# SMT
# graph = {
#   "approve": [],
#   "approveProxy": ["approve"], 
#   "approveAndCall": ["approve"],
#   "approveAndCallcode": ["approve"],
#   "transfer": [],
#   "transferFrom": ["approve"]
# }

# julb
# graph = {
#   "approve": ["transferFrom"],
#   "mint": ["transfer", "transferAndCall"],
#   "transfer": ["transferAndCall"],
#   "transferAndCall": [],
#   "burn": [],
#   "transferFrom": []
# }

# graph = {
#   "enableTrading":["addLiquidity","removeLiquidity","receive","transfer"],
#   "receive":["transfer"],
#   "addLiquidity": ["transfer", "removeLiquidity"],
#   "removeLiquidity": [],
#   "transfer": []
# }


# TrcToken
# graph = {
#   "upgrade": ["approve", "transfer", "transferFrom", "acquire", "balanceOf", "allowance", "totalSupply"],
#   "approve": ["transferFrom"],
#   "transferFrom": ["transfer"],
#   "transfer": [],
#   "acquire": [],
#   "balanceOf": [],
#   "allowance": [],
#   "totalSupply": []
# }

# TRCTOKEN
# graph = {
#   "approve": ["transferFrom", "burnFrom", "bulkTransferFrom"],
#   "permit": ["transferFrom", "burnFrom", "bulkTransferFrom"],
#   "transfer": [],
#   "burn": [],
#   "burnFrom": [],
#   "transferFrom": [],
#   "bulkTransfer": [],
#   "bulkTransferFrom": [],
#   "burnBlackFunds": [],
#   "mint": [],
#   "balanceOf": [],
#   "allowance": [],
#   "totalSupply": []
# }



# LoanToken
# graph = {
#     "balanceOf": ["transfer", "transferFrom"],
#     "transfer": [],
#     "transferFrom": []
# }

# graph = {
#   "approve": ["transferFrom"],
#   "transferFrom": [],
#   "transfer": ["batchTransfer"],
#   "batchTransfer": []
# }

# C8
# graph = {
#   "NFTXVaultUpgradeable_vault.setVaultFeatures": ["NFTXVaultUpgradeable_vault.mint", "NFTXVaultUpgradeable_vault.redeem","NFTXVaultUpgradeable_vault.setFees"],
#   "NFTXVaultUpgradeable_vault.mint": ["NFTXVaultUpgradeable_vault.approve_for_redeem","NFTXLPStaking.deposit"],
#   "NFTXVaultUpgradeable_vault.redeem": [],
#   "NFTXVaultUpgradeable_vault.setFees": ["NFTXVaultUpgradeable_vault.approve","NFTXVaultUpgradeable_vault.mint"],
#   "NFTXVaultUpgradeable_vault.approve":["NFTXLPStaking.deposit"],
#   "NFTXLPStaking.deposit": ["NFTXLPStaking.claimRewards","NFTXLPStaking.withdraw","NFTXLPStaking.receiveRewards"],
#   "NFTXLPStaking.claimRewards": [],
#   "NFTXLPStaking.withdraw": [],
#   "IERC20Upgradeable_rewardToken.approve":["NFTXLPStaking.withdraw"],
#   "NFTXVaultUpgradeable_vault.approve_for_redeem":["NFTXVaultUpgradeable_vault.redeem"],
#   "IERC20Upgradeable_rewardToken.approve_for_withdraw":["NFTXLPStaking.withdraw"],
#   "NFTXLPStaking.receiveRewards":["NFTXLPStaking.claimRewards","NFTXVaultUpgradeable_vault.redeem","NFTXLPStaking.withdraw","IERC20Upgradeable_rewardToken.approve_for_withdraw"]
# }

# C57
# graph = {
# "CurveLPToken.approve":["Sett.deposit"],
# "Sett.deposit":["Sett.approve"],
# "Sett.approve":["BadgerSettPeak.mint"],
# "BadgerSettPeak.mint":["Core.setPeakStatus"],
# "Core.setPeakStatus":["BadgerSettPeak.redeem"],
# "BadgerSettPeak.redeem":["Core.collectFee"],
# "Core.collectFee":["Sett.withdrawAll"],
# "Sett.withdrawAll":[]
# }

# C5 function_graph
graph = {
    "Vether.approve":["Vader.upgrade"],
    "Vader.approve":["Vader.transferFrom","Vader.burnFrom"],
    "Vader.upgrade":["Vader.transfer","Vader.burn","Vader.burnFrom","Vader.transferFrom"],
    "Vader.transfer":[],
    "Vader.burnFrom":[],
    "Vader.transferFrom":[],
    "Vader.burn":[]
}

# C10 function_graph
# graph = {
#     "StakingToken.transfer":["Visor.approveTransferERC20","Visor.delegatedTransferERC20"],
#     "Visor.approveTransferERC20":["Visor.delegatedTransferERC20"],
#     "Visor.delegatedTransferERC20":["Visor.transferERC20"],
#     "Visor.transferERC20":[]
# }

# Bancor function_graph
# graph = {
# "XBPToken.issue":["XBPToken.approve","XBPToken.transfer"],
# "XBPToken.approve":["XBPToken.transferFrom"],
# "XBPToken.transferFrom":[],
# "XBPToken.transfer":[]
# }

# DoppleToken function_graph
# graph = {
#     "DoppleToken.mint":["DoppleToken.lock"],
#     "DoppleToken.lock":["DoppleToken.setReleaseBlock"],
#     "DoppleToken.setReleaseBlock":["DoppleToken.unlock"],
#     "DoppleToken.unlock":["DoppleToken.transfer","DoppleToken.transferAll"],
#     "DoppleToken.transfer":[],
#     "DoppleToken.transferAll":[]
# }

# Token function_graph
# graph = {
#     "Token.mint":[],
#     "Token.approve":["Token.transferFrom"],
#     "Token.transferFrom":[],
#     "Token.transfer":[],
# }

# BEP20USDT
# graph = {
#     "BEP20USDT.transfer":[],
#     "BEP20USDT.transferFrom":[],
#     "BEP20USDT.approve":["BEP20USDT.transferFrom"],
#     "BEP20USDT.mint":[],
#     "BEP20USDT.burn":[]
# }

# VirtualAssetExchange
# graph = {
#     "VirtualAssetExchange.buy":["VirtualAssetExchange.transferTokentobuyer","VirtualAssetExchange.sell"],
#     "VirtualAssetExchange.transferTokentobuyer":["VirtualAssetExchange.sell"],
#     "VirtualAssetExchange.sell":[]
# }

# 从函数调用图直接生成合约文本
# 格式：函数调用者;函数前提条件;函数（入参列表）;时间;收益

# Step 1: 拓扑排序/同时考虑入度和出度
def topological_sort(graph):
    # 计算所有节点的入度和出度
    in_degree = {node: 0 for node in graph}  # 初始化所有节点的入度为0
    out_degree = {node: len(graph[node]) for node in graph}  # 初始化每个节点的出度
    print("graph = ",graph)
    print("in_degree = ",in_degree)
    for node in graph:
        for neighbor in graph[node]:
            in_degree[neighbor] += 1  # 每有一条边指向该节点，入度加1

    # Step 2: 使用优先队列（根据出度大小排序，出度大的优先）
    queue = []
    for node in in_degree:
        if in_degree[node] == 0:
            # 将出度和节点一起放入优先队列，出度大的节点优先
            heapq.heappush(queue, (-out_degree[node], node))  # 出度大的优先，使用负数

    topo_order = []  # 拓扑排序序列

    # Step 3: Kahn's Algorithm with priority
    while queue:
        _, node = heapq.heappop(queue)  # 取出队列中出度最大的节点
        topo_order.append(node)  # 将该节点加入拓扑排序序列
        
        # 对每个相邻节点，入度减1，如果入度变为0，则加入优先队列
        for neighbor in graph[node]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                heapq.heappush(queue, (-out_degree[neighbor], neighbor))  # 继续使用优先队列

    # 如果拓扑排序的节点数与图中的节点数不符，说明存在环
    if len(topo_order) != len(graph):
        return "Graph has a cycle, topological sort not possible."

    return topo_order


# Step 2: 为每个函数分配开始时间和结束时间
def assign_times(topo_order):
    start_time = 0
    function_times = {}
    
    for function in topo_order:
        # print(f"function name : {function}")
        end_time = start_time + 1  # 假设每个函数的执行时间为1单位
        # print(f"start time : {start_time}")
        function_times[function] = (start_time, end_time)
        start_time = end_time

    return function_times

# Step 3: 读取文件并替换开始和结束时间
def generate_new_file(input_file, function_times, output_file):
    result_lines = []
    
    with open(input_file, 'r') as f:
        lines = f.readlines()
    
    for line in lines:
        parts = line.split(";")
        function_call = parts[3].split("(")[0].strip()  # 提取函数名
        start, end = function_times.get(function_call, (0, 0))  # 获取对应函数的开始和结束时间
        # print(f"function call : {function_call}, start and end time : {start} , {end}")
        
        # 替换函数调用开始和结束时间
        parts[4] = f"{start} {end}"
        new_line = ";".join(parts)
        result_lines.append(new_line)
        
    # 按照开始时间排序
    result_lines.sort(key=lambda line: int(line.split(";")[4].split()[0]))
    # 创建一个函数名到行号（索引+1）的映射
    function_to_index = {}
    for i, line in enumerate(result_lines):
        function_name = line.split(";")[3].split("(")[0].strip()  # 提取函数名称
        if function_name:  # 过滤空的函数名情况
            function_to_index[function_name] = i + 1  # 行号从1开始
            
    # 遍历result_lines并添加依赖关系
    updated_result_lines = []
    for i, line in enumerate(result_lines):
        function_name = line.split(";")[3].split("(")[0].strip()  # 提取函数名称
        
        # 查找哪些函数依赖当前函数
        dependencies = []
        for dependent, dependents_list in graph.items():
            if function_name in dependents_list:  # 如果当前函数是dependent的依赖
                dependent_index = function_to_index.get(dependent, None)
                if dependent_index:
                    dependencies.append(f"{dependent_index}:sat")
        
        # 如果存在依赖，将它们加入第三个分号之后
        if dependencies:
            dep_str = " and ".join(dependencies)
            parts = line.split(";")
            parts[2] = f"{dep_str} and {parts[2]}".strip()  # 将依赖插入第三个分号后面
            updated_line = ";".join(parts)
        else:
            updated_line = line  # 如果没有依赖，保持原样
        
        updated_result_lines.append(updated_line)
        
    for line in updated_result_lines:
        print(line)
    
    with open(output_file, 'w') as f:
        for line in updated_result_lines:
            f.write(line)

# Step 5: 主函数执行流程
def process_file(input_file, output_file):
    # 使用给定的graph进行拓扑排序
    topo_order = topological_sort(graph)
    if isinstance(topo_order, str):  # 如果有环，无法进行拓扑排序
        print(topo_order)
        return
    
    # 为每个函数分配时间
    function_times = assign_times(topo_order)
    
    # 生成新文件内容并写入
    generate_new_file(input_file, function_times, output_file)


# input_file = "/Users/lixin/subgameEQ/contract_dir/contract_solidity/commitments.txt"  # 输入文件
# input_file = "contract_dir/AIZPOTToken/commitments.txt"
# output_file = "./AIZPOTToken_output.txt"  # 输出文件
# input_file = "contract_config/LoanToken/commitments.txt"

# BecToken
# input_file = "contract_config/bectoken/commitments.txt"
# output_file = "/Users/lixin/subgameEQ/commitments_output/BecToken_output.txt"  # 输出文件

# output_file = "./TrcToken_output.txt"  # 输出文件
# output_file = "../commitments_output/bectoken_ai_output.txt"  # 输出文件
# input_file = "processed_contracts/TcrToken/commitments.txt"
# output_file = "processed_contracts/TcrToken/TcrToken_output.txt"

# input_file = "/Users/lixin/subgameEQ/Web3Bugs/contracts/8/nftx-protocol-v2/contract_config/commitments.txt"
# output_file = "./nftx-protocol-v2_output.txt"

# C57
# input_file = "/Users/lixin/subgameEQ/Web3Bugs/contracts/57/ibbtc/contracts/contract_config/commitments.txt"
# output_file = "./ibbtc_output.txt"

# C5
# input_file = "/Users/lixin/subgameEQ/Web3Bugs/contracts/5/vader-protocol/contract_config/commitments.txt"
# output_file = "./vader_output.txt"

# C10
# input_file = "/Users/lixin/subgameEQ/Web3Bugs/contracts/10/contracts/contract_config/commitments.txt"
# output_file = "./visor_output.txt"

# Bancor
# input_file = "/Users/lixin/subgameEQ/contract_config/Bancor/commitments.txt"
# output_file = "/Users/lixin/subgameEQ/contract_config/Bancor/Bancor_output.txt"

# DoppleToken
# input_file = "/Users/lixin/subgameEQ/contract_config/DoppleToken/commitments.txt"
# output_file = "/Users/lixin/subgameEQ/contract_config/DoppleToken/DoppleToken_output.txt"

# Token
# input_file = "/Users/lixin/subgameEQ/contract_config/Token/commitments.txt"
# output_file = "/Users/lixin/subgameEQ/contract_config/Token/Token_output.txt"

# BEP20USDT
# input_file = "/Users/lixin/subgameEQ/contract_config/BEP20USDT/commitments.txt"
# output_file = "/Users/lixin/subgameEQ/contract_config/BEP20USDT/BEP20USDT_output.txt"

# VirtualAssetExchange
# input_file = "/Users/lixin/subgameEQ/contract_config/VirtualAssetExchange/commitments.txt"
# output_file = "/Users/lixin/subgameEQ/contract_config/VirtualAssetExchange/VirtualAssetExchange_output.txt"

process_file(input_file, output_file)