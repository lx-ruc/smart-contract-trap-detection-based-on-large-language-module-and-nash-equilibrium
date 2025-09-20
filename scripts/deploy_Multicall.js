const fs = require('fs');
async function main() {
  const [deployer, student] = await ethers.getSigners(); 
  
  const Multicall = await ethers.getContractFactory("Multicall");
  const multicall = await Multicall.deploy();
  await multicall.waitForDeployment();
  const multicallAddress = await multicall.getAddress();
  console.log("Multicall contract deployed to:", multicallAddress);

  const Token1 = await ethers.getContractFactory("TestToken");
  const token1 = await Token1.deploy(1000000);
  await token1.waitForDeployment();
  const token1Address = await token1.getAddress();
  console.log("Token1 contract deployed to:", token1Address);

  // 写入部署地址到文件
  fs.writeFileSync('/Users/lixin/subgameEQ/contract_config/Multicall/deployed_contracts_address.json', JSON.stringify({
    Multicall: multicallAddress,
    TestToken: token1Address
  }, null, 3));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});