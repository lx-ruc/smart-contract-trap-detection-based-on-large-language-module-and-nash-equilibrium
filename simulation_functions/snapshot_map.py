# 按照排序好的函数顺序依次执行，并返回每个函数执行成功的快照id
from web3 import Web3
import json
import re

# 连接到本地的 Hardhat 节点
w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:7545"))

# 检查是否成功连接
if w3.is_connected():
    print("Connected to Hardhat!")
else:
    print("Failed to connect.")


balance = w3.eth.get_balance("0x70997970C51812dc3A010C7d01b50e0d17dc79C8")
# print("balance : ", balance / (10 ** 18), "ETH")

contract_addrress = "0x5FbDB2315678afecb367f032d93F642f64180aa3"

deployer = ["0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266","0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"]

receiver = ["0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC","0x5de4111afa1a4b94908f83103eb1f1706367c2e68ca870fc3fb9a804cdab365a"]

boy = ["0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC","0x5de4111afa1a4b94908f83103eb1f1706367c2e68ca870fc3fb9a804cdab365a"]

address_map = {
    "deployer": deployer[0],
    "receiver": receiver[0]
}




with open('/Users/lixin/subgameEQ/artifacts/contracts/AIZPTToken.sol/AIZPT314.json', 'r') as abi_file:
    contract_abi = json.load(abi_file)
    contract_abi = contract_abi['abi']
    
    
contract = w3.eth.contract(address=contract_addrress, abi=contract_abi)


# 指定交易发送者的地址和私钥
# owner_address = "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266"
# private_key = "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"
# 指定 _spender 和 _value
spender_address = "0x70997970C51812dc3A010C7d01b50e0d17dc79C8"
value = 200

# 创建一个 EVM 快照
def create_snapshot():
    snapshot_id = w3.provider.make_request("evm_snapshot", [])['result']
    # print(f"Snapshot created with ID: {snapshot_id}")
    return snapshot_id

# # 回滚到之前创建的快照
def revert_to_snapshot(snapshot_id):
    # print("snap_id = ",snapshot_id)
    result = w3.provider.make_request("evm_revert", [snapshot_id])
    
    if result["result"]:
        pass
        # print(f"Reverted to snapshot {snapshot_id}")
    else:
        print(f"Failed to revert to snapshot {snapshot_id}")
        
        


# 返回snapshot_id就是执行成功，执行失败就返回false
def execute_and_save_snapshot(func_name, msg_sender, private_key, *func_args):
    try:
        if func_name == "approve":
            print("func_args =  ",*func_args,"msg,sender = ",msg_sender)
            
        nonce = w3.eth.get_transaction_count(msg_sender)
        # initialize the chain id, we need it to build the transaction for replay protection
        Chain_id = w3.eth.chain_id
        
        print("contract.functions = ",contract.functions)
        print("args = ",*func_args)
        print("func_name = ",func_name)
        # 动态获取合约中的函数
        contract_function = getattr(contract.functions, func_name)(*func_args)
        print("contract_function = ",contract_function)
        # Call your function
        call_function = contract_function.build_transaction({"chainId": Chain_id, "from": msg_sender, "nonce": nonce})

        # Sign transaction
        signed_tx = w3.eth.account.sign_transaction(call_function, private_key=private_key)

        # Send transaction
        send_tx = w3.eth.send_raw_transaction(signed_tx.rawTransaction)

        # Wait for transaction receipt
        tx_receipt = w3.eth.wait_for_transaction_receipt(send_tx)
        
        snapshot_id = create_snapshot()
        
        return snapshot_id
    
    except Exception as e:
        # print(f"Fail:An exception occurred while executing the function {func_name}: {e}")
        return False

def buy_tokens(msg_sender, private_key, value, *func_args):
    print("____buy_tokens")
    try:
        nonce = w3.eth.get_transaction_count(msg_sender)
        # initialize the chain id, we need it to build the transaction for replay protection
        Chain_id = w3.eth.chain_id
        
        print("contract.functions = ",contract.functions)
        print("args = ",*func_args)
        print("func_name = ",func_name)
        
        # 动态获取合约中的函数
        contract_function = getattr(contract.functions, func_name)(*func_args)
        print("contract_function = ",contract_function)
        # Call your function
        call_function = contract_function.build_transaction({"chainId": Chain_id, "from": msg_sender,"to":contract_addrress, "nonce": nonce,"value":web3.to_wei(value, 'ether'),gas:200,'gasPrice': web3.to_wei(5, 'gwei')})

        # Sign transaction
        signed_tx = w3.eth.account.sign_transaction(call_function, private_key=private_key)

        # Send transaction
        send_tx = w3.eth.send_raw_transaction(signed_tx.rawTransaction)

        # Wait for transaction receipt
        tx_receipt = w3.eth.wait_for_transaction_receipt(send_tx)
        
        snapshot_id = create_snapshot()
        
        return snapshot_id
    
    except Exception as e:
        # print(f"Fail:An exception occurred while executing the function {func_name}: {e}")
        return False


def get_snapshot_list():
    for i in range(len(arg_list)):
        snap_shot_id = execute_and_save_snapshot(arg_list[i][0], arg_list[i][1], arg_list[i][2], *arg_list[i][3:])
        state_list.append(snap_shot_id)
    return state_list


# 解析 variables.txt 文件，返回一个包含变量和值的字典
def parse_variables(file_path):
    variables_map = {}
    with open(file_path, 'r') as file:
        lines = file.readlines()

        for line in lines:
            # 使用正则表达式匹配变量类型、名称和值
            match = re.match(r'(\w+)\s+(\w+)\s*=\s*(.+)', line.strip())
            if match:
                var_type, var_name, var_value = match.groups()
                # print("var_type = ",var_type," var_name = ",var_name," var_value = ",var_value,"\n")

                # 去掉变量值的分号和多余的空格
                var_value = var_value.rstrip(';').strip()

                # 如果是数组类型，去掉方括号
                if var_value.startswith('[') and var_value.endswith(']'):
                    var_value = var_value[1:-1].split(',')
                    var_value = [v.strip() for v in var_value]
                elif var_type == "uint256":
                    var_value = int(var_value)
                    
                variables_map[var_name] = var_value

    return variables_map


