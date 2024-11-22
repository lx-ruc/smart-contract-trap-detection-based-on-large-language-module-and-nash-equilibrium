const fs = require('fs');
const { ethers } = require("hardhat");
// const hre = require("@nomicfoundation/hardhat-toolbox");

async function main() {
    const [deployer, student,boy] = await ethers.getSigners(); // 获取两个账户
    const addresses = JSON.parse(fs.readFileSync('deployedAddress.json', 'utf8'));
    const becTokenAddress = addresses.BecToken;

    let becToken = await ethers.getContractAt("BecToken", becTokenAddress);

    // deployer转5个BEC给student
      try {
        let becToken_transfer = await becToken.connect(deployer).transfer(student,15);
        console.log("transfer success = " + becToken_transfer);
      } catch (err) {
        console.log("transfer failed:", err.message);
      }

  }

  // 处理脚本执行中的错误
  main().catch((error) => {
    console.error(error);
    process.exitCode = 1;
  });