const fs = require('fs');
async function main() {
  const [deployer, student] = await ethers.getSigners(); 
  
  const None = await ethers.getContractFactory("None");
  const none = await None.deploy();
  await none.waitForDeployment();
  const noneAddress = await none.getAddress();
  console.log("none contract deployed to:", noneAddress);


  const Token = await ethers.getContractFactory("Token_None");
  const token = await Token.deploy();
  await token.waitForDeployment();
  const tokenAddress = await token.getAddress();
  console.log("token contract deployed to:", tokenAddress);

  
  // 写入部署地址到文件
  fs.writeFileSync('noneAddress.json', JSON.stringify({
    None: noneAddress,
    Token: tokenAddress
  }, null, 3));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});