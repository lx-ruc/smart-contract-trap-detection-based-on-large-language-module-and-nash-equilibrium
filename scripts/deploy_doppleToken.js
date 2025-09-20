const fs = require('fs');
async function main() {
  const [deployer, student] = await ethers.getSigners(); 
  
  const DoppleToken = await ethers.getContractFactory("DoppleToken");
  const doppleToken = await DoppleToken.deploy(1,3);
  await doppleToken.waitForDeployment();
  const doppleTokenAddress = await doppleToken.getAddress();
  console.log("DoppleToken contract deployed to:", doppleTokenAddress);

  // 写入部署地址到文件
  fs.writeFileSync('/Users/lixin/subgameEQ/contract_config/DoppleToken/deployed_contracts_address.json', JSON.stringify({
    DoppleToken: doppleTokenAddress
  }, null, 3));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});