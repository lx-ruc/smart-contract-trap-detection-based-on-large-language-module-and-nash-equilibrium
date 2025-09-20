from snapshot_map import *

# 一个参与者收到的reward和他质押的代币数量、所有玩家质押的代币数量有关（totalsupply）
# reward = 当前玩家质押的代币数量/所有玩家质押的代币数量
# receiver和deployer各质押10000，则receiver最后会获得1/2 * 10000 = 5000的reward
# 奖励分发是从deployer的vault中扣除的，扣除的代币被转移到rewarddistribution合约中，然后由rewarddistribution合约发放

snap_shot_id = create_snapshot()
print("create snap shot id = ",snap_shot_id,"\n")
# print("deployed_Contract_Address = ",deployed_Contract_Address,"\n")
# function_key = "NFTXVaultUpgradeable_vault.setVaultFeatures"
# execute_and_save_snapshot(function_key, function_map[function_key]['caller'],function_map[function_key]['caller_private_key'],*function_map[function_key]['args'])

# 设置手续费，超过10**9有reward修正，只有deployer修正，receiver不修正，实在mint后产生的修正项
# execute_and_save_snapshot("NFTXVaultUpgradeable_vault.setFees", deployer[0],deployer[1],*[10**8,10**10,0,0])


# deployer铸造vault
# execute_and_save_snapshot("ERC721.approve", deployer[0],deployer[1],*["0x94099942864EA81cCF197E9D71ac53310b1468D8",1])
# execute_and_save_snapshot("NFTXVaultUpgradeable_vault.mint", deployer[0],deployer[1],*[[1],[1]])
# print("deployer's vault balance = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(deployer[0]).call(),"\n")


# deployer质押代币
# execute_and_save_snapshot("NFTXVaultUpgradeable_vault.approve", deployer[0],deployer[1],*["0xCf7Ed3AccA5a467e9e704C703E8D87F634fB0Fc9",1000000])
# execute_and_save_snapshot("NFTXLPStaking.deposit", deployer[0],deployer[1],*[0,100000])
# function_key = "NFTXLPStaking.receiveRewards"
# execute_and_save_snapshot(function_key, deployer[0],deployer[1],*[0,1000])  

print("deployer's vault balance = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(deployer[0]).call(),"\n")
print("deployer's reward amount = ",contracts["IERC20Upgradeable_rewardToken"].functions.balanceOf(deployer[0]).call(),"\n")

print("receiver's vault balance = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(receiver[0]).call(),"\n")
print("receiver's reward amount = ",contracts["IERC20Upgradeable_rewardToken"].functions.balanceOf(receiver[0]).call(),"\n")

revert_to_snapshot(snap_shot_id)