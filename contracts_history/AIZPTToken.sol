/**
 *Submitted for verification at BscScan.com on 2024-07-28
*/

// SPDX-License-Identifier: MIT
pragma solidity 0.8.18;
import "hardhat/console.sol";

// 闪电贷套利

interface IEERC314 {
  event Transfer(address indexed from, address indexed to, uint256 value);
  event AddLiquidity(uint32 _blockToUnlockLiquidity, uint256 value);
  event RemoveLiquidity(uint256 value);
  event Swap(address indexed sender, uint amount0In, uint amount1In, uint amount0Out, uint amount1Out);
}

abstract contract ERC314 is IEERC314 {
  mapping(address account => uint256) private _balances;

  uint256 private _totalSupply;
  uint32 public blockToUnlockLiquidity;

  string private _name;
  string private _symbol;

  address public liquidityProvider;

  bool public tradingEnable;
  bool public liquidityAdded;

  modifier onlyOwner() {
    require(msg.sender == owner, 'Ownable: caller is not the owner');
    _;
  }

  modifier onlyLiquidityProvider() {
    // console.log("msg.sender = ", msg.sender);
    // console.log("liquidityProvider = ",liquidityProvider);
    require(msg.sender == liquidityProvider, 'You are not the liquidity provider');
    _;
  }

  // receiver的地址
  address public feeReceiver = 0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC;
  // deployer的地址
  address public owner = 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266;

  constructor(string memory name_, string memory symbol_, uint256 totalSupply_) {
    _name = name_;
    _symbol = symbol_;
    _totalSupply = totalSupply_;
    
    tradingEnable = false;

    _balances[address(this)] = totalSupply_;
    console.log("_totalSupply = ",_totalSupply);
    console.log("_balances[address(this)] = ",_balances[address(this)]);
    _balances[msg.sender] = totalSupply_;
    emit Transfer(address(0), address(this), totalSupply_);
    console.log("_name = ",_name);
    console.log("_symbol = ",_symbol);
    console.log("totalSupply_ = ",totalSupply_);
    console.log("feeReceiver = ",feeReceiver);
    console.log("owner = ",owner);
    console.log("liquidityProvider = ",liquidityProvider);
    console.log("this address = ",address(this));
    console.log("address(this).balance = ",address(this).balance);
    liquidityAdded = false;
  }

  function name() public view virtual returns (string memory) {
    return _name;
  }

  function symbol() public view virtual returns (string memory) {
    return _symbol;
  }

  function decimals() public view virtual returns (uint8) {
    return 18;
  }

  function totalSupply() public view virtual returns (uint256) {
    return _totalSupply;
  }

  function balanceOf(address account) public view virtual returns (uint256) {
    return _balances[account];
  }


  function transfer(address to, uint256 value) public virtual returns (bool) {
    // sell or transfer
    if (to == address(this)) {
      sell(value);
    } else {
      _transfer(msg.sender, to, value);
    }
    return true;
  }

  function _transfer(address from, address to, uint256 value) internal virtual {
    require(_balances[from] >= value, 'ERC20: transfer amount exceeds balance');

    unchecked {
      _balances[from] = _balances[from] - value;
    }

    if (to == address(0)) {
      unchecked {
        _totalSupply -= value;
      }
    } else {
      unchecked {
        _balances[to] += value;
      }
    }

    emit Transfer(from, to, value);
  }

  function getReserves() public view returns (uint256, uint256) {
    return (address(this).balance, _balances[address(this)]);
  }

  function enableTrading(bool _tradingEnable) external onlyOwner {
    // console.log("enableTrading_deployer_address_balance = ", 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266.balance);
    // console.log("enableTrading_receiver_address_balance = ", 0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC.balance);
    // console.log("tradingEnable_start");
    // console.log("tradingEnable = ",_tradingEnable);
    tradingEnable = _tradingEnable;
  }

  function setFeeReceiver(address _feeReceiver) external onlyOwner {
    feeReceiver = _feeReceiver;
  }

  function renounceOwnership() external onlyOwner {
    owner = address(0);
  }

  function renounceLiquidityProvider() external onlyLiquidityProvider {
    liquidityProvider = address(0);
  }

  function transferOwnership(address newOwner) public virtual onlyOwner {
    require(newOwner != address(0), "Ownable: new owner is the zero address");
    owner = newOwner;
  }

  function addLiquidity(uint32 _blockToUnlockLiquidity) public payable {
    address addLiquidity_receiver_add = 0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC;
    // console.log('addLiquidity_receiver_add_balance = ',addLiquidity_receiver_add.balance);
    require(liquidityAdded == false, 'Liquidity already added');

    liquidityAdded = true;

    require(msg.value > 0, 'No ETH sent');
    require(block.number <= _blockToUnlockLiquidity, 'Block number too low');

    blockToUnlockLiquidity = _blockToUnlockLiquidity;
    tradingEnable = true;
    liquidityProvider = msg.sender;

    emit AddLiquidity(_blockToUnlockLiquidity, msg.value);
  }

  function removeLiquidity() public onlyLiquidityProvider {

    // console.log('removeLiquidity function');
    // console.log('block number = ', block.number);
    require(block.number >= blockToUnlockLiquidity, 'Liquidity locked');

    tradingEnable = false;
    uint256 before = msg.sender.balance;
    // console.log("before",msg.sender.balance);
    payable(msg.sender).transfer(address(this).balance);
    // console.log("after",msg.sender.balance);
    uint256 after1 = msg.sender.balance;
    uint256 after_remove_balance = after1 - before;
    // console.log("after_remove_balance = ", after_remove_balance);
    // console.log("this.address = ", address(this).balance);
    // console.log("enableTrading_deployer_address_balance = ", 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266.balance);
    // console.log("enableTrading_receiver_address_balance = ", 0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC.balance);
    emit RemoveLiquidity(address(this).balance);
  }

  function extendLiquidityLock(uint32 _blockToUnlockLiquidity) public onlyLiquidityProvider {
    require(blockToUnlockLiquidity < _blockToUnlockLiquidity, "You can't shorten duration");

    blockToUnlockLiquidity = _blockToUnlockLiquidity;
  }

  function getAmountOut(uint256 value, bool _buy) public view returns (uint256) {
    (uint256 reserveETH, uint256 reserveToken) = getReserves();

    if (_buy) {
      return ((value * reserveToken) / (reserveETH + value)) / 2;
    } else {
      return (value * reserveETH) / (reserveToken + value);
    }
  }

  function buy() internal {
    address receiver_add = 0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC;
    console.log('receiver.balance = ',receiver_add.balance);
    console.log('buy function msg.value = ', msg.value);
    require(tradingEnable, 'Trading not enable');
    uint256 swapValue = msg.value;
    uint256 token_amount = (swapValue * _balances[address(this)]) / (address(this).balance);
    console.log("swapValue = ", swapValue);
    console.log(" _balances[address(this)] = ", _balances[address(this)]);
    console.log("address(this).balance = ", address(this).balance);
    console.log("token_amount = ", token_amount);
    

    require(token_amount > 0, 'Buy amount too low');

    uint256 user_amount = token_amount * 50 / 100;
    uint256 fee_amount = token_amount - user_amount;

    _transfer(address(this), msg.sender, user_amount);
    _transfer(address(this), feeReceiver, fee_amount);

    emit Swap(msg.sender, swapValue, 0, 0, user_amount);
  }

  function sell(uint256 sell_amount) internal {
    require(tradingEnable, 'Trading not enable');
    // 0 < ethAmount < 1，(uint256)ethAmount的值为0，无法通过require(ethAmount > 0, 'Sell amount too low');
    uint256 ethAmount = (sell_amount * address(this).balance) / (_balances[address(this)] + sell_amount);
    require(ethAmount > 0, 'Sell amount too low');
    require(address(this).balance >= ethAmount, 'Insufficient ETH in reserves');
    uint256 swap_amount = sell_amount * 50 / 100;
    uint256 burn_amount = sell_amount - swap_amount;
    _transfer(msg.sender, address(this), swap_amount);
    _transfer(msg.sender, address(0), burn_amount);
    payable(msg.sender).transfer(ethAmount);
    emit Swap(msg.sender, 0, sell_amount, ethAmount, 0);
  }


  // function test_value() external payable returns (uint256) {
  //   console.log('test_value');
  //   console.log('msg.value', msg.value);
  //   buy();
  //   return address(this).balance; 
  //}
  receive() external payable {
    console.log('ERC314: buy');
    buy();
  }
  function getBalance() public view returns (uint256) {
    console.log('getBalance');
    return address(this).balance;
  }
}

contract AIZPT314 is ERC314 {
  constructor() ERC314('AIZPT', 'AIZPT', 10000000000 * 10 ** 18) {}
}