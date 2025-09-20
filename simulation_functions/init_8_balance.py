from snapshot_map import *

snap_shot_id = create_snapshot()

function_key = "NFTXVaultUpgradeable_vault.setVaultFeatures"
print("function_key = ",function_key)
print("function_map[function_key]['caller'] = ",function_map[function_key]['caller'])
print("function_map[function_key]['args'] = ",function_map[function_key]['args'])
print("function_map[function_key]['caller_private_key'] = ",function_map[function_key]['caller_private_key'])
execute_and_save_snapshot(function_key, function_map[function_key]['caller'],function_map[function_key]['caller_private_key'],*function_map[function_key]['args'])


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


for i in range(1,11,1):
    print("token ID = ",i)
    execute_and_save_snapshot("ERC721.transferFrom", deployer[0],deployer[1],*['0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266', '0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC', i])
    execute_and_save_snapshot("ERC721.approve", receiver[0],receiver[1],*["0x94099942864EA81cCF197E9D71ac53310b1468D8",i])
    # execute_and_save_snapshot("NFTXVaultUpgradeable_vault.mint", receiver[0],receiver[1],*[[i],[1]])

execute_and_save_snapshot("NFTXVaultUpgradeable_vault.mint", receiver[0],receiver[1],*[[10],[1]])


# receiver_bal = contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(receiver[0]).call()
# print("____after mint alice vault balance = ",receiver_bal)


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

# execute_and_save_snapshot("NFTXVaultUpgradeable_vault.approve", receiver[0],receiver[1],*["0xCf7Ed3AccA5a467e9e704C703E8D87F634fB0Fc9",receiver_bal*10])


# function_key = "NFTXLPStaking.deposit"
# print("function_key = ",function_key)
# print("function_map[function_key]['caller'] = ",function_map[function_key]['caller'])
# print("function_map[function_key]['args'] = ",function_map[function_key]['args'])
# print("function_map[function_key]['caller_private_key'] = ",function_map[function_key]['caller_private_key'])
# execute_and_save_snapshot(function_key, function_map[function_key]['caller'],function_map[function_key]['caller_private_key'],*function_map[function_key]['args'])

# execute_and_save_snapshot("NFTXLPStaking.deposit", receiver[0],receiver[1],*[0,receiver_bal-100])

# print("receiver_balance of NFTXVaultUpgradeable_vault = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(receiver[0]).call())



execute_and_save_snapshot("ERC721.approve", deployer[0],deployer[1],*["0x94099942864EA81cCF197E9D71ac53310b1468D8",0])
execute_and_save_snapshot("NFTXVaultUpgradeable_vault.mint", deployer[0],deployer[1],*[[0],[1]])
# print("aftermint deployer balance = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(deployer[0]).call())

execute_and_save_snapshot("NFTXVaultUpgradeable_vault.approve", deployer[0],deployer[1],*["0xCf7Ed3AccA5a467e9e704C703E8D87F634fB0Fc9",100000])
execute_and_save_snapshot("NFTXLPStaking.deposit", deployer[0],deployer[1],*[0,10000])


deployer_rewarddistToken_balance = contracts["RewardDistributionTokenUpgradeable_rewardDist"].functions.balanceOf(deployer[0]).call()

# print("deployer",contracts["RewardDistributionTokenUpgradeable_rewardDist"].functions.balanceOf(deployer[0]).call())
# print("receiver RewardDistributionTokenUpgradeable_rewardDist balance = ",contracts["RewardDistributionTokenUpgradeable_rewardDist"].functions.balanceOf(receiver[0]).call())


execute_and_save_snapshot("RewardDistributionTokenUpgradeable_rewardDist.approve", deployer[0],deployer[1],*["0xCf7Ed3AccA5a467e9e704C703E8D87F634fB0Fc9",10000])

# print("____allowance = ",contracts["RewardDistributionTokenUpgradeable_rewardDist"].functions.allowance(deployer[0],"0xCf7Ed3AccA5a467e9e704C703E8D87F634fB0Fc9").call())

# function_key = "NFTXLPStaking.receiveRewards"
# execute_and_save_snapshot(function_key, deployer[0],deployer[1],*[0,10000])  


# function_key = "NFTXLPStaking.claimRewards"
# execute_and_save_snapshot(function_key, receiver[0],receiver[1],*[0])


# print("receiver_balance of NFTXVaultUpgradeable_vault after claim = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(receiver[0]).call())
# print("receiver reward_dist_token balance = ",contracts["RewardDistributionTokenUpgradeable_rewardDist"].functions.balanceOf(receiver[0]).call())

print("deployer vault balance = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(deployer[0]).call(),"\n")
print("deployer vault balance - 5000 = ",contracts["NFTXVaultUpgradeable_vault"].functions.balanceOf(deployer[0]).call(),"\n")
