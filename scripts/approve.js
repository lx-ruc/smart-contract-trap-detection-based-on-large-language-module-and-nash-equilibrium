const fs = require('fs');
const { ethers } = require("hardhat");
// const hre = require("@nomicfoundation/hardhat-toolbox");

async function main() {
    const [deployer, student,boy] = await ethers.getSigners(); // 获取两个账户
    const addresses = JSON.parse(fs.readFileSync('deployedAddress.json', 'utf8'));
    const becTokenAddress = addresses.BecToken;
    let becToken = await ethers.getContractAt("BecToken", becTokenAddress);
    
    // deployer允许student转账10个BEC
      try {
        let becToken_approve = await becToken.connect(deployer).approve(student,10);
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