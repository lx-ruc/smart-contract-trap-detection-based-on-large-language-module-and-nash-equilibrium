debt = {"player1":100000, "player2":200000}
collateral = {"player1":100,"player2":100}
exchange_rate = 4000

def get_payoff(debt,collateral,exchange_rate):
    payoff = [-1,-1]
    # payoff[0] -= collateral["player1"]*exchange_rate - debt["player1"]
    # payoff[1] += collateral["player1"]*exchange_rate - debt["player1"]
    
    payoff[0] -= collateral["player2"]*exchange_rate - debt["player2"]
    payoff[1] += collateral["player2"]*exchange_rate - debt["player2"]
    
    return payoff

def get_price():
    
    return 1000

payoff = get_payoff(debt,collateral,exchange_rate)

print(payoff)