import os
import yfinance as yf
import pandas as pd
from strategy import add_indicators, generate_buy_signals
from utils.logger import setup_logger
from backtester import simulate_trades
from ml_predictor import NextDayPredictor
from google_sheets_logger import GoogleSheetsLogger

logger = setup_logger("main")

stocks = ["HCLTECH.NS", "BAJAJ-AUTO.NS", "TECHM.NS"]
DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)

# Initialize Google Sheets logger
sheets_logger = GoogleSheetsLogger()

def process_stock(ticker):
    logger.info(f"Processing {ticker}...")
    df = yf.download(ticker, period="6mo", interval="1d")
    df.dropna(inplace=True)
    
    # Fix the MultiIndex columns issue from yfinance
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.droplevel(1)
    
    df.reset_index(inplace=True)
    df = add_indicators(df)
    df = generate_buy_signals(df)

    signal_days = df[df["buy_signal"] == True]
    
    if not signal_days.empty:
        logger.info(f"{ticker}: {len(signal_days)} buy signal(s) found.")
    else:
        logger.info(f"{ticker}: No buy signals in last 6 months.")
    
    # Save complete stock data
    output_file = os.path.join(DATA_DIR, f"{ticker.replace('.NS', '')}_data.csv")
    df.to_csv(output_file, index=False)
    logger.info(f"Complete stock data saved to {output_file}")
    
    # Run backtesting
    trades_df = simulate_trades(df, hold_days=5)
    output_file = os.path.join(DATA_DIR, f"{ticker.replace('.NS', '')}_trades.csv")
    trades_df.to_csv(output_file, index=False)
    logger.info(f"Backtest trades saved to {output_file}")
    
    # Save signal days
    output_file = os.path.join(DATA_DIR, f"{ticker.replace('.NS', '')}_signals.csv")
    signal_days.to_csv(output_file, index=False)
    logger.info(f"Signals saved to {output_file}")
    
    # ML Prediction (simplified)
    print(f"\n{'='*50}")
    print(f"ML ANALYSIS FOR {ticker.replace('.NS', '')}")
    print(f"{'='*50}")
    
    predictor = NextDayPredictor()
    ml_predictions = predictor.train_and_predict(df)
    
    # Save simple ML results
    ml_data = []
    for model_name, result in ml_predictions.items():
        ml_data.append({
            'Stock': ticker.replace('.NS', ''),
            'Model': model_name,
            'Accuracy': result['accuracy'],
            'Next_Day_Prediction': result['prediction'],
            'Confidence': result['confidence']
        })
    
    ml_df = pd.DataFrame(ml_data)
    output_file = os.path.join(DATA_DIR, f"{ticker.replace('.NS', '')}_ml_predictions.csv")
    ml_df.to_csv(output_file, index=False)
    logger.info(f"ML predictions saved to {output_file}")
    
    # Google Sheets Logging (FIXED)
    stock_name = ticker.replace('.NS', '')
    
    # Log trade signals - Pass the DataFrame, not individual signal data
    if not signal_days.empty:
        sheets_logger.log_trade_signals(stock_name, signal_days, ml_predictions)
    
    # Log trades
    if not trades_df.empty:
        sheets_logger.log_trades(stock_name, trades_df)
    
    # Log ML performance
    sheets_logger.log_ml_performance(stock_name, ml_predictions)
    
    return ml_predictions, trades_df

# main.py - Fix the ML summary printing
if __name__ == "__main__":
    all_ml_results = {}
    all_trades_data = {}
    
    for stock in stocks:
        ml_results, trades_df = process_stock(stock)
        all_ml_results[stock] = ml_results
        all_trades_data[stock.replace('.NS', '')] = trades_df
        
    # Update summary P&L in Google Sheets
    sheets_logger.update_summary_pnl(all_trades_data)
    
    # Create summary report (FIXED)
    summary_data = []
    for stock, models in all_ml_results.items():
        for model_type, results in models.items():
            summary_data.append({
                'Stock': stock.replace('.NS', ''),
                'Model': model_type.upper(),
                'Accuracy': results['accuracy'],           
                'Prediction': results['prediction'],       
                'Confidence': results['confidence']        
            })
    
    summary_df = pd.DataFrame(summary_data)
    output_file = os.path.join(DATA_DIR, "ml_summary_report.csv")
    summary_df.to_csv(output_file, index=False)
    logger.info(f"ML summary report saved to {output_file}")
    
    print(f"\nSUCCESS: All results saved to '{DATA_DIR}' folder")
    
    print("\n=== ML PREDICTION SUMMARY ===")
    print(summary_df.to_string(index=False))
    
    # Print Google Sheets URL
    sheets_url = sheets_logger.get_spreadsheet_url()
    if sheets_url:
        print(f"\nGOOGLE SHEETS DASHBOARD: {sheets_url}")
        print("\nTABS AVAILABLE:")
        print("   • Trade Signals - All buy signals with ML predictions")
        print("   • Trade Log - Complete trade history with P&L")
        print("   • Summary P&L - Win rates and performance metrics")
        print("   • ML Performance - Model accuracy and predictions")
    else:
        print("\nERROR: Google Sheets integration not available")