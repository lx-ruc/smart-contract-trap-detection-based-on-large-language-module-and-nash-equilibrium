



contract Token {
    // 允许 msg.sender 授权 spender 使用一定数量的代币
    function approve(address spender, uint256 amount)
     public returns (bool) {
        allowance[msg.sender][spender] = amount;
        return true;
    }
    
    // 从 sender 地址转移代币到 recipient 地址，转移数量要小于授权数量
    function transferFrom(address sender, address recipient,
     uint256 amount) public returns (bool) {
        require(balanceOf[sender] >= amount, "Insufficient balance");
        require(allowance[sender][msg.sender] >= amount, "Allowance exceeded");

        balanceOf[sender] -= amount;
        balanceOf[recipient] += amount;
        allowance[sender][msg.sender] -= amount;
        return true;
    }
}






