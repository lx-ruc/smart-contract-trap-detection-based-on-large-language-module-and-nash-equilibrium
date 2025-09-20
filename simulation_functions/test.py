from web3 import Web3
import json
import re
from get_abi import *
# 连接到本地的 Hardhat 节点
w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:8545"))

# 检查是否成功连接
if w3.is_connected():
    print("Connected to Hardhat!")
else:
    print("Failed to connect.")


# balance = w3.eth.get_balance("0x70997970C51812dc3A010C7d01b50e0d17dc79C8")
# print("balance : ", balance / (10 ** 18), "ETH")

contract_addrress = "0xa513E6E4b8f2a923D98304ec87F64353C4D5C853"

deployer = ["0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266","0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"]

receiver = ["0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC","0x5de4111afa1a4b94908f83103eb1f1706367c2e68ca870fc3fb9a804cdab365a"]

boy = ["0x15d34AAf54267DB7D7c367839AAf71A00a2C6A65","0x47e179ec197488593b187f80a00eb0da91f1b9d0b13f8733639f19c30a34926a"]

address_map = {
    "deployer": deployer[0],
    "receiver": receiver[0]
}


# 要确保部署时写入deployed_Contract_Address的合约名与abi文件名一致
# 批量获取ABI,把额外获取的路径作为一个列表传入
# contract_name:contract_abi
contract_abis = get_abi(["/Users/lixin/subgameEQ/Web3Bugs/contracts/8/nftx-protocol-v2/artifacts/contracts/solidity/testing","/Users/lixin/subgameEQ/Web3Bugs/contracts/8/nftx-protocol-v2/artifacts/contracts/solidity/token"])
# print("abi = ",contract_abi)
# 获取已部署的合约地址
# json_file_path = 'deployed_Contract_Address.json'
json_file_path = '/Users/lixin/subgameEQ/Web3Bugs/contracts/8/nftx-protocol-v2/deployed_contracts_address.json'

# 读取 JSON 文件
with open(json_file_path, 'r') as file:
    deployed_Contract_Address = json.load(file)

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
    if contract_name[0] not in used_abis:
        used_abis[contract_name[0]] = contract_abis[contract_name[0]]
    
    if len(contract_name) == 1:
        contract_name = contract_name[0]
        contracts[contract_name] = w3.eth.contract(address=deployed_Contract_Address[contract_name], abi=contract_abis[contract_name])
    elif len(contract_name) == 2:
        contracts[contract_var_name] = w3.eth.contract(address=deployed_Contract_Address[contract_var_name], abi=contract_abis[contract_name[0]])
    else:
        raise Exception("Error: Invalid contract name")
    
# for key in used_abis:
#     print("key = ",key)
    
# print("type = ",type(abis))

