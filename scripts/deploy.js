const fs = require('fs');
async function main() {
  const [deployer, student] = await ethers.getSigners(); 
  
  const BecToken = await ethers.getContractFactory("BecToken");
  const bcToken = await BecToken.deploy();
  await bcToken.waitForDeployment();
  const bcTokenAddress = await bcToken.getAddress();
  console.log("BecToken contract deployed to:", bcTokenAddress);

  
  // 写入部署地址到文件
  fs.writeFileSync('deployedAddress.json', JSON.stringify({
    BecToken: bcTokenAddress
  }, null, 3));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});