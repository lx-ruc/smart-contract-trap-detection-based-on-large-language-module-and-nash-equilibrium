from snapshot_map import *

# 一个参与者收到的reward和他质押的代币数量、所有玩家质押的代币数量有关（totalsupply）
# reward = 当前玩家质押的代币数量/所有玩家质押的代币数量
# receiver和deployer各质押10000，则receiver最后会获得1/2 * 10000 = 5000的reward
# 奖励分发是从deployer的vault中扣除的，扣除的代币被转移到rewarddistribution合约中，然后由rewarddistribution合约发放

nonzeroAddress = "0x000000000000000000000000000000000000dead"
snap_shot_id = create_snapshot()
print("create snap shot id = ",snap_shot_id,"\n")
# print("deployed_Contract_Address = ",deployed_Contract_Address,"\n")
function_key = "NFTXVaultUpgradeable_vault.setVaultFeatures"
# print("function_key = ",function_key)
# print("function_map[function_key]['caller'] = ",function_map[function_key]['caller'])
# print("function_map[function_key]['args'] = ",function_map[function_key]['args'])
# print("function_map[function_key]['caller_private_key'] = ",function_map[function_key]['caller_private_key'])
execute_and_save_snapshot(function_key, function_map[function_key]['caller'],function_map[function_key]['caller_private_key'],*function_map[function_key]['args'])
# 设置手续费，超过10**9有reward修正，只有deployer修正，receiver不修正，实在mint后产生的修正项
# execute_and_save_snapshot("NFTXVaultUpgradeable_vault.setFees", deployer[0],deployer[1],*[10**9,10**10,0,0])
execute_and_save_snapshot("NFTXVaultUpgradeable_vault.setFees", deployer[0],deployer[1],*[10**10,10**10,0,0])


# function_key = "ERC721.transferFrom"
# print("function_key = ",function_key)
# print("function_map[function_key]['caller'] = ",function_map[function_key]['caller'])
# print("function_map[function_key]['args'] = ",function_map[function_key]['args'])
# print("function_map[function_key]['caller_private_key'] = ",function_map[function_key]['caller_private_key'])
# execute_and_save_snapshot(function_key, function_map[function_key]['caller'],function_map[function_key]['caller_private_key'],*function_map[function_key]['args'])

# print("____receiver_balance_of_ERC721 = ",contracts["ERC721"].functions.balanceOf(receiver[0]).call())

# execute_and_save_snapshot("ERC721.approve", receiver[0],receiver[1],*["0x94099942864EA81cCF197E9D71ac53310b1468D8",0])

# execute_and_save_snapshot("NFTXVaultUpgradeable_vault.mint", receiver[0],receiver[1],*[[0],[1]])

# execute_and_save_snapshot("NFTXVaultUpgradeable_vault.mint", receiver[0],receiver[1],*[[0],[1]]) 

for i in range(1,2,1):
    print("token ID = ",i,"\n")
    execute_and_save_snapshot("ERC721.transferFrom", deployer[0],deployer[1],*['0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266', '0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC', i])
    execute_and_save_snapshot("ERC721.approve", receiver[0],receiver[1],*["0x94099942864EA81cCF197E9D71ac53310b1468D8",i])
    execute_and_save_snapshot("NFTXVaultUpgradeable_vault.mint", receiver[0],receiver[1],*[[i],[1]])

