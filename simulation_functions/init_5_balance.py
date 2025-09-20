import sys
from web3 import Web3
import json
import re
import sys
import os

# 连接到本地的 Hardhat 节点
w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:8545"))

# 检查是否成功连接
if w3.is_connected():
    print("Connected to Hardhat!")
else:
    print("Failed to connect.")


deployer = ["0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266","0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"]

receiver = ["0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC","0x5de4111afa1a4b94908f83103eb1f1706367c2e68ca870fc3fb9a804cdab365a"]

boy = ["0x15d34AAf54267DB7D7c367839AAf71A00a2C6A65","0x47e179ec197488593b187f80a00eb0da91f1b9d0b13f8733639f19c30a34926a"]

# fee_sink = ['0xa0Ee7A142d267C1f36714E4a8F75612F20a79720',"0x2a871d0798f97d79848a013d4936a73bf4cc922c825d33c1cf7073dff6d409c6"]

fee_sink = ["0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266","0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"]

address_map = {
    "deployer": deployer[0],
    "receiver": receiver[0]
}

def get_abi(other_dirs):
    base_dir = ['./contracts']
    for other_dir in other_dirs:
        base_dir.append(other_dir)
    # print('base_dir',base_dir)
    abi_dict = {}
    for _dir in base_dir:
        for root, dirs, files in os.walk(_dir):

            if root.endswith(".sol"):
                for file in files:
                    # 如果文件是 .json 文件，则读取其内容
                    if file.endswith(".json") and file.count('.') == 1:
                        # 构造 JSON 文件的完整路径
                        json_file_path = os.path.join(root, file)
                        # print("json_file_path",json_file_path)
                        # 读取并解析 ABI
                        with open(json_file_path, 'r') as abi_file:
                            contract_abi = json.load(abi_file)
                            file = file.split('.')[0]
                            abi_dict[file] = contract_abi['abi']
                            # print("__________file = ",file)
                            # if file == "MockStakingProvider.json":
                            #     print("__________file = ",file)
                            #     print("abi_dict[MockStakingProvider] = ",abi_dict["MockStakingProvider"])
                            #     raise Exception(f"MockStakingProvider.json123 {file}123")
    return abi_dict

# 要确保部署时写入deployed_Contract_Address的合约名与abi文件名一致
# 批量获取ABI,把额外获取的路径作为一个列表传入
# contract_name:contract_abi
contract_abis = get_abi(["/Users/lixin/subgameEQ/Web3Bugs/contracts/5/vader-protocol/artifacts/contracts"])
# print("abi = ",contract_abi)
# 获取已部署的合约地址
# json_file_path = 'deployed_Contract_Address.json'
json_file_path = '/Users/lixin/subgameEQ/Web3Bugs/contracts/5/vader-protocol/deployed_contracts_address.json'


# 读取 JSON 文件
with open(json_file_path, 'r') as file:
    deployed_Contract_Address = json.load(file)

# print("deployedAddress.json = ",deployed_Contract_Address)

# print("deployed_Contract_Address = ",deployed_Contract_Address)

# print("NFTXLPStaking address = ",deployed_Contract_Address["NFTXLPStaking"])

# 获取所有键，并存入列表
contract_list = list(deployed_Contract_Address.keys())
# print("contract_list = ",contract_list)

contracts = {}
# print("deployed_Contract_Address = ",deployed_Contract_Address)
# print("contract_abis[MockStakingProvider] = ",contract_abis["MockStakingProvider"])
# print(contract_abis["NFTXLPStaking"])
used_abis = {}
for _contract in contract_list:
    contract_var_name = _contract
    contract_name = contract_var_name.split("_")
    # print("contract_name = ",contract_name)
    if contract_name[0] not in used_abis:
        used_abis[contract_name[0]] = contract_abis[contract_name[0]]
    
    if len(contract_name) == 1:
        contract_name = contract_name[0]
        contracts[contract_name] = w3.eth.contract(address=deployed_Contract_Address[contract_name], abi=contract_abis[contract_name])
    elif len(contract_name) == 2:
        contracts[contract_var_name] = w3.eth.contract(address=deployed_Contract_Address[contract_var_name], abi=contract_abis[contract_name[0]])
    else:
        print("_contract = ",_contract)
        print("contract_name = ",contract_name)
        raise Exception("Error: Invalid contract name")
    
