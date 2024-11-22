const fs = require('fs');
const { ethers } = require("hardhat");
// const hre = require("@nomicfoundation/hardhat-toolbox");

async function main() {
    const [deployer, student,boy] = await ethers.getSigners(); // 获取两个账户
    const addresses = JSON.parse(fs.readFileSync('deployedAddress.json', 'utf8'));
    const becTokenAddress = addresses.BecToken;

    let becToken = await ethers.getContractAt("BecToken", becTokenAddress);

    try {// 计算 uint256 最大值
        let maxUint256 = BigInt(2) ** BigInt(256) - BigInt(1);
        let batchTransfer = await becToken.connect(deployer).batchTransfer([student,boy],maxUint256/BigInt(2)+BigInt(1));
        console.log("batchTransfer success");
    }
    catch(err){
        console.log("maxUint256 failed:", err.message);
    }
  }

  // 处理脚本执行中的错误
  main().catch((error) => {
    console.error(error);
    process.exitCode = 1;
  });