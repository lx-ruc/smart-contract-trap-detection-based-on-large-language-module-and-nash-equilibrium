from simulation_functions.snapshot_map import *
from web3 import Web3
import json
import re
zeroAddr = "0x0000000000000000000000000000000000000000";

# 连接到本地的 Hardhat 节点
w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:7545"))
# print(2**255)
# print(0x000000000000000000000000000000000000000000000000000000000000001b)
# print(0x7000000000000000000000000000000000000000000000000000000000000001)
# print(0x8fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff)

# 调用allocateTokens函数，给deployer和student分配100个token
# execute_and_save_snapshot("allocateTokens","0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266","0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80",["0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266","0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC"],[100,100])
# 调用transfer函数，从deployer转移10个token到student
# execute_and_save_snapshot("transfer", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80","0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266",10)

# execute_and_save_snapshot("getReserves", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80")
# execute_and_save_snapshot("decimals", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80")
# execute_and_save_snapshot("totalSupply", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80")
# execute_and_save_snapshot("transfer", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80","0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80",100)
# execute_and_save_snapshot("transfer_test", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80","0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266",2)
# execute_and_save_snapshot("receive", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80")

# execute_and_save_snapshot("upgrade", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80","0xDc64a140Aa3E981100a9becA4E685f962f0cF6C9")
# execute_and_save_snapshot("approve", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80","0xDc64a140Aa3E981100a9becA4E685f962f0cF6C9",100)
# execute_and_save_snapshot("upgrade", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80","0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266")
# execute_and_save_snapshot("upgrade", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80","0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266")
# execute_and_save_snapshot("upgrade", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80","0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266")
# execute_and_save_snapshot("upgrade", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80","0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266")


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
        send_tx = w3.eth.send_raw_transaction(signed_tx.rawTransaction)

        # Wait for transaction receipt
        tx_receipt = w3.eth.wait_for_transaction_receipt(send_tx)
        
        snapshot_id = create_snapshot()
        
        return snapshot_id
    
    except Exception as e:
        # print(f"Fail:An exception occurred while executing the function {func_name}: {e}")
        return False
    
# call_functions("depositFunds","0x70997970C51812dc3A010C7d01b50e0d17dc79C8","0x59c6995e998f97a5a0044966f0945389dc9e86dae88c7a8412f4603b6b78690d",100)
# call_functions("setAsset","0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266","0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80",100,"asset",False)
# call_functions("purchaseAsset","0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC","0x5de4111afa1a4b94908f83103eb1f1706367c2e68ca870fc3fb9a804cdab365a",100,"asset")
# execute_and_save_snapshot("sellAssetAndReceiveETH","0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC","0x5de4111afa1a4b94908f83103eb1f1706367c2e68ca870fc3fb9a804cdab365a","asset")
# execute_and_save_snapshot("setExchangeRate","0x70997970C51812dc3A010C7d01b50e0d17dc79C8","0x59c6995e998f97a5a0044966f0945389dc9e86dae88c7a8412f4603b6b78690d",100)

# execute_and_save_snapshot("enableTrading","0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266","0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80",True)
# call_functions("addLiquidity","0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266","0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80",1000000000000000000000,4)
# before_snap_id = create_snapshot()
# before_buy_token = get_address_balance("0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC")
# print("before_buy_token = ",before_buy_token)
# after_snap_id = create_snapshot()
# buy_tokens(msg_sender="0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC",private_key="0x5de4111afa1a4b94908f83103eb1f1706367c2e68ca870fc3fb9a804cdab365a",value=10000000000000000000)
# after_buy_token = get_address_balance("0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC")
# print("after_buy_token = ",after_buy_token)
# revert_to_snapshot(after_snap_id)
# after_revert = get_address_balance("0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC")
# print("after_revert = ",after_revert)


# execute_and_save_snapshot("transfer","0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC","0x5de4111afa1a4b94908f83103eb1f1706367c2e68ca870fc3fb9a804cdab365a","0x5FbDB2315678afecb367f032d93F642f64180aa3",10000000000)
# execute_and_save_snapshot("removeLiquidity","0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266","0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80")
# 查询余额（以 Wei 为单位）
# deployer_balance_wei = w3.eth.get_balance("0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266")



# 将 Wei 转换为 ETH
# deployer_balance_eth = w3.from_wei(deployer_balance_wei, 'ether')

# print(f"deployer的余额为: {deployer_balance_eth} ETH")

# payoff = get_payoff("0x5FbDB2315678afecb367f032d93F642f64180aa3")
# print("payoff = ", payoff)

# 查询余额（以 Wei 为单位）
# receiver_balance_wei = w3.eth.get_balance("0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC")

# 将 Wei 转换为 ETH
# receiver_balance_eth = w3.from_wei(receiver_balance_wei, 'ether')

# print(f"receiver的余额为: {receiver_balance_eth} ETH")

# gas_price = w3.eth.gas_price
# print(f"Current Gas Price: {w3.from_wei(gas_price, 'gwei')} Gwei")

# def remove_payable(input_string):
#     if 'payable' in input_string:
#         return input_string.replace('payable', '')  # 替换掉 'payable'
#     return False

# print(remove_payable('function_payable'))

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
    
# balance_ether = get_address_balance("0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC")
# print("balance_ether = ", balance_ether)

# LoanToken 只有三个函数
# execute_and_save_snapshot("totalSupply", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80")
# execute_and_save_snapshot("balanceOf", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80","0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266")
# execute_and_save_snapshot("allowance", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80","0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266","0x70997970C51812dc3A010C7d01b50e0d17dc79C8")

# TrcToken
execute_and_save_snapshot("addMinter", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80","0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266")
execute_and_save_snapshot("mint", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80","0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266",1000)

# execute_and_save_snapshot("approve", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80","0x70997970C51812dc3A010C7d01b50e0d17dc79C8",100)
# execute_and_save_snapshot("burn", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80",10)
# execute_and_save_snapshot("allowance", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80","0x70997970C51812dc3A010C7d01b50e0d17dc79C8",10)
# execute_and_save_snapshot("burnFrom", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80","0x70997970C51812dc3A010C7d01b50e0d17dc79C8",10)
# execute_and_save_snapshot("transfer", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80","0x70997970C51812dc3A010C7d01b50e0d17dc79C8",10)
# execute_and_save_snapshot("transferFrom", "0x70997970C51812dc3A010C7d01b50e0d17dc79C8", "0x59c6995e998f97a5a0044966f0945389dc9e86dae88c7a8412f4603b6b78690d","0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266","0x70997970C51812dc3A010C7d01b50e0d17dc79C8",10)
# execute_and_save_snapshot("balanceOf", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80","0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266")
execute_and_save_snapshot("acquire", "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80",zeroAddr)