# for key in used_abis:
#     print("used_abis key = ",key)
    
# print("type = ",type(abis))

# function_graph = {
#   "CurveLPToken.mint": ["Sett.deposit"],
#   "Sett.deposit": ["BadgerSettPeak.mint"],
#   "Sett.approve": ["BadgerSettPeak.mint"],
#   "BadgerSettPeak.mint": [],
#   "Core.setPeakStatus": [],
#   "BadgerSettPeak.redeem": ["Core.accumulatedFee"],
#   "Core.accumulatedFee": [],
#   "Core.collectFee": ["Core.accumulatedFee"],
#   "BadgerSettPeak.modifyWhitelistedCurvePools": [],
#   "Core.setConfig": []
# }

function_graph = {
    "Vether.approve":["Vader.upgrade"],
    "Vader.approve":["Vader.transferFrom","Vader.burnFrom"],
    "Vader.transferTo":[],
    "Vader.burn":[],
    "Vader.burnFrom":[],
    "Vader.flipEmissions":[],
    # "Router.addLiquidity":[],
    
}

contractAbi_function = {}

for key in function_graph:
    contract_name = key.split(".")[0].split("_")[0]
    function_name = key.split(".")[1]

    if contract_name not in contractAbi_function:
        contractAbi_function[contract_name] = [function_name]
    else:
        contractAbi_function[contract_name].append(function_name)

# for abi,function in contractAbi_function.items():
    # print("abi = ",abi,"function = ",function)

function_keys = list(function_graph.keys())
filtered_data = {}

# with open("function_abis.json","w") as file:
#     json.dump(used_abis, file,indent=4)

# print("contractAbi_function = ",contractAbi_function)

# print("used_abis = ",used_abis)

for contract, functions in contractAbi_function.items():
    # print("contract = ",contract)
    # print("functions = ",functions)
    # print("used_abis[contract] = ",used_abis[contract])
    for function in functions:
        if contract not in filtered_data:
            filtered_data[contract] = [
                abi for abi in used_abis[contract]
                if abi.get('name') == function and abi.get('type') == "function"
            ]
        else:
            filtered_data[contract].extend([
                abi for abi in used_abis[contract]
                if abi.get('name') == function and abi.get('type') == "function"
            ])


    

with open("function_abis.json","w") as file:
    json.dump(filtered_data, file)

spender_address = "0x70997970C51812dc3A010C7d01b50e0d17dc79C8"
value = 200

# 创建一个 EVM 快照
def create_snapshot():
    snapshot_id = w3.provider.make_request("evm_snapshot", [])['result']
    return snapshot_id

# # 回滚到之前创建的快照
def revert_to_snapshot(snapshot_id):
    result = w3.provider.make_request("evm_revert", [snapshot_id])
    
    if result["result"]:
        pass
        print(f"Reverted to snapshot {snapshot_id}")
    else:
        print(f"Failed to revert to snapshot {snapshot_id}")
        

def parse_arg(arg):
    """
    解析函数参数字符串，将其转换为适当的变量类型。
    """
    # print("arg = ",arg)
    if arg.lower() == "true":
        return True
    elif arg.lower() == "false":
        return False
    try:
        # 尝试将字符串转换为整数
        return int(arg)
    except ValueError:
        try:
            # 如果无法转换为整数，尝试转换为浮点数
            return float(arg)
        except ValueError:
            # 如果无法转换为数值，保留为原始字符串
            return arg

