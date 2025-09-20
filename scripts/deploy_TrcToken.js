const fs = require('fs');

async function main() {
  const [deployer, student] = await ethers.getSigners(); 

  // 获取合约工厂
  const TcrToken = await ethers.getContractFactory("TcrToken");

  // 部署合约，无构造函数参数（根据实际情况调整）
  const tcrToken = await TcrToken.deploy();

  // 等待合约部署完成
  await tcrToken.waitForDeployment();
  
  // 获取部署后的合约地址
  const contractAddress = await tcrToken.getAddress();
  console.log("TcrToken contract deployed to:", contractAddress);

  // 将部署地址写入JSON文件
  fs.writeFileSync('TcrToken_address.json', JSON.stringify({
    TcrToken: contractAddress
  }, null, 3));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
