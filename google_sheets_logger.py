# google_sheets_logger.py
import gspread
from google.oauth2.service_account import Credentials
import pandas as pd
from datetime import datetime
import os
from typing import Dict

class GoogleSheetsLogger:
    def __init__(self, credentials_file='credentials.json', spreadsheet_name='Trade_log'):
        """Initialize Google Sheets connection"""
        self.credentials_file = credentials_file
        self.spreadsheet_name = spreadsheet_name
        self.client = None
        self.spreadsheet = None
        self.setup_connection()
        
    def setup_connection(self):
        """Setup Google Sheets API connection"""
        try:
            # Define the scope
            scope = [
                'https://www.googleapis.com/auth/spreadsheets',
                'https://www.googleapis.com/auth/drive'
            ]
            
            # Load credentials
            if not os.path.exists(self.credentials_file):
                print(f"ERROR: Credentials file {self.credentials_file} not found")
                return
                
            print(f"INFO: Loading credentials from {self.credentials_file}")
            creds = Credentials.from_service_account_file(self.credentials_file, scopes=scope)
            self.client = gspread.authorize(creds)
            print("INFO: Google Sheets client authorized successfully")
            
            # Try to open existing spreadsheet or create new one
            try:
                self.spreadsheet = self.client.open(self.spreadsheet_name)
                print(f"SUCCESS: Connected to existing spreadsheet: {self.spreadsheet_name}")
            except gspread.SpreadsheetNotFound:
                self.spreadsheet = self.client.create(self.spreadsheet_name)
                print(f"SUCCESS: Created new spreadsheet: {self.spreadsheet_name}")
                
            self.setup_worksheets()
            print(f"INFO: Spreadsheet URL: https://docs.google.com/spreadsheets/d/{self.spreadsheet.id}")
            
        except Exception as e:
            print(f"ERROR: Error setting up Google Sheets connection: {e}")
            self.client = None
            
    def setup_worksheets(self):
        """Setup required worksheets with headers"""
        worksheets_config = {
            'Trade Signals': [
                'Date', 'Stock', 'Signal Type', 'Price', 'RSI', 'SMA20', 'SMA50',
                'ML Prediction', 'ML Confidence', 'Action'
            ],
            'Trade Log': [
                'Trade ID', 'Stock', 'Buy Date', 'Buy Price', 'Sell Date', 'Sell Price',
                'Hold Days', 'P&L (%)', 'P&L Amount', 'Result', 'Strategy'
            ],
            'Summary P&L': [
                'Stock', 'Total Trades', 'Winning Trades', 'Losing Trades', 'Win Rate (%)',
                'Total P&L (%)', 'Avg P&L per Trade (%)', 'Best Trade (%)', 'Worst Trade (%)',
                'Last Updated'
            ],
            'ML Performance': [
                'Stock', 'Model Type', 'Accuracy', 'Prediction', 'Confidence', 'Date Trained'
            ]
        }
        
        for sheet_name, headers in worksheets_config.items():
            try:
                # Try to get existing worksheet
                worksheet = self.spreadsheet.worksheet(sheet_name)
                print(f"INFO: Found existing worksheet: {sheet_name}")
            except gspread.WorksheetNotFound:
                # Create new worksheet
                worksheet = self.spreadsheet.add_worksheet(title=sheet_name, rows=1000, cols=len(headers))
                print(f"INFO: Created worksheet: {sheet_name}")
                
            # Set headers if worksheet is empty
            existing_headers = worksheet.row_values(1) if worksheet.row_count > 0 else []
            if existing_headers != headers:
                worksheet.clear()
                worksheet.append_row(headers)
                print(f"INFO: Set headers for {sheet_name}")
                
    def log_trade_signals(self, stock: str, signals_df: pd.DataFrame, ml_predictions: Dict = None):
        """Log trade signals to Google Sheets"""
        if not self.client or signals_df.empty:
            print("WARNING: Google Sheets not connected or no signals to log")
            return
            
        try:
            worksheet = self.spreadsheet.worksheet('Trade Signals')
            
            for _, signal in signals_df.iterrows():
                # Get ML prediction for this stock
                ml_pred = ""
                ml_conf = ""
                if ml_predictions:
                    # Get best performing model from your simplified ML structure
                    best_model = max(ml_predictions.keys(), 
                                   key=lambda k: ml_predictions[k].get('accuracy', 0))
                    ml_pred = ml_predictions[best_model]['prediction']
                    ml_conf = round(ml_predictions[best_model]['confidence'], 3)
                
                row_data = [
                    str(signal['Date']),  # Convert to string to avoid datetime issues
                    stock,
                    'BUY_SIGNAL',
                    round(float(signal['Close']), 2),
                    round(float(signal['rsi']), 2),
                    round(float(signal['sma20']), 2),
                    round(float(signal['sma50']), 2),
                    ml_pred,
                    ml_conf,
                    'SIGNAL_GENERATED'
                ]
                
                worksheet.append_row(row_data)
                
            print(f"SUCCESS: Logged {len(signals_df)} signals for {stock}")
            
        except Exception as e:
            print(f"ERROR: Error logging trade signals: {e}")
            
    def log_trades(self, stock: str, trades_df: pd.DataFrame):
        """Log completed trades to Google Sheets"""
        if not self.client or trades_df.empty:
            print("WARNING: Google Sheets not connected or no trades to log")
            return
            
        try:
            worksheet = self.spreadsheet.worksheet('Trade Log')
            
            for index, trade in trades_df.iterrows():
                # Calculate P&L amount (assuming ₹10,000 investment per trade)
                investment_amount = 10000
                pnl_amount = (float(trade['P&L (%)']) / 100) * investment_amount
                
                row_data = [
                    f"{stock}_{index+1}",  # Trade ID
                    stock,
                    str(trade['Buy Date']),
                    float(trade['Buy Price']),
                    str(trade['Sell Date']),
                    float(trade['Sell Price']),
                    5,  # Hold days
                    float(trade['P&L (%)']),
                    round(pnl_amount, 2),
                    str(trade['Result']),
                    'RSI_SMA_STRATEGY'
                ]
                
                worksheet.append_row(row_data)
                
            print(f"SUCCESS: Logged {len(trades_df)} trades for {stock}")
            
        except Exception as e:
            print(f"ERROR: Error logging trades: {e}")
            
    def update_summary_pnl(self, all_trades_data: Dict[str, pd.DataFrame]):
        """Update summary P&L worksheet"""
        if not self.client:
            print("WARNING: Google Sheets not connected. Skipping summary update.")
            return
            
        try:
            worksheet = self.spreadsheet.worksheet('Summary P&L')
            
            # Clear existing data except headers
            worksheet.clear()
            headers = [
                'Stock', 'Total Trades', 'Winning Trades', 'Losing Trades', 'Win Rate (%)',
                'Total P&L (%)', 'Avg P&L per Trade (%)', 'Best Trade (%)', 'Worst Trade (%)',
                'Last Updated'
            ]
            worksheet.append_row(headers)
            
            for stock, trades_df in all_trades_data.items():
                if trades_df.empty:
                    # Log stocks with no trades
                    row_data = [stock, 0, 0, 0, 0, 0, 0, 0, 0, datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
                    worksheet.append_row(row_data)
                    continue
                    
                total_trades = len(trades_df)
                winning_trades = len(trades_df[trades_df['Result'] == 'Win'])
                losing_trades = len(trades_df[trades_df['Result'] == 'Loss'])
                win_rate = (winning_trades / total_trades) * 100 if total_trades > 0 else 0
                total_pnl = trades_df['P&L (%)'].sum()
                avg_pnl = trades_df['P&L (%)'].mean()
                best_trade = trades_df['P&L (%)'].max()
                worst_trade = trades_df['P&L (%)'].min()
                
                row_data = [
                    stock,
                    total_trades,
                    winning_trades,
                    losing_trades,
                    round(win_rate, 2),
                    round(total_pnl, 2),
                    round(avg_pnl, 2),
                    round(best_trade, 2),
                    round(worst_trade, 2),
                    datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                ]
                
                worksheet.append_row(row_data)
                
            print("SUCCESS: Updated Summary P&L")
            
        except Exception as e:
            print(f"ERROR: Error updating summary P&L: {e}")
            
    def log_ml_performance(self, stock: str, ml_predictions: Dict):
        """Log ML model performance to Google Sheets"""
        if not self.client or not ml_predictions:
            print("WARNING: Google Sheets not connected or no ML data to log")
            return
            
        try:
            worksheet = self.spreadsheet.worksheet('ML Performance')
            
            for model_type, results in ml_predictions.items():
                row_data = [
                    stock,
                    model_type,
                    round(results['accuracy'], 4),
                    results['prediction'],
                    round(results['confidence'], 3),
                    datetime.now().strftime('%Y-%m-%d')
                ]
                
                worksheet.append_row(row_data)
                
            print(f"SUCCESS: Logged ML performance for {stock}")
            
        except Exception as e:
            print(f"ERROR: Error logging ML performance: {e}")
            
    def get_spreadsheet_url(self):
        """Get the URL of the spreadsheet"""
        if self.spreadsheet:
            return f"https://docs.google.com/spreadsheets/d/{self.spreadsheet.id}"
        return None