def execute_and_save_snapshot(contranct_funcname, msg_sender, private_key, *func_args):
    contranct_name_and_funcname = contranct_funcname.split(".")
    func_name = contranct_name_and_funcname[1]
    # print("strat func_name = ",func_name)
    # print("func_args = ",*func_args)
    func_name = re.sub(r'_for.*$', '', func_name)
    contract_name = contranct_name_and_funcname[0]
    # print("contract_name = ", contract_name)
    # print("extract func_name = ",func_name)
    
    
    contract = contracts[contract_name]
    
    global function_map
    try:
        # 将所有字符串类型的参数解析为适当的类型
        parsed_args = [arg if isinstance(arg, (int, float, bool ,list)) else parse_arg(arg) for arg in func_args]
        parsed_args = func_args
        # print("funcname = ", func_name)
        payable_func = has_payable(func_name)
        # print("payable_func = ", payable_func)
        if payable_func == "receive":
            if len(parsed_args) != 1:
                raise ValueError("Invalid number of arguments for receive")
            # value = parsed_args[0]
            buy_tokens(msg_sender, private_key, function_map[func_name]['msg_value'])
            snapshot_id = create_snapshot()
            return snapshot_id
        
        if not payable_func:
            nonce = w3.eth.get_transaction_count(msg_sender)
            
            Chain_id = w3.eth.chain_id

            contract_function = getattr(contract.functions, func_name)(*parsed_args)

            estimated_gas = contract_function.estimate_gas({
                                                                "from": msg_sender,
                                                                "chainId": Chain_id
                                                            })
            
            gas_limit = int(estimated_gas * 2)
            
            # print(f"预计 Gas 使用: {estimated_gas}")
            
            call_function = contract_function.build_transaction({"chainId": Chain_id,
                                                                 "from": msg_sender,
                                                                 "nonce": nonce,
                                                                 "gas": gas_limit
                                                                 })
            signed_tx = w3.eth.account.sign_transaction(call_function, private_key=private_key)


            send_tx = w3.eth.send_raw_transaction(signed_tx.raw_transaction)

            
            tx_receipt = w3.eth.wait_for_transaction_receipt(send_tx)
            
            snapshot_id = create_snapshot()
            
            return snapshot_id
        else:
            nonce = w3.eth.get_transaction_count(msg_sender)
            Chain_id = w3.eth.chain_id

            contract_function = getattr(contract.functions, payable_func)(*parsed_args)

            call_function = contract_function.build_transaction({"chainId": Chain_id,
                                                                 "from": msg_sender,
                                                                 "nonce": nonce,
                                                                 "value": function_map[func_name]['msg_value']
                                                                 })
            # Sign transaction
            signed_tx = w3.eth.account.sign_transaction(call_function, private_key=private_key)

            # Send transaction
            send_tx = w3.eth.send_raw_transaction(signed_tx.rawTransaction)

            # Wait for transaction receipt
            tx_receipt = w3.eth.wait_for_transaction_receipt(send_tx)

            # print(f"实际 Gas 使用: {tx_receipt['gasUsed']}")
            snapshot_id = create_snapshot()
            
            return snapshot_id
    
    except Exception as e:
        print(f"Fail: An exception occurred while executing the function {func_name}: {e}")
        return False

def buy_tokens(msg_sender, private_key, value, *func_args):
    send_tx = w3.eth.send_transaction({
        'to': contract_addrress,
        'from': msg_sender,
        'value': value
    })
    # Wait for transaction receipt
    tx_receipt = w3.eth.wait_for_transaction_receipt(send_tx)
    print(f"实际 Gas 使用: {tx_receipt['gasUsed']}")
    
def get_snapshot_list():
    for i in range(len(arg_list)):
        snap_shot_id = execute_and_save_snapshot(arg_list[i][0], arg_list[i][1], arg_list[i][2], *arg_list[i][3:])
        state_list.append(snap_shot_id)
    return state_list

def has_payable(input_string):
    if '_payable' in input_string:
        return input_string.replace('_payable', '')  # 替换掉 'payable'
    return False