function_graph = {
  "NFTXVaultUpgradeable_vault.setVaultFeatures": ["NFTXVaultUpgradeable_vault.mint", "NFTXVaultUpgradeable_vault.redeem"],
  "NFTXVaultUpgradeable_vault.mint": ["NFTXVaultUpgradeable_vault.redeem"],
  "NFTXVaultUpgradeable_vault.redeem": [],
  "NFTXVaultUpgradeable_vault.setFees": ["NFTXVaultUpgradeable_vault.approve"],
  "NFTXVaultUpgradeable_vault.approve":["NFTXLPStaking.deposit"],
  "NFTXLPStaking.deposit": ["NFTXLPStaking.claimRewards"],
  "NFTXLPStaking.claimRewards": [],
  "NFTXLPStaking.withdraw": [],
  "ERC721.transferFrom": [],
  "ERC721.approve": []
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
#     print("abi = ",abi,"function = ",function)

function_keys = list(function_graph.keys())
filtered_data = {}

# with open("function_abis.json","w") as file:
#     json.dump(used_abis, file,indent=4)

print("contractAbi_function = ",contractAbi_function)

# print("used_abis = ",used_abis)

for contract, functions in contractAbi_function.items():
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


    
# print("filtered_data = ",filtered_data)

with open("function_abis.json","w") as file:
    json.dump(filtered_data, file)

# raise Exception("length of used_abis = ",len(used_abis))

# print("contract_abis[MockStakingProvider] = ",contract_abis["MockStakingProvider"])
# print("contracts = ",contracts)

# contract = contracts["NFTXLPStaking"]


# with open('artifacts/contracts/solidity/NFTXLPStaking.sol/NFTXLPStaking.json', 'r') as abi_file:
#     contract_abi = json.load(abi_file)
#     contract_abi = contract_abi['abi']
    
    
# with open('artifacts/contracts/solidity/NFTXVaultFactoryUpgradeable.sol/NFTXVaultFactoryUpgradeable.json', 'r') as abi_file:
#     contract_abi = json.load(abi_file)
#     contract_abi = contract_abi['abi']
    
# contract = w3.eth.contract(address=contract_addrress, abi=contract_abi)

# print("contract_addrress = ",contract_addrress)
# print("deployed_Contract_Address[_contract] = ",deployed_Contract_Address["NFTXLPStaking"])
# print("contract_abi == contract_abis[NFTXLPStaking] = ",contract_abis["NFTXLPStaking"] == contract_abi)

# print("contract = ",contract)
# print("contracts[NFTXLPStaking] = ",contracts["NFTXLPStaking"])
# print("contract = ",contract)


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
    print("revert_to_snapshot snap_id = ",snapshot_id)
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

def execute_and_save_snapshot(contranc_funcname, msg_sender, private_key, *func_args):
    contranct_name_and_funcname = contranc_funcname.split(".")
    func_name = contranct_name_and_funcname[1]
    contract_name = contranct_name_and_funcname[0]
    # print("contract_name = ", contract_name)
    
    contract = contracts[contract_name]
    
    global function_map
    try:
        # 将所有字符串类型的参数解析为适当的类型
        parsed_args = [arg if isinstance(arg, (int, float, bool ,list)) else parse_arg(arg) for arg in func_args]
        # parsed_args = func_args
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
            # Initialize the chain ID for replay protection
            Chain_id = w3.eth.chain_id
            # print("func_name = ", func_name)
            # print("args = ", parsed_args)
            # Dynamically get the contract function
            contract_function = getattr(contract.functions, func_name)(*parsed_args)
            # print("contract_function = ", contract_function)
            # Build the transaction
            call_function = contract_function.build_transaction({"chainId": Chain_id,
                                                                 "from": msg_sender,
                                                                 "nonce": nonce
                                                                 })
            # Sign transaction
            signed_tx = w3.eth.account.sign_transaction(call_function, private_key=private_key)

            # print("signed_tx = ",signed_tx)
            # Send transaction
            send_tx = w3.eth.send_raw_transaction(signed_tx.rawTransaction)

            
            # Wait for transaction receipt
            tx_receipt = w3.eth.wait_for_transaction_receipt(send_tx)
            
            # print("tx_receipt = ",tx_receipt["logs"])
            
            # print(f"实际 Gas 使用: {tx_receipt['gasUsed']}")
            snapshot_id = create_snapshot()
            
            return snapshot_id
        else:
            nonce = w3.eth.get_transaction_count(msg_sender)
            # Initialize the chain ID for replay protection
            Chain_id = w3.eth.chain_id
            # print("payable_func = ", payable_func)
            # print("args = ", parsed_args)
            # Dynamically get the contract function
            contract_function = getattr(contract.functions, payable_func)(*parsed_args)
            # print("contract_function = ", contract_function)
            # Build the transaction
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
        payable_func = has_payable(func_name)
        if not payable_func:
            # 更新 map 中的内容
            function_map[func_name] = {
                'args': updated_args,
                'caller': caller_address,
                'caller_private_key': caller_private_key,
                'msg_value':-1
            }
        else:
            msg_value = variables_map[payable_func + "_msg_value"]
            print("payable_func = ",payable_func,"msg_value = ",msg_value)
            function_map[func_name] = {
                'args': updated_args,
                'caller': caller_address,
                'caller_private_key': caller_private_key,
                'msg_value':msg_value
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

def get_address_balance(wallet_address):
    # 验证地址格式
    if not w3.is_address(wallet_address):
        print(f"Invalid wallet address: {wallet_address}")
        exit()

    # 查询余额（单位是 wei）
    balance_wei = w3.eth.get_balance(wallet_address)

    # 将 wei 转换为以太币 (Ether)
    balance_ether = w3.from_wei(balance_wei, 'ether')
    # print(f"Wallet balance: {balance_ether} ETH")
    return float(balance_ether)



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
    

def get_address_balance(wallet_address):
    # 验证地址格式
    if not w3.is_address(wallet_address):
        # print(f"Invalid wallet address: {wallet_address}")
        exit()

    # 查询余额（单位是 wei）
    balance_wei = w3.eth.get_balance(wallet_address)

    # 将 wei 转换为以太币 (Ether)
    balance_ether = w3.from_wei(balance_wei, 'ether')

    # print(f"Balance of {wallet_address}: {balance_wei} wei ({balance_ether} ether)")
    return balance_ether

# 动态加载合约
def load_vault_contract(contranc_funcname, msg_sender, private_key,load_contract_name, abi_file_name,*func_args):
    contranct_name_and_funcname = contranc_funcname.split(".")
    func_name = contranct_name_and_funcname[1]
    contract_name = contranct_name_and_funcname[0]
    
    contract = contracts[contract_name]
    global function_map
    
    # 将所有字符串类型的参数解析为适当的类型
    parsed_args = [arg if isinstance(arg, (int, float, bool ,list)) else parse_arg(arg) for arg in func_args]
    # parsed_args = func_args
    print("funcname = ", func_name)
    payable_func = has_payable(func_name)
    print("payable_func = ", payable_func)
    
    if not payable_func:
        nonce = w3.eth.get_transaction_count(msg_sender)
        # Initialize the chain ID for replay protection
        Chain_id = w3.eth.chain_id
        print("func_name = ", func_name)
        print("args = ", parsed_args)
        # Dynamically get the contract function
        contract_function = getattr(contract.functions, func_name)(*parsed_args)
        print("contract_function = ", contract_function)
        # Build the transaction
        call_function = contract_function.build_transaction({"chainId": Chain_id,
                                                                "from": msg_sender,
                                                                "nonce": nonce
                                                                })
        # Sign transaction
        signed_tx = w3.eth.account.sign_transaction(call_function, private_key=private_key)

        # print("signed_tx = ",signed_tx)
        # Send transaction
        send_tx = w3.eth.send_raw_transaction(signed_tx.rawTransaction)

        
        # Wait for transaction receipt
        tx_receipt = w3.eth.wait_for_transaction_receipt(send_tx)
        
        # 获取事件
        logs = contract.events.NewVault().process_receipt(tx_receipt)
        print("logs = ",logs)
        
        vault_id = logs[0]['args']['vaultId']
        print("vault_id = ",vault_id)
        
        vault_address = contract.functions.vault(vault_id).call()
        print("vault_address = ",vault_address)
        
        abi = contract_abis[abi_file_name]
        
        if load_contract_name in contracts:
            raise ValueError(f"Contract {load_contract_name} already loaded")
        
        contracts[load_contract_name] = w3.eth.contract(address=vault_address, abi=abi)
        print("load_contract_name = ",load_contract_name)
        print("contracts[load_contract_name] = ",contracts[load_contract_name])
        
        
        new_key_value = {load_contract_name: vault_address}

        file_path = "added_contracts_address.json"
        try:
            # 读取现有的 JSON 文件
            with open(file_path, "r") as file:
                data = json.load(file)
            
            # 添加新的键值对
            data.update(new_key_value)
            
            # 写入回文件
            with open(file_path, "w") as file:
                json.dump(data, file, indent=3)
            
            # print("新键值对已成功追加到文件中。")
        except FileNotFoundError:
            print(f"文件 {file_path} 不存在。")
        except json.JSONDecodeError:
            print("文件内容不是有效的 JSON。")
        except Exception as e:
            print(f"发生错误: {e}")
        
        return w3.eth.contract(address=vault_address, abi=abi)
    
def load_contract(contract_name, contract_address):
    abi = contract_abis[contract_name]
    if contract_name in contracts:
        raise ValueError(f"Contract {contract_name} already loaded")
    contracts[contract_name] = w3.eth.contract(address=contract_address, abi=abi)
    
    new_key_value = {contract_name: contract_address}

    file_path = "added_contracts_address.json"
    
    try:
        # 读取现有的 JSON 文件
        with open(file_path, "r") as file:
            data = json.load(file)
        
        # 添加新的键值对
        data.update(new_key_value)
        
        # 写入回文件
        with open(file_path, "w") as file:
            json.dump(data, file, indent=3)
        
    except FileNotFoundError:
        print(f"文件 {file_path} 不存在。")
    except json.JSONDecodeError:
        print("文件内容不是有效的 JSON。")
    except Exception as e:
        print(f"发生错误: {e}")
    
    return w3.eth.contract(address=contract_address, abi=abi)
    



# execute_and_save_snapshot("NFTXLPStaking.__NFTXLPStaking__init", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80","0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266")

# execute_and_save_snapshot("NFTXLPStaking.setNFTXVaultFactory", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80","0xCf7Ed3AccA5a467e9e704C703E8D87F634fB0Fc9")

# execute_and_save_snapshot("NFTXLPStaking.setStakingTokenProvider", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80","0xCf7Ed3AccA5a467e9e704C703E8D87F634fB0Fc9")

# execute_and_save_snapshot("NFTXLPStaking.addPoolForVault", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80",0)

# execute_and_save_snapshot("NFTXVaultFactoryUpgradeable.createVault", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80","CryptoPandas","PANDA",deployed_Contract_Address["ERC721"],False,True)

# execute_and_save_snapshot("NFTXLPStaking.deposit", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80",0,10)

# print(load_vault_contract("NFTXVaultFactoryUpgradeable.createVault","0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266","0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80","Vault","NFTXVaultFactoryUpgradeable","CryptoPandas","PANDA",deployed_Contract_Address["ERC721"],False,True))


# 动态部署一个合约Vault,合约的地址是在函数执行过程中获取的
# load_vault_contract("NFTXVaultFactoryUpgradeable.createVault",deployer[0],deployer[1],"Vault","NFTXVaultUpgradeable","CryptoPandas","PANDA",deployed_Contract_Address["ERC721"],False,True)

# 设置Vault的属性
execute_and_save_snapshot("NFTXVaultUpgradeable_vault.setVaultFeatures", deployer[0], deployer[1],True,True,True,True)
# 允许铸造和赎回
execute_and_save_snapshot("NFTXVaultUpgradeable_vault.enableMint", deployer[0], deployer[1])
execute_and_save_snapshot("NFTXVaultUpgradeable_vault.enableRedeem", deployer[0], deployer[1])
execute_and_save_snapshot("NFTXVaultUpgradeable_vault.enableDirectRedeem", deployer[0], deployer[1])
execute_and_save_snapshot("NFTXVaultUpgradeable_vault.enableSwap", deployer[0], deployer[1])

# 取出合约地址，新加载的合约地址在added_contracts_address.json文件中
# with open("added_contracts_address.json", 'r') as file:
#     added_contracts_address = json.load(file)

# 把ERC721从deployer的账户转到receiver账户，TokenId=2
print("1 erc721 balance = ",contracts["ERC721"].functions.balanceOf(receiver[0]).call())
execute_and_save_snapshot("ERC721.transferFrom", deployer[0],deployer[1],deployer[0],receiver[0],2)

# 授权TokenId=2的NFT，授权给Vault
print("2 erc721 balance = ",contracts["ERC721"].functions.balanceOf(receiver[0]).call())
execute_and_save_snapshot("ERC721.approve", receiver[0], receiver[1],deployed_Contract_Address["NFTXVaultUpgradeable_vault"],2)

# 铸造1个NFT，TokenId=2，amount=1
execute_and_save_snapshot("NFTXVaultUpgradeable_vault.mint", receiver[0], receiver[1],[2],[1])
print("3 erc721 balance = ",contracts["ERC721"].functions.balanceOf(receiver[0]).call())

# 查看receiver铸造后的Vault的余额
Vault_balance = contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(receiver[0]).call()
print("receiver Vault_balance  = ",Vault_balance)

# 设置fee
fee = 10**17
execute_and_save_snapshot("NFTXVaultUpgradeable_vault.setFee", receiver[0], receiver[1],fee,fee,0,0)

# 准备把Vault中的NFT转换成LP，需要先授权，然后再转换
deposit_bal = Vault_balance -100
vault_id = contracts["NFTXVaultUpgradeable_vault"].functions.vaultId().call()
print("vault_id = ",vault_id)
execute_and_save_snapshot("NFTXVaultUpgradeable_vault.approve", receiver[0], receiver[1],deployed_Contract_Address["NFTXLPStaking"],deposit_bal)

# 把NFT转换成LP
execute_and_save_snapshot("NFTXLPStaking.deposit", receiver[0], receiver[1],vault_id,deposit_bal)
new_balance = contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(receiver[0]).call()
print("new_balance = ",new_balance)

# 获取rewardDistributionToken的地址
distToken = contracts["NFTXLPStaking"].functions.rewardDistributionToken(vault_id).call()
print("distToken = ",distToken)

# 加载一个新合约RewardDistributionTokenUpgradeable
# rewardDist = load_contract(contract_name= "RewardDistributionTokenUpgradeable", contract_address= distToken)
# print("rewardDist = ",rewardDist)

total = contracts["RewardDistributionTokenUpgradeable_rewardDist"].functions.totalSupply().call()
print("rewardDist totaltotalSupply = ",total)

receiver_rewards = contracts["IERC20Upgradeable_rewardToken"].functions.balanceOf(receiver[0]).call()
print("receiver rewards = ",receiver_rewards)

symbol = contracts["RewardDistributionTokenUpgradeable_rewardDist"].functions.symbol().call()
print("symbol = ",symbol)

# base = 10**18
# execute_and_save_snapshot("NFTXVaultUpgradeable_vault.approve", receiver[0], receiver[1],receiver[0],base+fee)
# execute_and_save_snapshot("NFTXVaultUpgradeable_vault.redeem", receiver[0], receiver[1],1,[2])

# base = 10**18
# fee = 10**17
# for i in range(0,19):
#     execute_and_save_snapshot("NFTXVaultUpgradeable_vault.approve", receiver[0], receiver[1],receiver[0],base+fee)
#     execute_and_save_snapshot("NFTXVaultUpgradeable_vault.redeem", receiver[0], receiver[1],1,[])


print("before mint 10 balance = ",contracts["ERC721"].functions.balanceOf(deployed_Contract_Address["NFTXVaultUpgradeable_vault"]).call())

for i in range(11,20,1):
    # print(i)
    execute_and_save_snapshot("ERC721.transferFrom", deployer[0],deployer[1],deployer[0],receiver[0],i)
    execute_and_save_snapshot("ERC721.approve", receiver[0], receiver[1],deployed_Contract_Address["NFTXVaultUpgradeable_vault"],i)
    execute_and_save_snapshot("NFTXVaultUpgradeable_vault.mint", receiver[0], receiver[1],[i],[1])
    
print("after mint 10 balance = ",contracts["ERC721"].functions.balanceOf(deployed_Contract_Address["NFTXVaultUpgradeable_vault"]).call())

execute_and_save_snapshot("NFTXVaultUpgradeable_vault.approve", deployer[0], deployer[1],deployed_Contract_Address["IERC20Upgradeable_rewardToken"],100)
execute_and_save_snapshot("NFTXLPStaking.receiveRewards", deployer[0], deployer[1],vault_id,1)

# distributeRewards
# execute_and_save_snapshot("RewardDistributionTokenUpgradeable.distributeRewards", receiver[0], receiver[1],1)
# receiver从rewardDist中取出rewardToken
balance1 = contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(receiver[0]).call()
print("before claimRewards balance = ",balance1)
print("vault_id = ",vault_id)
execute_and_save_snapshot("NFTXLPStaking.claimRewards", receiver[0], receiver[1],vault_id)
balance1 = contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(receiver[0]).call()
print("after claimRewards balance = ",balance1)



# 动态加载一个合约IERC20Upgradeable
# rewardToken = load_contract(contract_name="IERC20Upgradeable", contract_address=distToken)
# balance2 = rewardToken.functions.balanceOf(receiver[0]).call()
# print("rewardToken balance = ",balance2)

# balance3 = rewardToken.functions.balanceOf(receiver[0]).call()
# print("rewardToken_balance  = ",balance3)

# approve没有成功
# execute_and_save_snapshot("IERC20Upgradeable.approve", receiver[0],deployed_Contract_Address["NFTXLPStaking"],balance3)
# execute_and_save_snapshot("NFTXLPStaking.withdraw", receiver[0], receiver[1],vault_id,1)

# balance4 = contracts["Vault"].functions.balanceOf(receiver[0]).call()
# print("withdraw balance = ",balance4)

# execute_and_save_snapshot("Vault.setFees", deployer[0],deployer[1],10**17,10**17,0,0)

# token_ids = [9,10,11]

# for token_id in token_ids:
#     execute_and_save_snapshot("ERC721.transferFrom", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80","0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266",boy[0],token_id)
#     execute_and_save_snapshot("ERC721.approve", boy[0], boy[1],added_contracts_address["Vault"],token_id)

# execute_and_save_snapshot("Vault.mint", boy[0], boy[1],token_ids,[1 for i in range(len(token_ids))])

# execute_and_save_snapshot("Vault.approve", receiver[0], receiver[1],receiver[0],10**18)

# execute_and_save_snapshot("Vault.redeem", receiver[0], receiver[1],1,[2])

# execute_and_save_snapshot("Vault.approve", boy[0], boy[1],boy[0],3*10**18)

# execute_and_save_snapshot("Vault.redeem", boy[0], boy[1],3,[9,10,11])

# execute_and_save_snapshot("Vault.balanceOf", receiver[0], receiver[1],deployer[0])

# execute_and_save_snapshot("Vault.vaultId", receiver[0], receiver[1])

# erc721bal = contracts["ERC721"].functions.balanceOf(receiver[0]).call()
# print("erc721bal = ",erc721bal)

# bal = contracts["Vault"].functions.balanceOf(receiver[0]).call()
# print("bal = ",bal)
# vaultId = contracts["Vault"].functions.vaultId().call()
# print("vaultId = ",vaultId)