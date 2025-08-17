import yfinance as yfn
import sqlite3
import json
import numpy as np
import datetime

close = 0 # declaring the variables
buy = 0
highest_price = 0

def find(stock_name): # the Function to find the stock status using symbol
    bullish = False
    
    stock = yfn.Ticker(stock_name)
    data = stock.history(period="1mo")
    
    if data.empty:
       print(f"No data found for {stock_name}")
       stocks.remove(item)
       return False, 0  # or some sensible default
    last_close = data["Close"].iloc[-1]
    sma = round(data["Close"].mean(), 2)
    
    delta = data["Close"].diff()
    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)
    avg_gain = gain.rolling(window=14).mean().iloc[-1]
    avg_loss = loss.rolling(window=14).mean().iloc[-1]
    
    if avg_loss == 0:
        rsi = 100
    else:
        rs = avg_gain / avg_loss
        rsi = round(100 - (100 / (1 + rs)), 2)
    
    ema_12 = data["Close"].ewm(span=12, adjust=False).mean()
    ema_26 = data["Close"].ewm(span=26, adjust=False).mean()
    macd = ema_12 - ema_26
    signal = macd.ewm(span=9, adjust=False).mean()
    
    #all the details about the stock analysed
    print("SMA:", sma)
    print("RSI:", rsi)
    print("MACD:", round(macd.iloc[-1], 2))
    print("Signal Line:", round(signal.iloc[-1], 2))
    print("Last Close Price:", round(last_close, 2))
    
    if last_close >= sma: # check if the stock is bulllish
        if 40 <= rsi <= 70:
            bullish = True
    return bullish , last_close


with open("Stocks.json", "r") as f: # reading the file for the list of stocks to analyse
    stocks = json.load(f)["stocks"]

for item in stocks[:]:
    bullish, close = find(item)
    print(bullish)
    
    if bullish:
        conn = sqlite3.connect("trades.db") # using sqlite to keep track of the paper trades.
        cursor = conn.cursor()
        
        
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS trades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            buy REAL,
            sell REAL,
            quantity INTEGER,
            total REAL,
            highest_price REAL,
            status TEXT,
            date_buy TEXT,
            date_sell TEXT,
            profit REAL
        )
        """)
        
        
        conn.commit()
        
        with open("stock_2.json", "r") as f:
            curr_data = json.load(f)["stocks"]

        if item not in curr_data:
            curr_data.append(item)
            stocks.remove(item)

        with open("stock_2.json", "w") as f:
            json.dump({"stocks": curr_data}, f)

        with open("Stocks.json", "w") as f:
            json.dump({"stocks": stocks}, f)
        
        quantity = round(200000 // close)
        total = quantity * close
        status = "Holding"
        date_buy = str(datetime.date.today())
        
        cursor.execute("""
        INSERT INTO trades (name, buy, sell, quantity, total, highest_price, status, date_buy, date_sell)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (item, close, 0, quantity, total, close, status, date_buy, ""))
        
        conn.commit()
        conn.close()
