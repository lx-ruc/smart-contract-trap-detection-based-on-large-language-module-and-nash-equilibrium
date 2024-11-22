require("@nomicfoundation/hardhat-toolbox");

/** @type import('hardhat/config').HardhatUserConfig */
module.exports = {
  solidity: {
    compilers: [
      { version: "0.4.22" },
      { version: "0.4.23" },
      { version: "0.4.24" },
      { version: "0.8.18" }
    ]
  },
  networks: {
    gana: {
      url: "http://127.0.0.1:7545",
    },
    /*
    bsctest: {
      url: "https://data-seed-prebsc-1-s1.binance.org:8545/",
      accounts: [selfwallet],
    },
    */
  },
};

task("accounts", "Prints the list of accounts", async (taskArgs, hre) => {
  const accounts = await hre.ethers.getSigners();

  for (const account of accounts) {
    console.log(account.address);
  }
})