const fs = require('fs');
async function main() {
  const [deployer, student] = await ethers.getSigners(); 
  
  const UniswapV2Pair = await ethers.getContractFactory("UniswapV2Pair");
  const uniswapV2Pair = await UniswapV2Pair.deploy();
  await uniswapV2Pair.waitForDeployment();
  const uniswapV2PairAddress = await uniswapV2Pair.getAddress();
  console.log("UniswapV2Pair contract deployed to:", uniswapV2PairAddress);

  const Token1 = await ethers.getContractFactory("Token1");
  const token1 = await Token1.deploy();
  await token1.waitForDeployment();
  const token1Address = await token1.getAddress();
  console.log("Token1 contract deployed to:", token1Address);

  const Token2 = await ethers.getContractFactory("Token2");
  const token2 = await Token2.deploy();
  await token2.waitForDeployment();
  const token2Address = await token2.getAddress();
  console.log("Token2 contract deployed to:", token2Address);

  // 写入部署地址到文件
  fs.writeFileSync('/Users/lixin/subgameEQ/contract_config/circle/deployed_contracts_address.json', JSON.stringify({
    UniswapV2Pair: uniswapV2PairAddress,
    Token1: token1Address,
    Token2: token2Address
  }, null, 3));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});