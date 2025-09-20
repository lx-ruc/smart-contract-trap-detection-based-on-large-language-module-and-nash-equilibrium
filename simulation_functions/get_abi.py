import os
import json

def get_abi(other_dirs):
    # C8 ABI base
    # base_dir = ['/Users/lixin/subgameEQ/Web3Bugs/contracts/8/nftx-protocol-v2/artifacts/contracts/solidity']
    # C57 ABI base
    # base_dir = ['/Users/lixin/subgameEQ/Web3Bugs/contracts/57/ibbtc/artifacts/contracts/Core.sol']
    # BecToken ABI base
    base_dir = ["/Users/lixin/subgameEQ/artifacts/contracts/defi.sol"]
    # C5 ABI base
    # base_dir = ['/Users/lixin/subgameEQ/Web3Bugs/contracts/5/vader-protocol/contracts']
    # C10 ABI base
    # base_dir = ['/Users/lixin/subgameEQ/Web3Bugs/contracts/10/contracts/artifacts/contracts']
    # Bancor base
    # base_dir = ['/Users/lixin/subgameEQ/artifacts/contracts/Bancor.sol/XBPToken.json']
    # Token base
    # base_dir = ['/Users/lixin/subgameEQ/artifacts/contracts/Token.sol/Token.json']
    for other_dir in other_dirs:
        base_dir.append(other_dir)
    # print('base_dir',base_dir)
    abi_dict = {}
    for _dir in base_dir:
        # 遍历 base_dir 文件夹下的所有文件夹和文件
        for root, dirs, files in os.walk(_dir):
            # 判断当前文件夹是否是 Solidity 文件夹（以 .sol 结尾）
            if root.endswith(".sol"):
                for file in files:
                    # 如果文件是 .json 文件，则读取其内容
                    if file.endswith(".json") and file.count('.') == 1:                            
                        # 构造 JSON 文件的完整路径
                        json_file_path = os.path.join(root, file)
                        # 读取并解析 ABI
                        with open(json_file_path, 'r') as abi_file:
                            contract_abi = json.load(abi_file)
                            file = file.split('.')[0]
                            abi_dict[file] = contract_abi['abi']
    return abi_dict
