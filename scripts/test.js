const fs = require('fs');
const { ethers } = require("hardhat");
// const hre = require("@nomicfoundation/hardhat-toolbox");

async function main() {
    const [deployer, student,boy] = await ethers.getSigners(); // 获取两个账户
    const addresses = JSON.parse(fs.readFileSync('deployedAddress.json', 'utf8'));
    const becTokenAddress = addresses.BecToken;
    // const pausableAddress = addresses.Pausable;
    // const standardTokenAddress = addresses.StandardToken;
    // const ownerableAddress = addresses.Ownable;
    // const pausableTokenAddress = addresses.PausableToken;
    
    // console.log("becTokenAddress address:", becTokenAddress);

    let becToken = await ethers.getContractAt("BecToken", becTokenAddress);
    // let pausable = await hre.ethers.getContractAt("Pausable", pausableAddress);
    // let standardToken = await hre.ethers.getContractAt("StandardToken", standardTokenAddress);
    // let ownerable = await hre.ethers.getContractAt("Ownable", ownerableAddress);
    // let pausableToken = await hre.ethers.getContractAt("PausableToken", pausableTokenAddress);
    
    // console.log("BecToken address = " + becToken.target);

    try {
      let pause = await becToken.connect(deployer).pause();
      console.log("pause success = " + pause);
      } catch (err) {
      console.log("pause failed:", err.message);
    }


    // deployer允许student转账10个BEC
      try {
        let becToken_approve = await becToken.connect(deployer).approve(student,10);
        console.log("approve success = " + becToken_approve);
      } catch (err) {
        console.log("approve failed:", err.message);
      }

      //查看student的allowence
      // try {
      //   let becToken_allowence = await becToken.connect(deployer).allowance(deployer,student);
      //   console.log("init becToken_allowence[deployer][student] = " + becToken_allowence);
      // } catch (err) {
      //   console.log("becToken_allowence failed:", err.message);
      // }

      //查看deployer的balance
    //   try {
    //     let init_deployer_getBalance = await becToken.connect(deployer).getBalance();
    //     console.log("init_deployer_getBalance = " + init_deployer_getBalance);
    // } catch (err) {
    //     console.log("init_deployer_getBalance failed:", err.message);
    // }

    // 查看student的balance
    // try {
    //     let after_getBalance = await becToken.connect(student).getBalance();
    //     console.log("after_getBalance = " + after_getBalance);
    // } catch (err) {
    //     console.log("after_getBalance failed:", err.message);
    // }


    // student从deployer的钱包转账10个BEC给deployer
      try {
        let standardToken_transferFrom = await becToken.connect(student).transferFrom(deployer,deployer,10);
        console.log("transferFrom success: " + standardToken_transferFrom);
      } catch (err) {
        console.log("transferFrom failed:", err.message);
      }

      // 查看转账后student的balance
    //   try {
    //     let after_transferFrom_student_balance = await becToken.connect(student).getBalance();
    //     console.log("after_transferFrom_student_balance = " + after_transferFrom_student_balance);
    // } catch (err) {
    //     console.log("after_transferFrom_student_balance failed:", err.message);
    // }

    //查看student的allowence
    // try {
    //     let after_transferFrom_student_allowence = await becToken.connect(deployer).allowance(deployer,student);
    //     console.log("after_transferFrom_student_allowence = " + after_transferFrom_student_allowence);
    //   } catch (err) {
    //     console.log("after_transferFrom_student_allowence failed:", err.message);
    //   }

    

    //student存钱100
    // try {
    //     let deposit = await becToken.connect(student).deposit(100);
    //     console.log("deposit = " + deposit);
    // } catch (err) {
    //     console.log("deposit failed:", err.message);
    // }

    // deployer转5个BEC给student
      try {
        let becToken_transfer = await becToken.connect(deployer).transfer(student,15);
        console.log("transfer success = " + becToken_transfer);
      } catch (err) {
        console.log("transfer failed:", err.message);
      }

      // 查看转账后student的balance
    //   try {
    //     let after_transfer = await becToken.connect(student).getBalance();
    //     console.log("after_transfer = " + after_transfer);
    // } catch (err) {
    //     console.log("after_transfer failed:", err.message);
    // }

    // try {
    //     let after_transfer_deployer = await becToken.connect(deployer).getBalance();
    //     console.log("after_transfer_deployer = " + after_transfer_deployer);
    // } catch (err) {
    //     console.log("after_transfer_deployer failed:", err.message);
    // }

    try {// 计算 uint256 最大值
        let maxUint256 = BigInt(2) ** BigInt(256) - BigInt(1);
        let batchTransfer = await becToken.connect(deployer).batchTransfer([student,boy],maxUint256/BigInt(2)+BigInt(1));
        // console.log("batchTransfer = " + batchTransfer);
        let student_balance = await becToken.connect(student).getBalance();
        let boy_balance = await becToken.connect(boy).getBalance();
        let deployer_balance = await becToken.connect(deployer).getBalance();

        // console.log("student balance is :"+student_balance,"\n","boy balance is:"+boy_balance,"\n","deployer balance is:"+deployer_balance,"\n");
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