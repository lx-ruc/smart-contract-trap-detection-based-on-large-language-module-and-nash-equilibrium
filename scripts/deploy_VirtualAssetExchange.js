const fs = require('fs');
async function main() {
  const [deployer, student] = await ethers.getSigners(); 
  
  const VirtualAssetExchange = await ethers.getContractFactory("VirtualAssetExchange");
  const virtualAssetExchange = await VirtualAssetExchange.deploy();
  await virtualAssetExchange.waitForDeployment();
  const virtualAssetExchangeAddress = await virtualAssetExchange.getAddress();
  console.log("VirtualAssetExchange contract deployed to:", virtualAssetExchangeAddress);

  const AssetToken = await ethers.getContractFactory("AssetToken");
  const assetToken = await AssetToken.deploy();
  await assetToken.waitForDeployment();
  const assetTokenExchangeAddress = await assetToken.getAddress();
  console.log("AssetToken contract deployed to:", assetTokenExchangeAddress);

  const ERC20 = await ethers.getContractFactory("ERC201");
  const erc20 = await ERC20.deploy("Exchange Token", "EXT", 18);
  await erc20.waitForDeployment();
  const erc20Address = await erc20.getAddress();
  console.log("ERC20 contract deployed to:", erc20Address);
  

  // 写入部署地址到文件
  fs.writeFileSync('/Users/lixin/subgameEQ/contract_config/VirtualAssetExchange/deployed_contracts_address.json', JSON.stringify({
    VirtualAssetExchange: virtualAssetExchangeAddress,
    AssetToken:assetTokenExchangeAddress
  }, null, 3));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});