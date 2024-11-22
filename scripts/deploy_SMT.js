const fs = require('fs');
async function main() {
  const [deployer, student] = await ethers.getSigners(); 
  
  const SMT = await ethers.getContractFactory("SMT");
  const bcToken = await SMT.deploy();
  await bcToken.waitForDeployment();
  const bcTokenAddress = await bcToken.getAddress();
  console.log("SMT contract deployed to:", bcTokenAddress);

  
  // 写入部署地址到文件
  fs.writeFileSync('deployedAddress_SMT.json', JSON.stringify({
    BecToken: bcTokenAddress
  }, null, 3));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});