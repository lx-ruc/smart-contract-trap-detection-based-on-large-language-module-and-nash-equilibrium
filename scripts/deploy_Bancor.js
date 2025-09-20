const fs = require('fs');
async function main() {
  const [deployer, receiver] = await ethers.getSigners(); 
  
  const Bancor = await ethers.getContractFactory("XBPToken");
  const bancor = await Bancor.deploy();
  await bancor.waitForDeployment();
  const bancorAddress = await bancor.getAddress();
  console.log("bancor contract deployed to:", bancorAddress);

  
  // 写入部署地址到文件
  fs.writeFileSync('/Users/lixin/subgameEQ/contract_config/Bancor//deployed_contracts_address.json', JSON.stringify({
    XBPToken: bancorAddress
  }, null, 3));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});