# strategy.py
import pandas as pd
from ta.momentum import RSIIndicator
from ta.trend import SMAIndicator

def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add RSI, 20-DMA, and 50-DMA to a stock dataframe.
    """
    df = df.copy()
    close_series = df["Close"].squeeze()
    df["rsi"] = RSIIndicator(close_series).rsi()
    df["sma20"] = SMAIndicator(close_series, window=20).sma_indicator()
    df["sma50"] = SMAIndicator(close_series, window=50).sma_indicator()
    return df

def generate_buy_signals(df: pd.DataFrame) -> pd.DataFrame:
    """
    Generate buy signals based on RSI < 30 and 20-DMA crossover.
    """
    df = df.copy()
    
    # Individual conditions for debugging
    rsi_condition = df["rsi"] < 40
    sma_bullish = df["sma20"] > df["sma50"]
    crossover = (df["sma20"] > df["sma50"]) & df["sma20"].shift(1) <= df["sma50"].shift(1)
    
    # Debug: Print condition counts
    print(f"RSI < 30 days: {rsi_condition.sum()}")
    print(f"SMA20 > SMA50 days: {sma_bullish.sum()}")
    print(f"Recent crossover days: {crossover.sum()}")
    
    df["buy_signal"] = rsi_condition & sma_bullish 
    
    # Debug: Print final signal count
    print(f"Total buy signals: {df['buy_signal'].sum()}")
    
    return df