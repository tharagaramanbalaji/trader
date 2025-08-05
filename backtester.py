# backtester.py
import pandas as pd

def simulate_trades(df: pd.DataFrame, hold_days=5) -> pd.DataFrame:
    trades = []
    
    # Ensure we have a clean DataFrame with proper indexing
    df = df.reset_index(drop=True)
    
    # Define column positions based on your CSV structure
    # Date,Close,High,Low,Open,Volume,rsi,sma20,sma50,buy_signal
    DATE_COL = 0
    CLOSE_COL = 1
    BUY_SIGNAL_COL = 9
    
    print(f"DataFrame shape: {df.shape}")
    print(f"Buy signal column data type: {df.iloc[:, BUY_SIGNAL_COL].dtype}")
    print(f"Unique buy signal values: {df.iloc[:, BUY_SIGNAL_COL].unique()}")
    
    for i in range(len(df)):
        try:
            # Use .iat with hardcoded column positions
            signal = df.iat[i, BUY_SIGNAL_COL]
            
            # Handle both boolean True and string "True"
            if signal is True or signal == "True" or signal == True:
                print(f"FOUND BUY SIGNAL at row {i}: {signal}")
                buy_date = df.iat[i, DATE_COL]
                buy_price = float(df.iat[i, CLOSE_COL])

                sell_index = i + hold_days
                if sell_index >= len(df):
                    print(f"Skipping - not enough future data (need row {sell_index}, have {len(df)})")
                    continue

                sell_date = df.iat[sell_index, DATE_COL]
                sell_price = float(df.iat[sell_index, CLOSE_COL])
                pnl_percent = ((sell_price - buy_price) / buy_price) * 100
                win_flag = "Win" if pnl_percent > 0 else "Loss"

                trades.append({
                    "Buy Date": buy_date,
                    "Buy Price": round(buy_price, 2),
                    "Sell Date": sell_date,
                    "Sell Price": round(sell_price, 2),
                    "P&L (%)": round(pnl_percent, 2),
                    "Result": win_flag
                })
                
                print(f"Trade executed: Buy on {buy_date} at {buy_price}")
                
        except Exception as e:
            print(f"Error processing row {i}: {e}")
            continue

    print(f"Total trades executed: {len(trades)}")
    return pd.DataFrame(trades)