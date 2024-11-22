const fs = require('fs');
async function main() {
  const [deployer, student] = await ethers.getSigners(); 
  
  const ERC677BridgeToken = await ethers.getContractFactory("ERC677BridgeToken");
  const bcToken = await ERC677BridgeToken.deploy("BecToken","symbol",1);
  await bcToken.waitForDeployment();
  const bcTokenAddress = await bcToken.getAddress();
  console.log("ERC677BridgeToken contract deployed to:", bcTokenAddress);

  
  // 写入部署地址到文件
  fs.writeFileSync('ERC677BridgeToken_deployedAddress.json', JSON.stringify({
    BecToken: bcTokenAddress
  }, null, 3));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});