from web3 import Web3
import json

# 连接到本地的 Hardhat 节点
w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:7545"))

# 检查是否成功连接
if w3.is_connected():
    print("Connected to Hardhat!")
else:
    print("Failed to connect.")
    
balance = w3.eth.get_balance("0x70997970C51812dc3A010C7d01b50e0d17dc79C8")
print("balance : ", balance / (10 ** 18), "ETH")

contract_addrress = "0x5FbDB2315678afecb367f032d93F642f64180aa3"
deployer_address = "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266"
student_address = "0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC"

# contract_abi = "[{\"constant\":true,\"inputs\":[],\"name\":\"name\",\"outputs\":[{\"name\":\"\",\"type\":\"string\"}],\"payable\":false,\"stateMutability\":\"view\",\"type\":\"function\"},{\"constant\":false,\"inputs\":[{\"name\":\"_spender\",\"type\":\"address\"},{\"name\":\"_value\",\"type\":\"uint256\"}],\"name\":\"approve\",\"outputs\":[{\"name\":\"\",\"type\":\"bool\"}],\"payable\":false,\"stateMutability\":\"nonpayable\",\"type\":\"function\"},{\"constant\":true,\"inputs\":[],\"name\":\"getBalance\",\"outputs\":[{\"name\":\"\",\"type\":\"uint256\"}],\"payable\":false,\"stateMutability\":\"view\",\"type\":\"function\"},{\"constant\":true,\"inputs\":[],\"name\":\"totalSupply\",\"outputs\":[{\"name\":\"\",\"type\":\"uint256\"}],\"payable\":false,\"stateMutability\":\"view\",\"type\":\"function\"},{\"constant\":false,\"inputs\":[{\"name\":\"_from\",\"type\":\"address\"},{\"name\":\"_to\",\"type\":\"address\"},{\"name\":\"_value\",\"type\":\"uint256\"}],\"name\":\"transferFrom\",\"outputs\":[{\"name\":\"\",\"type\":\"bool\"}],\"payable\":false,\"stateMutability\":\"nonpayable\",\"type\":\"function\"},{\"constant\":true,\"inputs\":[],\"name\":\"decimals\",\"outputs\":[{\"name\":\"\",\"type\":\"uint8\"}],\"payable\":false,\"stateMutability\":\"view\",\"type\":\"function\"},{\"constant\":false,\"inputs\":[],\"name\":\"unpause\",\"outputs\":[],\"payable\":false,\"stateMutability\":\"nonpayable\",\"type\":\"function\"},{\"constant\":true,\"inputs\":[],\"name\":\"version\",\"outputs\":[{\"name\":\"\",\"type\":\"string\"}],\"payable\":false,\"stateMutability\":\"view\",\"type\":\"function\"},{\"constant\":true,\"inputs\":[],\"name\":\"paused\",\"outputs\":[{\"name\":\"\",\"type\":\"bool\"}],\"payable\":false,\"stateMutability\":\"view\",\"type\":\"function\"},{\"constant\":true,\"inputs\":[{\"name\":\"_owner\",\"type\":\"address\"}],\"name\":\"balanceOf\",\"outputs\":[{\"name\":\"balance\",\"type\":\"uint256\"}],\"payable\":false,\"stateMutability\":\"view\",\"type\":\"function\"},{\"constant\":false,\"inputs\":[{\"name\":\"_receivers\",\"type\":\"address[]\"},{\"name\":\"_value\",\"type\":\"uint256\"}],\"name\":\"batchTransfer\",\"outputs\":[{\"name\":\"\",\"type\":\"bool\"}],\"payable\":false,\"stateMutability\":\"nonpayable\",\"type\":\"function\"},{\"constant\":false,\"inputs\":[],\"name\":\"pause\",\"outputs\":[],\"payable\":false,\"stateMutability\":\"nonpayable\",\"type\":\"function\"},{\"constant\":true,\"inputs\":[],\"name\":\"owner\",\"outputs\":[{\"name\":\"\",\"type\":\"address\"}],\"payable\":false,\"stateMutability\":\"view\",\"type\":\"function\"},{\"constant\":true,\"inputs\":[],\"name\":\"symbol\",\"outputs\":[{\"name\":\"\",\"type\":\"string\"}],\"payable\":false,\"stateMutability\":\"view\",\"type\":\"function\"},{\"constant\":false,\"inputs\":[{\"name\":\"_to\",\"type\":\"address\"},{\"name\":\"_value\",\"type\":\"uint256\"}],\"name\":\"transfer\",\"outputs\":[{\"name\":\"\",\"type\":\"bool\"}],\"payable\":false,\"stateMutability\":\"nonpayable\",\"type\":\"function\"},{\"constant\":true,\"inputs\":[{\"name\":\"_owner\",\"type\":\"address\"},{\"name\":\"_spender\",\"type\":\"address\"}],\"name\":\"allowance\",\"outputs\":[{\"name\":\"remaining\",\"type\":\"uint256\"}],\"payable\":false,\"stateMutability\":\"view\",\"type\":\"function\"},{\"constant\":false,\"inputs\":[{\"name\":\"newOwner\",\"type\":\"address\"}],\"name\":\"transferOwnership\",\"outputs\":[],\"payable\":false,\"stateMutability\":\"nonpayable\",\"type\":\"function\"},{\"inputs\":[],\"payable\":false,\"stateMutability\":\"nonpayable\",\"type\":\"constructor\"},{\"payable\":false,\"stateMutability\":\"nonpayable\",\"type\":\"fallback\"},{\"anonymous\":false,\"inputs\":[],\"name\":\"Pause\",\"type\":\"event\"},{\"anonymous\":false,\"inputs\":[],\"name\":\"Unpause\",\"type\":\"event\"},{\"anonymous\":false,\"inputs\":[{\"indexed\":true,\"name\":\"previousOwner\",\"type\":\"address\"},{\"indexed\":true,\"name\":\"newOwner\",\"type\":\"address\"}],\"name\":\"OwnershipTransferred\",\"type\":\"event\"},{\"anonymous\":false,\"inputs\":[{\"indexed\":true,\"name\":\"owner\",\"type\":\"address\"},{\"indexed\":true,\"name\":\"spender\",\"type\":\"address\"},{\"indexed\":false,\"name\":\"value\",\"type\":\"uint256\"}],\"name\":\"Approval\",\"type\":\"event\"},{\"anonymous\":false,\"inputs\":[{\"indexed\":true,\"name\":\"from\",\"type\":\"address\"},{\"indexed\":true,\"name\":\"to\",\"type\":\"address\"},{\"indexed\":false,\"name\":\"value\",\"type\":\"uint256\"}],\"name\":\"Transfer\",\"type\":\"event\"}]"