# 解析 variables.txt 文件，返回一个包含变量和值的字典
def parse_variables(file_path):
    variables_map = {}
    with open(file_path, 'r') as file:
        lines = file.readlines()

        for line in lines:
            # 使用正则表达式匹配变量类型、名称和值
            match = re.match(r'([a-zA-Z0-9\[\]._]+)\s+([a-zA-Z0-9_.]+)\s*=\s*(0x[0-9a-fA-F]+|[^\s]+)', line.strip())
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
            # 使用正则表达式提取调用者，函数名和参数部分
            match = re.match(r'(\S+)\s+(\S+\.\S+)\((.*)\)', line.strip())  # 修改正则以保留完整函数名

            if match:
                caller = match.group(1).strip()  # 调用者（deployer）
                function_info = match.group(2).strip()  # 函数名和命名空间（NFTXVaultUpgradeable_vault.setVaultFeatures）
                args_str = match.group(3).strip()  # 函数参数部分（多个参数，用逗号分隔）

                # 保留完整的函数名（包含命名空间）
                function_name = function_info.strip()

                # 将参数按照逗号分割，并去除两边的空白字符
                args = [arg.strip() for arg in args_str.split(',') if arg.strip()]
                
                # 更新 function_map
                function_map[function_name] = {
                    'args': args,
                    'caller': caller,
                    'caller_private_key': None  # 这里先留空，后续替换
                }

                # 输出调试信息
                # print(f"Caller: {caller}")
                # print(f"Function Name: {function_name}")
                # print(f"Arguments: {args}")
            # parts = line.split(' ')
            # print("parts = ",parts)
            # for part in parts:
            #     print("part = ",part)
            # if len(parts) > 1 and parts[1].strip():  # 确保有函数部分且不为空
            #     caller = parts[0].strip()  # 调用者
            #     function_info = parts[1].strip().split('(')
                
                
            #     if len(function_info) == 2:
            #         # 提取函数名
            #         function_name = function_info[0].strip()
                    
            #         # 提取参数并去除多余的括号
            #         args = function_info[1].replace(')', '').strip().split(',')
            #         args = [arg.strip() for arg in args if arg]  # 清理空白字符
                    
            #         # 在 map 中创建一个嵌套结构，先保存参数
            #         function_map[function_name] = {
            #             'args': args,
            #             'caller': caller,  # 保存调用者信息
            #             'caller_private_key': None  # 这里先留空，后续替换
            #         }
                
                # if function_name == "NFTXVaultUpgradeable_vault.setVaultFeatures":
                #     raise Exception("NFTXVaultUpgradeable_vault.setVaultFeatures")
    return function_map


def parse_value(value):
    """转换变量值为实际类型"""
    # 如果是列表类型，递归处理其中的每个元素
    if isinstance(value, list):
        return [parse_value(item) for item in value]
    
    # 1. 如果是布尔字符串 'True' 或 'False'，转为布尔值
    if value == 'True':
        return True
    elif value == 'False':
        return False
    
    # 2. 如果是数字字符串，尝试转换为整数或浮动类型
    try:
        return int(value)
    except ValueError:
        try:
            return float(value)
        except ValueError:
            pass
    
    # 3. 如果是列表字符串，尝试将其转为列表（例如，'["1"]' -> [1]）
    if value.startswith('[') and value.endswith(']'):
        try:
            parsed_list = json.loads(value)
            # 确保列表中的元素都被适当地转换
            return [parse_value(item) for item in parsed_list]
        except json.JSONDecodeError:
            pass

    # 4. 如果以上都不匹配，返回原始字符串（例如，Ethereum 地址）
    return value

