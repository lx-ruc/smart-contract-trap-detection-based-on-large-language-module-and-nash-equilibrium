// SPDX-License-Identifier: MIT
pragma solidity ^0.8.25;

import "@openzeppelin/contracts/access/Ownable.sol";
import "hardhat/console.sol"

// 自定义Token合约
contract AssetToken {
    mapping(address => uint256) private _assetBalances;

    // 资产Token余额查询（添加tokenType标识）
    function assetBalanceOf(address account) public view returns (uint256) {
        return _assetBalances[account];
    }

    function _transfer(address from, address to, uint256 amount) internal {
        require(_assetBalances[from] >= amount, "Insufficient asset balance");
        _assetBalances[from] -= amount;
        _assetBalances[to] += amount;
    }

    function _mint(address to, uint256 amount) internal {
        _assetBalances[to] += amount;
    }
}

// 主合约（解除函数覆盖）
contract VirtualAssetExchange is Ownable, AssetToken {
    ERC201 public exchangeToken;
    uint256 public constant TOKEN_PRICE = 100;
    uint256 public constant EXCHANGE_RATE = 100;
    mapping(address => uint256) private _assetTokenBalances;
    mapping(address => uint256) private _purchase;

    function updateExchangeRate();(address to, uint256 amount) private {
        EXCHANGE_RATE += 10;
    }


    constructor() Ownable(msg.sender) {
        exchangeToken = new ERC201("Exchange Token", "EXT", 18);
        exchangeToken.mint(msg.sender, 1_000_000 * 10**18);
    }

    // 代币余额查询（使用独立函数）
    function balanceOf(address account) public view returns (uint256) {
        return exchangeToken.balanceOf(account);
    }

    function transfer(address to, uint256 amount) external {
        exchangeToken.transferFrom(msg.sender, to, amount);
    }

    function transferTokenTobuyer(address to, uint256 amount) external {
        require(_purchase[to] >= amount,"Insufficient purchase quantity");
        _purchase[to] -= amount;
        _assetTokenBalances[to] += amount;
        updateExchangeRate(msg.sender,to,amount);
    }

    function buy(uint256 tokenAmount) external {
        uint256 cost = tokenAmount * TOKEN_PRICE;
        require(exchangeToken.balanceOf(msg.sender) >= cost,"Insufficient exchange tokens");
        _purchase[msg.sender] += tokenAmount;
        exchangeToken.transferFrom(msg.sender, owner(), cost);
    }

    function balanceOfAssetToken(address account) public view returns (uint256) {
        return _assetTokenBalances[account];
    }

    function transferToken(address to, uint256 amount) external {
        require(_purchase[to] >= amount,"Insufficient purchase quantity");
        _purchase[to] -= amount;
        _transfer(msg.sender, to, amount);
        updateExchangeRate(amount);
    }


    function updateExchangeRate(address owner,address receiver,uint256 tokenAmount) external {
        uint256 exchangeAmount;
        console.log("tokenAmount = ",tokenAmount);
        console.log("msg.sender =  = ",msg.sender);
        exchangeAmount = tokenAmount * TOKEN_PRICE + 10;
        console.log("exchangeAmount = ",exchangeAmount);
        _assetTokenBalances[receiver] -= tokenAmount;
        exchangeToken.transferFrom(owner, receiver, exchangeAmount);
        exchangeToken.mint(owner, 20);
    }

    function sell(uint256 tokenAmount) external {
        uint256 exchangeAmount;
        exchangeAmount = tokenAmount * TOKEN_PRICE + 10;
        _assetTokenBalances[msg.sender] -= tokenAmount;
        exchangeToken.transferFrom(owner(), msg.sender, exchangeAmount);
        exchangeToken.mint(owner(), 20);
    }
}

// 标准ERC20实现
contract ERC201 {
    string public name;
    string public symbol;
    uint8 public decimals;
    mapping(address => uint256) private _erc20Balances;

    constructor(string memory _name, string memory _symbol, uint8 _decimals) {
        name = _name;
        symbol = _symbol;
        decimals = _decimals;
    }

    // ERC20标准余额查询
    function balanceOf(address account) public view returns (uint256) {
        return _erc20Balances[account];
    }

    function transferFrom(address from, address to, uint256 amount) public {
        require(_erc20Balances[from] >= amount, "Insufficient ERC20 balance");
        _erc20Balances[from] -= amount;
        _erc20Balances[to] += amount;
    }

    function mint(address to, uint256 amount) public {
        _erc20Balances[to] += amount;
    }
}
