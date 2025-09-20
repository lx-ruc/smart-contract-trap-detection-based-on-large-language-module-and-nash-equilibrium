const fs = require('fs');
const { ethers } = require("hardhat");
// const hre = require("@nomicfoundation/hardhat-toolbox");

async function main() {
    const [deployer, student,boy] = await ethers.getSigners(); // 获取两个账户
    const addresses = JSON.parse(fs.readFileSync('marketplaceAddress.json', 'utf8'));
    const marketPlaceAddress = addresses.MarketPlace;
    let marketPlace = await ethers.getContractAt("marketPlace", marketPlaceAddress);
    
    // 在合约内存钱
      try {
        let marketPlace_deposit = await becToken.connect(deployer).approve(student,10);
        console.log("approve success = " + becToken_approve);
      } catch (err) {
        console.log("approve failed:", err.message);
      }
  }

  // 处理脚本执行中的错误
  main().catch((error) => {
    console.error(error);
    process.exitCode = 1;
  });