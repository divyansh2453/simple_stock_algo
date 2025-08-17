import yfinance as yfn
import pandas as pd
import json
import sqlite3
import datetime 

today_close = 0

def get_highest_close(stock_symbol):# get highest close price from the table
    conn = sqlite3.connect("trades.db")
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT highest_price FROM trades
        WHERE name = ?
        ORDER BY id DESC
        LIMIT 1
    """, (stock_symbol,))
    
    result = cursor.fetchone()
    conn.close()
    
    if result:
        return result[0]
    else:
        return None

def get_quantity(stock_symbol):
    conn = sqlite3.connect("trades.db")
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT quantity FROM trades
        WHERE name = ?
        ORDER BY id DESC
        LIMIT 1
    """, (stock_symbol,))
    
    result = cursor.fetchone()
    conn.close()
    
    if result:
        return result[0]  # return the quantity
    else:
        return None

def get_buy_price(stock_symbol):
    conn = sqlite3.connect("trades.db")
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT buy FROM trades
        WHERE name = ?
        ORDER BY id DESC
        LIMIT 1
    """, (stock_symbol,))
    
    result = cursor.fetchone()
    conn.close()
    
    if result:
        return result[0]  # return the buy price
    else:
        return None


def check_sell(stock_symbol, highest_close): # analyse if we should sell the stock 
    stock = yfn.Ticker(stock_symbol)
    data = stock.history(period="1d")
    
    if data.empty:
        print(f"No data for {stock_symbol}")
        return False
    
    today_close = data["Close"].iloc[-1]
    
    if today_close < 0.99 * highest_close:
        return True
    else:
        return False


with open("stock_2.json","r") as f:
    stock_data = json.load(f)

with open("Stocks.json", "r") as f:
    stocks = json.load(f)["stocks"]

stock_2 = stock_data["stocks"]

for item in list(stock_2):
    sell_status = False
    print(item)
    highest_close = get_highest_close(item)
    print(f"Highest close for {item}: {highest_close}")
    stock_name = item 
    stock = yfn.Ticker(stock_name)
    data = stock.history(period="1d")  # get only the last trading day's data
    if data.empty:
        continue
    last_close = data["Close"].iloc[-1]
    sell_status = check_sell(item, highest_close)
    if sell_status:
        status = "Sold"
        date_sell = datetime.date.today()
        sell = last_close
        qnty = get_quantity(item)
        buy = get_buy_price(item)
        profit = (sell * qnty) - (buy * qnty) 
        conn = sqlite3.connect("trades.db")
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE trades
            SET sell = ?, date_sell = ?, status = ?, profit = ?
            WHERE id = (
                SELECT id FROM trades
                WHERE name = ? AND status = 'Holding'
                ORDER BY id DESC
                LIMIT 1
            )
        """, (sell, str(date_sell), status, profit, item))
        
        conn.commit()
        conn.close()
        
        if item in stock_2:
            stock_2.remove(item)
        
        if item not in stocks:
            stocks.append(item)

with open("Stocks.json", "w") as f:
    json.dump({"stocks": stocks}, f, indent=4)

with open("stock_2.json", "w") as f:
    json.dump({"stocks": stock_2}, f, indent=4)
