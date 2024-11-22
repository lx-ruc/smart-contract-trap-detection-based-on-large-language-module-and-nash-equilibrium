const fs = require('fs');
async function main() {
  const [deployer, student] = await ethers.getSigners(); 
  
  const AIZPT314 = await ethers.getContractFactory("AIZPT314");
  const aizpt314 = await AIZPT314.deploy();
  await aizpt314.waitForDeployment();
  const aizpt314Address = await aizpt314.getAddress();
  console.log("AIZPT314 contract deployed to:", aizpt314Address);

  
  // 写入部署地址到文件
  fs.writeFileSync('deployedAddress_AIZPT314.json', JSON.stringify({
    AIZPT314: aizpt314Address
  }, null, 3));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});