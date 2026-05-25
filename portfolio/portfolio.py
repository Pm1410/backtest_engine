import numpy as np
class Portfolio():
    def __init__(self,cash=10000,fees=0.001):
        self.cash=cash
        self.initial_cash=cash
        self.fees=fees
        self.shares=0
        self.position=0
        self.equity_curve=[]
        self.trades=[]
        self.action=0
        self.entry_price=0
        self.buy_fee=0
        self.entry_date=''
        self.total_trades = 0
        self.wins=0
        self.losses=0

    def buy(self,price,date):
        self.entry_date = date
        slippage = np.random.uniform(0.0001,0.0005)
        price = price * (1 + slippage)

        self.buy_fee = self.cash * self.fees
        usable_cash = self.cash - self.buy_fee
        self.shares = usable_cash / price
        self.cash = 0
        self.position=1
        self.entry_price=price      
        return self.cash
    
    def sell(self,price,date):
        slippage = np.random.uniform(0.0001,0.0005)
        price=price * (1 - slippage)

        trade_value = self.shares * price 
        sell_fee = trade_value * self.fees 
        self.cash = trade_value - sell_fee
        pnl = trade_value - sell_fee - (self.entry_price * self.shares) - self.buy_fee

        if pnl > 0:
            self.wins+=1
        elif pnl < 0:
            self.losses+=1

        self.trades.append({
        "entry_price": self.entry_price,
        "exit_price": price,
        "shares": self.shares,
        "pnl": pnl,
        "buy_fee": self.buy_fee,
        "sell_fee": sell_fee,
        "entry_date": self.entry_date,
        "exit_date":date
            })
        self.shares=0
        self.position=0
        self.total_trades+=1
        return self.cash,pnl
    

    def update_equity(self, price,date=None):

        if self.position == 1:

            equity = self.shares * price

        else:

            equity = self.cash

        self.equity_curve.append({"date":date,"equity":equity})

        return equity
    
    def final_value(self, current_price): 
        if self.position == 1: 
            return self.shares * current_price + self.cash
        return self.cash

    def unrealized_pnl(self, price):
        if self.position == 0: 
            return 0 
        return ( (price - self.entry_price) * self.shares )
    
    def summary(self):
        latest_equity = ( self.equity_curve[-1]["equity"] if self.equity_curve else self.cash )
        return {
        "initial_cash" :self.initial_cash,
        "final_value": latest_equity,
        "total_trades": self.total_trades,
        "wins": self.wins,
        "losses": self.losses
    }