const fs = require('fs');
async function main() {
  const [deployer, student] = await ethers.getSigners(); 
  
  const Token = await ethers.getContractFactory("Token");
  const token = await Token.deploy();
  await token.waitForDeployment();
  const tokenAddress = await token.getAddress();
  console.log("Token contract deployed to:", tokenAddress);

  // 写入部署地址到文件
  fs.writeFileSync('/Users/lixin/subgameEQ/contract_config/Token/deployed_contracts_address.json', JSON.stringify({
    Token: tokenAddress
  }, null, 3));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});