with open('/Users/lixin/subgameEQ/artifacts/contracts/defi.sol/BecToken.json', 'r') as abi_file:
    contract_abi = json.load(abi_file)
    contract_abi = contract_abi['abi']
    


contract = w3.eth.contract(address=contract_addrress, abi=contract_abi)


# # 指定交易发送者的地址和私钥
# owner_address = "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266"
# private_key = "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"

# 指定 _spender 和 _value
spender_address = "0x70997970C51812dc3A010C7d01b50e0d17dc79C8"
value = 200

# 创建一个 EVM 快照
def create_snapshot():
    snapshot_id = w3.provider.make_request("evm_snapshot", [])['result']
    print(f"Snapshot created with ID: {snapshot_id}")
    return snapshot_id

# # 回滚到之前创建的快照
def revert_to_snapshot(snapshot_id):
    result = w3.provider.make_request("evm_revert", [snapshot_id])
    print("result = ",result)
    
    if result["result"]:
        print(f"Reverted to snapshot {snapshot_id}")
    else:
        print(f"Failed to revert to snapshot {snapshot_id}")
        
        
        
def test_revert():
    balance = contract.caller({'from': deployer_address}).getBalance()
    
    print("deployer_address_balance = ",balance)
    contract.caller({'from': deployer_address}).transfer(student_address,value)
    
    snapshot_id = create_snapshot() 
    
    
    nonce = w3.eth.get_transaction_count(deployer_address)
    # initialize the chain id, we need it to build the transaction for replay protection
    Chain_id = w3.eth.chain_id
    
    # Call your function
    call_function = contract.functions.reviseBalance().build_transaction({"chainId": Chain_id, "from": deployer_address, "nonce": nonce})

    # Sign transaction
    signed_tx = w3.eth.account.sign_transaction(call_function, private_key=0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80)

    # Send transaction
    send_tx = w3.eth.send_raw_transaction(signed_tx.rawTransaction)

    # Wait for transaction receipt
    tx_receipt = w3.eth.wait_for_transaction_receipt(send_tx)
    
    revert_to_snapshot(snapshot_id)
    

    # print("reviseBalance : ", contract.caller({'from': deployer_address}).reviseBalance())
    print("after transfer balance : ", contract.caller({'from': deployer_address}).getBalance())



test_revert()