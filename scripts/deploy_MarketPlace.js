const fs = require('fs');
async function main() {
  const [deployer, student] = await ethers.getSigners(); 
  
  const Marketplace = await ethers.getContractFactory("Marketplace");
  const marketplace = await Marketplace.deploy();
  await marketplace.waitForDeployment();
  const marketplaceAddress = await marketplace.getAddress();
  console.log("BecToken contract deployed to:", marketplaceAddress);
  
  // 写入部署地址到文件
  fs.writeFileSync('marketplaceAddress.json', JSON.stringify({
    MarketPlace: marketplaceAddress
  }, null, 3));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});