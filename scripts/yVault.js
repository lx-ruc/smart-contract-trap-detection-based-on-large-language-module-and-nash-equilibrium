const fs = require('fs');

async function main() {
  const [deployer, student] = await ethers.getSigners(); 
  
  // const tokenAddress = '0xe7f1725E7734CE288F8367e1Bb143E90bb3F0512';  
  // const controllerAddress = '0x5FbDB2315678afecb367f032d93F642f64180aa3';

//   console.log("Token Address:", tokenAddress);
// console.log("Controller Address:", controllerAddress);

  const ERC20 = await ethers.getContractFactory("contracts/defi.sol:StandardToken");
  
  // Deploy the contract with the required parameters (tokenAddress and controllerAddress)
  const erc20 = await ERC20.deploy();
  // console.log("yvault contract deployed to:", yvault);
  // const yvault = await yVault.deploy();
  await erc20.waitForDeployment();
  
  const ERC20Address = await erc20.getAddress();
  console.log("ERC20 contract deployed to:", ERC20Address);

  // Get the contract factory
  const yVault = await ethers.getContractFactory("yVault");
  
  // Deploy the contract with the required parameters (tokenAddress and controllerAddress)
  const yvault = await yVault.deploy(ERC20Address, deployer);
  // console.log("yvault contract deployed to:", yvault);
  // const yvault = await yVault.deploy();
  await yvault.waitForDeployment();
  
  const yvaultAddress = yvault.address;
  console.log("yvault contract deployed to:", yvaultAddress);

  // Write the deployed address to a JSON file
  fs.writeFileSync('yvaultAddress_SMT.json', JSON.stringify({
    yvault: yvaultAddress
  }, null, 3));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
