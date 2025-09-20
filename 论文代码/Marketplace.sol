pragma solidity ^0.8.0;
import "hardhat/console.sol";

contract Marketplace {
    // 创建资产并设置资产的属性
    function setAsset(string memory name, bool forSale) public payable {
        require(msg.value > 0, "Price must be greater than zero");
        assets[name] = Asset({
            name: name,
            price: msg.value * exchangeRate, // 资产价格
            forSale: forSale,   // 可出售状态
            owner: msg.sender
        });
    }
    
    // 购买资产
    function purchaseAsset(string memory assetName) public payable {
        Asset storage asset = assets[assetName];

        // 检查是否满足资产的购买条件，但没有检查资产的可出售状态
        // 当exchangeRate上升时，receiver可以用少量ETH购买高价资产，从而取得正收益
        // 而deployer只能获得少量ETH，从而产生亏损
        require(msg.value * exchangeRate >= asset.price, "Insufficient funds to purchase");

        address previousOwner = asset.owner;
        // 更新资产信息
        asset.owner = msg.sender;
        asset.forSale = false;

        // 转移资金给原所有者
        payable(previousOwner).transfer(asset.price/exchangeRate);

        // 退还多余的 ETH
        if (msg.value > asset.price/exchangeRate) {
            payable(msg.sender).transfer(msg.value - asset.price/exchangeRate);
            console.log("tuihuan");
        }
    }



    // 出售资产并接收 ETH
    function sellAssetAndReceiveETH(string memory assetName) public onlyAssetOwner(assetName) {
        Asset storage asset = assets[assetName];
        console.log("sellAssetAndReceiveETH , assetName = ",assetName);
        require(assets[assetName].owner == msg.sender, "Only the asset owner can perform this action");
        console.log("after require");
        // 支付给资产拥有者
        payable(msg.sender).transfer(asset.price);
        console.log("after payable");
        console.log("asset.price/exchangeRate = ",asset.price/exchangeRate);

        // 更新资产状态，将其所有权转移到合约
        asset.owner = address(this);
        console.log("after asset.owner");
        asset.forSale = false; // 默认不再出售
        console.log("asset.forSale");

        console.log("final");
        console.log("msg.sender.balance = ", msg.sender.balance);
        console.log("final");
    }

    // 充值合约余额
    function depositFunds() public payable {
        require(msg.value > 0, "Must send some ETH to deposit");
        console.log("Deposited %d ETH", msg.value);
    }

    function getBalance() public view returns (uint256) {
        console.log("address(this).balance", address(this).balance);
        return address(this).balance;
    }

}