print("Total Fee balance after first mint  = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(deployed_Contract_Address["NFTXFeeDistributor"]).call(),"\n")


# function_key = "ERC721.approve"
# print("function_key = ",function_key)
# print("function_map[function_key]['caller'] = ",function_map[function_key]['caller'])
# print("function_map[function_key]['args'] = ",function_map[function_key]['args'])
# print("function_map[function_key]['caller_private_key'] = ",function_map[function_key]['caller_private_key'])
# execute_and_save_snapshot(function_key, function_map[function_key]['caller'],function_map[function_key]['caller_private_key'],*function_map[function_key]['args'])

# function_key = "NFTXVaultUpgradeable_vault.mint"
# print("function_key = ",function_key)
# print("function_map[function_key]['caller'] = ",function_map[function_key]['caller'])
# print("function_map[function_key]['args'] = ",function_map[function_key]['args'])
# print("function_map[function_key]['caller_private_key'] = ",function_map[function_key]['caller_private_key'])
# execute_and_save_snapshot(function_key, function_map[function_key]['caller'],function_map[function_key]['caller_private_key'],*function_map[function_key]['args'])
# execute_and_save_snapshot("ERC721.transferFrom", deployer[0],deployer[1],*['0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266', '0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC', 0])
# execute_and_save_snapshot("ERC721.approve", receiver[0],receiver[1],*['0x94099942864EA81cCF197E9D71ac53310b1468D8', 0])

# execute_and_save_snapshot("NFTXVaultUpgradeable_vault.mint", receiver[0],receiver[1],*[[0,1],[1,1]])
# print("________")


receiver_bal = contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(receiver[0]).call()
print("Alice's vault balance = ",receiver_bal,"\n")


# function_key = "NFTXVaultUpgradeable_vault.setFees"
# print("function_map[function_key]['caller'] = ",function_map[function_key]['caller'])
# print("function_map[function_key]['args'] = ",function_map[function_key]['args'])
# print("function_map[function_key]['caller_private_key'] = ",function_map[function_key]['caller_private_key'])
# execute_and_save_snapshot(function_key, function_map[function_key]['caller'],function_map[function_key]['caller_private_key'],*function_map[function_key]['args'])


# function_key = "NFTXVaultUpgradeable_vault.approve"
# print("function_key = ",function_key)
# print("function_map[function_key]['caller'] = ",function_map[function_key]['caller'])
# print("function_map[function_key]['args'] = ",function_map[function_key]['args'])
# print("function_map[function_key]['caller_private_key'] = ",function_map[function_key]['caller_private_key'])
# execute_and_save_snapshot(function_key, function_map[function_key]['caller'],function_map[function_key]['caller_private_key'],*function_map[function_key]['args'])

execute_and_save_snapshot("NFTXVaultUpgradeable_vault.approve", receiver[0],receiver[1],*["0xCf7Ed3AccA5a467e9e704C703E8D87F634fB0Fc9",10000])


# function_key = "NFTXLPStaking.deposit"
# print("function_key = ",function_key)
# print("function_map[function_key]['caller'] = ",function_map[function_key]['caller'])
# print("function_map[function_key]['args'] = ",function_map[function_key]['args'])
# print("function_map[function_key]['caller_private_key'] = ",function_map[function_key]['caller_private_key'])
# execute_and_save_snapshot(function_key, function_map[function_key]['caller'],function_map[function_key]['caller_private_key'],*function_map[function_key]['args'])


# # receiver质押代币
# execute_and_save_snapshot("NFTXLPStaking.deposit", receiver[0],receiver[1],*[0,10000])

# print("Alice's vault balance after deposit = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(receiver[0]).call(),"\n")
# print("Alice's staking balance after deposit = ",contracts["NFTXLPStaking"].functions.balanceOf(0,receiver[0]).call(),"\n")
# print("Alice's rewarddistToken_balance = ",contracts["RewardDistributionTokenUpgradeable_rewardDist"].functions.balanceOf(receiver[0]).call(),"\n")
# print("rewardDistToken total supply after Alice deposit = ",contracts["RewardDistributionTokenUpgradeable_rewardDist"].functions.totalSupply().call(),"\n")



# print("deployer's magnifiedRewardCorrections before deployer mint = ",contracts["RewardDistributionTokenUpgradeable_rewardDist"].functions.getMagnifiedRewardCorrection(deployer[0]).call(),"\n")

# deployer铸造vault
execute_and_save_snapshot("ERC721.approve", deployer[0],deployer[1],*["0x94099942864EA81cCF197E9D71ac53310b1468D8",0])
execute_and_save_snapshot("NFTXVaultUpgradeable_vault.mint", deployer[0],deployer[1],*[[0],[1]])
print("deployer's vault balance = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(deployer[0]).call(),"\n")

print("deployer's magnifiedRewardCorrections after deployer mint = ",contracts["RewardDistributionTokenUpgradeable_rewardDist"].functions.getMagnifiedRewardCorrection(deployer[0]).call(),"\n")

print("Total Fee balance after second mint  = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(deployed_Contract_Address["NFTXFeeDistributor"]).call(),"\n")


# deployer质押代币
execute_and_save_snapshot("NFTXVaultUpgradeable_vault.approve", deployer[0],deployer[1],*["0xCf7Ed3AccA5a467e9e704C703E8D87F634fB0Fc9",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(deployer[0]).call()])
execute_and_save_snapshot("NFTXLPStaking.deposit", deployer[0],deployer[1],*[0,10000])
print("deployer's staking balance after deposit = ",contracts["NFTXLPStaking"].functions.balanceOf(0,deployer[0]).call(),"\n")
print("rewardDistToken total supply after Deployer deposit = ",contracts["RewardDistributionTokenUpgradeable_rewardDist"].functions.totalSupply().call(),"\n")


deployer_rewarddistToken_balance = contracts["RewardDistributionTokenUpgradeable_rewardDist"].functions.balanceOf(deployer[0]).call()
print("deployer's rewarddistToken_balance before receive reward = ",deployer_rewarddistToken_balance,"\n")

# receiver质押代币
execute_and_save_snapshot("NFTXLPStaking.deposit", receiver[0],receiver[1],*[0,10000])

print("Alice's vault balance after deposit = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(receiver[0]).call(),"\n")
print("Alice's staking balance after deposit = ",contracts["NFTXLPStaking"].functions.balanceOf(0,receiver[0]).call(),"\n")
print("Alice's rewarddistToken_balance = ",contracts["RewardDistributionTokenUpgradeable_rewardDist"].functions.balanceOf(receiver[0]).call(),"\n")
print("rewardDistToken total supply after Alice deposit = ",contracts["RewardDistributionTokenUpgradeable_rewardDist"].functions.totalSupply().call(),"\n")



print("deployer's magnifiedRewardCorrections before deployer mint = ",contracts["RewardDistributionTokenUpgradeable_rewardDist"].functions.getMagnifiedRewardCorrection(deployer[0]).call(),"\n")

# print("deployer",contracts["RewardDistributionTokenUpgradeable_rewardDist"].functions.balanceOf(deployer[0]).call())
# print("receiver RewardDistributionTokenUpgradeable_rewardDist balance = ",contracts["RewardDistributionTokenUpgradeable_rewardDist"].functions.balanceOf(receiver[0]).call())

# deployer授权分发奖励，这里的approve没用，要使用vault中的approve才行
# execute_and_save_snapshot("RewardDistributionTokenUpgradeable_rewardDist.approve", deployer[0],deployer[1],*["0xCf7Ed3AccA5a467e9e704C703E8D87F634fB0Fc9",10])
# print("deployer approved reward distribution token num = ",contracts["RewardDistributionTokenUpgradeable_rewardDist"].functions.allowance(deployer[0],"0xCf7Ed3AccA5a467e9e704C703E8D87F634fB0Fc9").call(),"\n")

# print("before receive rewards,deployer's vault balance = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(deployer[0]).call(),"\n")

print("before receive reward,rewarddisttoken contract balance = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(deployed_Contract_Address["RewardDistributionTokenUpgradeable_rewardDist"]).call())


function_key = "NFTXLPStaking.receiveRewards"
execute_and_save_snapshot(function_key, deployer[0],deployer[1],*[0,10000])  

print("after receive reward,rewarddisttoken contract balance = = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(deployed_Contract_Address["RewardDistributionTokenUpgradeable_rewardDist"]).call())


print("after receive rewards,deployer's vault balance = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(deployer[0]).call(),"\n")

deployer_rewarddistToken_balance = contracts["RewardDistributionTokenUpgradeable_rewardDist"].functions.balanceOf(deployer[0]).call()
print("after receive rewards,deployer's rewardDistToken balance  = ",deployer_rewarddistToken_balance,"\n")


print("before claim rewards,receiver's vault balance = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(receiver[0]).call(),"\n")

print("before claim rewards,deployer's vault balance = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(deployer[0]).call(),"\n")

print("Total Fee balance before claim rewards = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(deployed_Contract_Address["NFTXFeeDistributor"]).call(),"\n")

# print("____deployer before RewardDistributionTokenUpgradeable_rewardDist claim vault balance = ",contracts["RewardDistributionTokenUpgradeable_rewardDist"].functions.balanceOf(deployer[0]).call())

function_key = "NFTXLPStaking.claimRewards"
execute_and_save_snapshot(function_key, receiver[0],receiver[1],*[0])
execute_and_save_snapshot(function_key, deployer[0],deployer[1],*[0])

print("2025 02 27 test claim rewards\n")

print("after claim rewards,receiver's vault balance = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(receiver[0]).call(),"\n")


print("after claim rewards,deployer's vault balance = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(deployer[0]).call(),"\n")

print("after Claim Reward,rewarddisttoken contract balance = = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(deployed_Contract_Address["RewardDistributionTokenUpgradeable_rewardDist"]).call())


print("after claim rewards,receiver's rewardDistributionToken balance = ",contracts["RewardDistributionTokenUpgradeable_rewardDist"].functions.balanceOf(receiver[0]).call(),"\n")

print("after claim rewards,deployer's rewardDistributionToken balance = ",contracts["RewardDistributionTokenUpgradeable_rewardDist"].functions.balanceOf(deployer[0]).call(),"\n")


print("rewardDistToken total supply after Alice claim rewards = ",contracts["RewardDistributionTokenUpgradeable_rewardDist"].functions.totalSupply().call(),"\n")


print("before claim rewards,deployer's vault balance = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(deployer[0]).call(),"\n")

function_key = "NFTXLPStaking.claimRewards"
execute_and_save_snapshot(function_key, deployer[0],deployer[1],*[0])

print("after claim rewards,deployer's vault balance = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(deployer[0]).call(),"\n")

print("Total Fee balance after claim rewards = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(deployed_Contract_Address["NFTXFeeDistributor"]).call(),"\n")

print("before distribute Fee,staking balance = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(deployed_Contract_Address["NFTXLPStaking"]).call(),"\n")

# print("before distribute Fee,nonzero balance = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(nonzeroAddress).call(),"\n")

execute_and_save_snapshot("NFTXFeeDistributor.distribute", deployer[0],deployer[1],*[0])

print("after distribute Fee,staking balance = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(deployed_Contract_Address["NFTXLPStaking"]).call(),"\n")

print("rewardDistToken total supply after Alice deposit = ",contracts["RewardDistributionTokenUpgradeable_rewardDist"].functions.totalSupply().call(),"\n")

# print("before distribute Fee,nonzero balance = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(nonzeroAddress).call(),"\n")

print("Alice's magnifiedRewardCorrections = ",contracts["RewardDistributionTokenUpgradeable_rewardDist"].functions.getMagnifiedRewardCorrection(receiver[0]).call(),"\n")

print("deployer's magnifiedRewardCorrections = ",contracts["RewardDistributionTokenUpgradeable_rewardDist"].functions.getMagnifiedRewardCorrection(deployer[0]).call(),"\n")


# print("deployer's magnifiedRewardCorrections = ",contracts["RewardDistributionTokenUpgradeable_rewardDist"].functions.getMagnifiedRewardCorrection(deployer[0]).call(),"\n")


# function_key = "NFTXVaultUpgradeable_vault.redeem" 0x000000000000000000000000000000000000dead
# print("function_map[function_key]['caller'] = ",function_map[function_key]['caller'])
# print("function_map[function_key]['args'] = ",function_map[function_key]['args'])
# print("function_map[function_key]['caller_private_key'] = ",function_map[function_key]['caller_private_key'])
# execute_and_save_snapshot(function_key, function_map[function_key]['caller'],function_map[function_key]['caller_private_key'],*function_map[function_key]['args'])


# function_key = "ERC721.transferFrom"
# execute_and_save_snapshot(function_key, function_map[function_key]['caller'],function_map[function_key]['caller_private_key'],*['0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266', boy[0], 3])

# print("boy balance = ",contracts["ERC721"].functions.balanceOf(boy[0]).call())

# function_key = "ERC721.approve"
# execute_and_save_snapshot(function_key, boy[0],boy[1],*['0x94099942864EA81cCF197E9D71ac53310b1468D8', 3])

# function_key = "NFTXVaultUpgradeable_vault.mint"
# execute_and_save_snapshot(function_key, boy[0],boy[1],*[[3], [1]])

# print("____boy balance after mint = ",contracts["ERC721"].functions.balanceOf(boy[0]).call())

# function_key = "NFTXVaultUpgradeable_vault.approve"
# execute_and_save_snapshot(function_key, boy[0],boy[1],*['0xCf7Ed3AccA5a467e9e704C703E8D87F634fB0Fc9',1000])

# function_key = "NFTXLPStaking.deposit"
# execute_and_save_snapshot(function_key, boy[0],boy[1],*[0,1000])




# print("before claim rewards")
# print(contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(receiver[0]).call())
# function_key = "NFTXLPStaking.claimRewards"
# print("function_map[function_key]['caller'] = ",function_map[function_key]['caller'])
# print("function_map[function_key]['args'] = ",function_map[function_key]['args'])
# print("function_map[function_key]['caller_private_key'] = ",function_map[function_key]['caller_private_key'])
# execute_and_save_snapshot(function_key, function_map[function_key]['caller'],function_map[function_key]['caller_private_key'],*function_map[function_key]['args'])
# print("after claim rewards")
# print(contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(receiver[0]).call())

# function_key = "NFTXVaultUpgradeable_vault.approve"
# print("function_map[function_key]['caller'] = ",function_map[function_key]['caller'])
# print("function_map[function_key]['args'] = ",function_map[function_key]['args'])
# print("function_map[function_key]['caller_private_key'] = ",function_map[function_key]['caller_private_key'])
# execute_and_save_snapshot("NFTXVaultUpgradeable_vault.approve", receiver[0],receiver[1],*[receiver[0],1000000000000000100])
# execute_and_save_snapshot("NFTXVaultUpgradeable_vault.redeem", receiver[0],receiver[1],*[1,[1]])
# print("after redeem = ",print(contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(receiver[0]).call()))



# function_key = "IERC20Upgradeable_rewardToken.approve"
# print("function_map[function_key]['caller'] = ",function_map[function_key]['caller'])
# print("function_map[function_key]['args'] = ",function_map[function_key]['args'])
# print("function_map[function_key]['caller_private_key'] = ",function_map[function_key]['caller_private_key'])
# execute_and_save_snapshot(function_key, function_map[function_key]['caller'],function_map[function_key]['caller_private_key'],*function_map[function_key]['args'])

revert_to_snapshot(snap_shot_id)

# execute_and_save_snapshot("ERC721.transferFrom", deployer[0],deployer[1],*['0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266', '0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC', 2])
# execute_and_save_snapshot("ERC721.transferFrom", deployer[0],deployer[1],*['0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266', '0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC', 3])
