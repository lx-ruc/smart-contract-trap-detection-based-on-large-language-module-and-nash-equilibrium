const fs = require('fs');

async function main() {
  const [deployer, receiver] = await ethers.getSigners();

  const None = await ethers.getContractFactory("None");
  const none = await None.deploy();
  await none.waitForDeployment();
  const noneAddress = await none.getAddress();
  console.log("none contract deployed to:", noneAddress);

  // Get the contract factory
  const LoanToken = await ethers.getContractFactory("LoanToken");

  // Deploy the contract (constructor arguments here are for illustration)
  const loanToken = await LoanToken.deploy(deployer, noneAddress);

  await loanToken.waitForDeployment();

  // Use getAddress to retrieve the deployed address
  const loanTokenAddress = await loanToken.getAddress();
  console.log("LoanToken contract deployed to:", loanTokenAddress);

  // Write the deployed address to a JSON file
  fs.writeFileSync('LoanToken_address.json', JSON.stringify({
    LoanToken: loanTokenAddress
  }, null, 3));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
