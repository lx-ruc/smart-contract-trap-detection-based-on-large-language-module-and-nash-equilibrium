const fs = require('fs');
const { ethers } = require("hardhat");
// const hre = require("@nomicfoundation/hardhat-toolbox");

async function main() {
    const [deployer, student,boy] = await ethers.getSigners(); // 获取两个账户
    const addresses = JSON.parse(fs.readFileSync('deployedAddress.json', 'utf8'));
    const becTokenAddress = addresses.BecToken;

    let becToken = await ethers.getContractAt("BecToken", becTokenAddress);
    // student从deployer的钱包转账10个BEC给deployer
      try {
        let standardToken_transferFrom = await becToken.connect(student).transferFrom(deployer,deployer,10);
        console.log("transferFrom success: " + standardToken_transferFrom);
      } catch (err) {
        console.log("transferFrom failed:", err.message);
      }

  }

    



  // 处理脚本执行中的错误
  main().catch((error) => {
    console.error(error);
    process.exitCode = 1;
  });