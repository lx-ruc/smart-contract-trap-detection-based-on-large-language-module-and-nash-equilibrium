const fs = require('fs');
async function main() {
  const [deployer, student] = await ethers.getSigners(); 
  
  const BEP20USDT = await ethers.getContractFactory("BEP20USDT");
  const balanceEP20USDT = await BEP20USDT.deploy();
  await balanceEP20USDT.waitForDeployment();
  const balanceEP20USDTAddress = await balanceEP20USDT.getAddress();
  console.log("BEP20USDT contract deployed to:", balanceEP20USDTAddress);

  // 写入部署地址到文件
  fs.writeFileSync('/Users/lixin/subgameEQ/contract_config/BEP20USDT/deployed_contracts_address.json', JSON.stringify({
    BEP20USDT: balanceEP20USDTAddress
  }, null, 3));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});