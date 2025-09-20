require("@nomicfoundation/hardhat-toolbox");

/** @type import('hardhat/config').HardhatUserConfig */
module.exports = {
  solidity: {
    compilers: [
      // { version: "0.4.22" },
      // { version: "0.4.23" },
      // { version: "0.4.24" },
      // { version: "0.8.18" },
      // { version: "0.5.16" },
      // { version: "0.5.17" },
      // { version: "0.8.20" },
      // { version: "0.8.2" },
      // { version: "0.4.19" }
      // { version: "0.6.2" }
      // { version: "0.5.16" },
      // { version: "0.8.3" },
      // { version: "0.8.9" },
      // { version: "0.5.16" },
      { version: "0.4.16" }
    ],
    settings: {
      optimizer: {
        enabled: true,
        runs: 200,
      },
    }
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