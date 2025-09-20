const fs = require('fs');
async function main() {
  const [deployer, student] = await ethers.getSigners(); 
  
  const TornadoProxyLight = await ethers.getContractFactory("TornadoProxyLight");
  const tornadoProxyLight = await TornadoProxyLight.deploy();
  await tornadoProxyLight.waitForDeployment();
  const tornadoProxyLightAddress = await tornadoProxyLight.getAddress();
  console.log("TornadoProxyLight contract deployed to:", tornadoProxyLightAddress);

  写入部署地址到文件
  fs.writeFileSync('/Users/lixin/subgameEQ/contract_config/Multicall/deployed_contracts_address.json', JSON.stringify({
    ROIToken: rOITokenAddress
  }, null, 3));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});