def replace_args_with_values(function_map, variables_map):
    for func_name, func_info in function_map.items():
        args = func_info['args']
        caller = func_info['caller']
        
        # 替换函数参数为实际值
        updated_args = [parse_value(variables_map.get(arg, arg)) for arg in args]

        # 获取调用者的地址和私钥
        caller_address = parse_value(variables_map.get(caller, caller))
        caller_private_key = parse_value(variables_map.get(f"{caller}_private_key", None))

        # 检查该函数是否是 payable 函数
        payable_func = has_payable(func_name)
        if not payable_func:
            # 更新 map 中的内容
            function_map[func_name] = {
                'args': updated_args,
                'caller': caller_address,
                'caller_private_key': caller_private_key,
                'msg_value': -1
            }
        else:
            msg_value = parse_value(variables_map.get(f"{payable_func}_msg_value", -1))
            print("payable_func = ", payable_func, "msg_value = ", msg_value)
            function_map[func_name] = {
                'args': updated_args,
                'caller': caller_address,
                'caller_private_key': caller_private_key,
                'msg_value': msg_value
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
                # print("parts[3] = ", parts[3])
                
                # 去除'must('及其后的内容
                function_part = parts[3].strip()
                if function_part.startswith("must("):
                    function_part = function_part[5:-1]  # 去掉'must('和最后的')'
                
                function_info = function_part.split('(')
                index_to_function_name[index] = function_info[0].strip()
                index += 1
    return index_to_function_name


# 输入查询地址、合约列表、权重列表
# 返回换算到第一个合约代币的实际余额
def get_payoff(balance_owner,contract_list,exchange_rate_list):
    balance_list = []
    # balance_count = get_address_balance(balance_owner)
    balance_count = 0
    for i in range(len(contract_list)):
        balance = contracts[contract_list[i]].caller.balanceOf(balance_owner)
        balance_list.append(balance)
    for i in range(len(balance_list)):
        balance_count += balance_list[i]*exchange_rate_list[i]
    # print("balance_list = ",balance_list)
    return balance_count
    # return get_address_balance(balance_owner)/10**18


def get_address_balance(wallet_address):
    # 验证地址格式
    if not w3.is_address(wallet_address):
        print(f"Invalid wallet address: {wallet_address}")
        exit()

    # 查询余额（单位是 wei）
    balance_wei = w3.eth.get_balance(wallet_address)

    # 将 wei 转换为以太币 (Ether)
    # balance_ether = w3.from_wei(balance_wei, 'ether')
    # print(f"Wallet balance: {balance_ether} ETH")
    return float(balance_wei)



def call_functions(func_name, msg_sender, private_key,value, *func_args):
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
        call_function = contract_function.build_transaction({"chainId": Chain_id,
                                                             "from": msg_sender,
                                                             "nonce": nonce,
                                                             "value": value*10**18})
        # Sign transaction
        signed_tx = w3.eth.account.sign_transaction(call_function, private_key=private_key)

        # Send transaction
        send_tx = w3.eth.send_rawTransaction(signed_tx.rawTransaction)

        # Wait for transaction receipt
        tx_receipt = w3.eth.wait_for_transaction_receipt(send_tx)
        
        snapshot_id = create_snapshot()
        
        return snapshot_id
    
    except Exception as e:
        # print(f"Fail:An exception occurred while executing the function {func_name}: {e}")
        return False



# first case "Vether.approve":["Vader.upgrade"]
# print("vader upgrade:")
# # transfer有0.1%的手续费
execute_and_save_snapshot("Vether.transfer",deployer[0],deployer[1],*[receiver[0],1001])
# print("Vether balance after transfer = ",contracts["Vether"].functions.balanceOf(receiver[0]).call(),"\n")
# execute_and_save_snapshot("Vether.approve",receiver[0],receiver[1],*[deployed_Contract_Address["Vader"],10000000000000000000000])
# execute_and_save_snapshot("Vader.upgrade",receiver[0],receiver[1],*[999])
# print("Vader total supply after upgarade = ",contracts["Vader"].functions.totalSupply().call(),"\n")
# print("Vether balance after upgarade = ",contracts["Vether"].functions.balanceOf(receiver[0]).call(),"\n")

# execute_and_save_snapshot("Vader.approve",receiver[0],receiver[1],*[deployer[0],100])
# execute_and_save_snapshot("Vader.transferFrom",deployer[0],deployer[1],*[receiver[0],deployer[0],100])
# print("Vader balance of receiver after transferFrom = ",contracts["Vader"].functions.balanceOf(receiver[0]).call(),"\n")
# print("Vader balance of deployer after transferFrom = ",contracts["Vader"].functions.balanceOf(deployer[0]).call(),"\n")

# execute_and_save_snapshot("Vader.transferTo",receiver[0],receiver[1],*[deployer[0],100])
# print("Vader balance of deployer after transferTo = ",contracts["Vader"].functions.balanceOf(deployer[0]).call(),"\n")

# execute_and_save_snapshot("Vader.approve",deployer[0],deployer[1],*[receiver[0],100])
# print("Vader allowance of deployer after approve = ",contracts["Vader"].functions.allowance(deployer[0],receiver[0]).call(),"\n")
# execute_and_save_snapshot("Vader.burnFrom",receiver[0],receiver[1],*[deployer[0],100])
# print("Vader balance of deployer after burnFrom = ",contracts["Vader"].functions.balanceOf(deployer[0]).call(),"\n")

# execute_and_save_snapshot("Vader.burn",deployer[0],deployer[1],*[100])
# print("Vader balance of deployer after burn = ",contracts["Vader"].functions.balanceOf(deployer[0]).call(),"\n")

print("DAO functions:\n")
execute_and_save_snapshot("Vader.setParams",deployer[0],deployer[1],*[1,1])
print("Vader secondsPerEra = ",contracts["Vader"].functions.secondsPerEra().call(),"\n")
print("Vader emissionCurve = ",contracts["Vader"].functions.emissionCurve().call(),"\n")

execute_and_save_snapshot("Vader.setRewardAddress",deployer[0],deployer[1],*[deployed_Contract_Address["USDV"]])
print("Vader rewardAddress = ",contracts["Vader"].functions.rewardAddress().call(),"\n")

print("Vader before change DAO = ",contracts["Vader"].functions.DAO().call(),"\n")
execute_and_save_snapshot("Vader.changeDAO",deployer[0],deployer[1],*[boy[0]])
print("Vader after change DAO = ",contracts["Vader"].functions.DAO().call(),"\n")

print("Vader before DAO start emitting = ",contracts["Vader"].functions.emitting().call(),"\n")
execute_and_save_snapshot("Vader.flipEmissions",boy[0],boy[1],*[])
print("Vader after DAO start emitting = ",contracts["Vader"].functions.emitting().call(),"\n")
print("Vader getDailyEmission = ",contracts["Vader"].functions.getDailyEmission().call(),"\n")

# print("Balance of rewardAddress before transfer = ",contracts["Vader"].functions.balanceOf(deployed_Contract_Address["USDV"]).call(),"\n")
# execute_and_save_snapshot("Vader.transfer",receiver[0],receiver[1],*[deployer[0],300])
# execute_and_save_snapshot("Vader.transfer",receiver[0],receiver[1],*[deployer[0],100])
# execute_and_save_snapshot("Vader.transfer",deployer[0],deployer[1],*[receiver[0],1])
# print("Balance of rewardAddress after transfer = ",contracts["Vader"].functions.balanceOf(deployed_Contract_Address["USDV"]).call(),"\n")
# print("current Era after transfer = ",contracts["Vader"].functions.currentEra().call(),"\n")
# print("Vader getDailyEmission after transfer = ",contracts["Vader"].functions.getDailyEmission().call(),"\n")

# print("the Vether Balance of deployer = ",contracts["Vether"].functions.balanceOf(deployer[0]).call(),"\n")
# execute_and_save_snapshot("Vether.approve",deployer[0],deployer[1],*[deployed_Contract_Address["Vader"],200000])
# execute_and_save_snapshot("Vader.upgrade",deployer[0],deployer[1],*[200000])
# execute_and_save_snapshot("Vader.setParams",boy[0],boy[1],*[1,1])
# execute_and_save_snapshot("Vader.transfer",deployer[0],deployer[1],*[receiver[0],100])
# print("Vader feeOnTransfer = ",contracts["Vader"].functions.feeOnTransfer().call(),"\n")