# 提取 output.txt 文件中的函数名、参数，并添加调用者地址和私钥
def extract_functions_from_file(file_path):
    function_map = {}

    with open(file_path, 'r') as file:
        lines = file.readlines()
        # print("lines = ",lines)
        for line in lines:
            # 按分号分割行，第一个分号之前是调用者，第三个分号后是函数名和参数
            parts = line.split(' ')
            if len(parts) > 1 and parts[1].strip():  # 确保有函数部分且不为空
                caller = parts[0].strip()  # 调用者
                function_info = parts[1].strip().split('(')
                
                if len(function_info) == 2:
                    # 提取函数名
                    function_name = function_info[0].strip()
                    
                    # 提取参数并去除多余的括号
                    args = function_info[1].replace(')', '').strip().split(',')
                    args = [arg.strip() for arg in args if arg]  # 清理空白字符
                    
                    # 在 map 中创建一个嵌套结构，先保存参数
                    function_map[function_name] = {
                        'args': args,
                        'caller': caller,  # 保存调用者信息
                        'caller_private_key': None  # 这里先留空，后续替换
                    }
    return function_map


# 替换函数参数和调用者信息为实际值
def replace_args_with_values(function_map, variables_map):
    # print("______function_map___________ = ",function_map)
    for func_name, func_info in function_map.items():
        args = func_info['args']
        caller = func_info['caller']

        # 替换函数参数为实际值
        updated_args = [variables_map.get(arg, arg) for arg in args]

        # 获取调用者的地址和私钥
        caller_address = variables_map.get(caller, caller)
        caller_private_key = variables_map.get(f"{caller}_private_key", None)
        
        # 更新 map 中的内容
        function_map[func_name] = {
            'args': updated_args,
            'caller': caller_address,
            'caller_private_key': caller_private_key
        }

    return function_map

def index_to_function_name(commitments_file_path):
    index_to_function_name = {}
    index = 0
    with open(commitments_file_path, 'r') as file:
        readlines = file.readlines()
        for line in readlines:
            parts = line.split(';')
            if len(parts) > 3 and parts[3].strip():  # 确保有函数部分且不为空
                caller = parts[0].strip()  # 调用者
                function_info = parts[3].strip().split('(')
                index_to_function_name[index] = function_info[0].strip()
                index += 1
    return index_to_function_name


def get_payoff(balance_owner):
    balance = contract.caller.balanceOf(balance_owner)
    # print("get_payoff = ",balance)
    return balance


# 文件路径
output_file_path = '/Users/lixin/subgameEQ/output.txt'
variables_file_path = 'contract_dir/AIZPOTToken/variables.txt'
function_file_path = 'contract_dir/AIZPOTToken/functions.txt'


# 提取函数和参数
function_map = extract_functions_from_file(function_file_path)

# 解析变量值
variables_map = parse_variables(variables_file_path)

# print("variables_map = ",variables_map)

# 将函数参数替换为实际值
function_map = replace_args_with_values(function_map, variables_map)



# for key, value in function_map.items():
#     execute_and_save_snapshot(key, value['caller'], value['caller_private_key'], *value['args'])

# print("function_map['transferFrom'] = ",function_map['transferFrom'])
# print("function_map['approve'] = ",function_map['approve'])

# execute_and_save_snapshot('pause', function_map['pause']['caller'], function_map['pause']['caller_private_key'],function_map['pause']['args'])

# sid = create_snapshot()
# get_payoff(deployer[0])
# snap_id1 = execute_and_save_snapshot('transfer', function_map['transfer']['caller'], function_map['transfer']['caller_private_key'],*function_map['transfer']['args'])
# snap_id2 = execute_and_save_snapshot('transfer', function_map['transfer']['caller'], function_map['transfer']['caller_private_key'],*function_map['transfer']['args'])
# snap_id3 = execute_and_save_snapshot('transfer', function_map['transfer']['caller'], function_map['transfer']['caller_private_key'],*function_map['transfer']['args'])
# # snap_id = execute_and_save_snapshot('pause', function_map['pause']['caller'], function_map['pause']['pause'],*function_map['pause']['args'])
# snap_id = execute_and_save_snapshot('approve', function_map['approve']['caller'], function_map['approve']['caller_private_key'],*function_map['approve']['args'])

# print("id = ", snap_id1,snap_id2,snap_id3,snap_id)
# revert_to_snapshot(snap_id2)
# revert_to_snapshot(snap_id2)
# revert_to_snapshot(snap_id1)
# revert_to_snapshot(snap_id3)
# revert_to_snapshot(snap_id3)
# revert_to_snapshot(snap_id1)
# revert_to_snapshot(snap_id1)
# snap_id4 = execute_and_save_snapshot('approve', function_map['approve']['caller'], function_map['approve']['caller_private_key'],*function_map['approve']['args'])
# snap_id5 = execute_and_save_snapshot('approve', function_map['approve']['caller'], function_map['approve']['caller_private_key'],*function_map['approve']['args'])
# revert_to_snapshot(snap_id5)
# revert_to_snapshot(snap_id4)
# revert_to_snapshot(snap_id5)


# get_payoff(deployer[0])
# revert_to_snapshot(sid)
# get_payoff(deployer[0])

# print(2**255)

# create_snapshot()
# create_snapshot()
# create_snapshot()