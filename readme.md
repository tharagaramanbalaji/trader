# 🤖 Automated Trading Bot with ML Predictions

A comprehensive Python-based trading system that analyzes Indian stock markets using technical indicators, machine learning predictions, and automated backtesting. The system includes Google Sheets integration for real-time monitoring and automated scheduling capabilities.

## 🌟 Features

- **📊 Technical Analysis**: RSI, SMA20, SMA50 indicators with customizable buy signals
- **🤖 Machine Learning**: Random Forest and Logistic Regression models for next-day price predictions
- **📈 Backtesting**: Automated trade simulation with P&L analysis
- **📱 Google Sheets Integration**: Real-time logging and dashboard creation
- **⏰ Automated Scheduling**: Continuous monitoring with customizable intervals
- **📋 Comprehensive Logging**: Detailed logs and CSV exports for all analysis

## 🎯 Stock Coverage

Currently configured for Indian market stocks:
- **HCLTECH.NS** - HCL Technologies
- **BAJAJ-AUTO.NS** - Bajaj Auto
- **TECHM.NS** - Tech Mahindra

## 🛠️ Installation

### Prerequisites
- Python 3.8+
- Google Cloud Service Account (for Sheets integration)

### Setup
1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/trading-bot.git
   cd trading-bot
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Google Sheets (Optional)**
   - Create a Google Cloud Service Account
   - Download credentials as `credentials.json`
   - Place in the project root directory

## 🚀 Usage

### Option 1: One-Click Execution
```bash
# Windows - Double-click
algorun.bat

# Or run directly
python main.py
```

### Option 2: Automated Continuous Mode
```bash
# 30-minute intervals
python algorunner.py

# Custom intervals
python -c "from algorunner import SimpleAlgoRunner; SimpleAlgoRunner().run_continuous(15)"
```

### Option 3: Individual Components
```bash
# Full analysis
python main.py

# Quick market scan
python quick_scan.py
```

## 📊 Output Files

The system generates comprehensive data in the `data/` folder:

### CSV Files
- `{STOCK}_data.csv` - Complete stock data with indicators
- `{STOCK}_signals.csv` - Buy signals with technical indicators
- `{STOCK}_trades.csv` - Backtesting results with P&L
- `{STOCK}_ml_predictions.csv` - ML model predictions
- `ml_summary_report.csv` - Combined ML analysis

### Logs
- `logs/data_fetch.log` - System execution logs
- `algo_scheduler.log` - Automated scheduling logs

## 🔧 Configuration

### Trading Strategy
Edit `strategy.py` to customize:
```python
# RSI threshold (default: < 40)
rsi_condition = df["rsi"] < 40

# SMA crossover strategy
sma_bullish = df["sma20"] > df["sma50"]
```

### Stock Selection
Update `main.py`:
```python
stocks = ["HCLTECH.NS", "BAJAJ-AUTO.NS", "TECHM.NS", "NEWSTOCK.NS"]
```

### Backtesting Parameters
Modify `backtester.py`:
```python
# Hold period (default: 5 days)
trades_df = simulate_trades(df, hold_days=5)
```

## 📈 Google Sheets Dashboard

When configured, the system creates:
- **Trade Signals** - All buy signals with ML predictions
- **Trade Log** - Complete trade history with P&L
- **Summary P&L** - Win rates and performance metrics  
- **ML Performance** - Model accuracy and predictions

## 🤖 Machine Learning Models

### Models Used
1. **Random Forest Classifier**
   - 50 estimators, max depth 5
   - Features: RSI, MACD, price change, volume ratio

2. **Logistic Regression**
   - Standard configuration with scaling
   - Same feature set as Random Forest

### Performance Metrics
- **Accuracy scores** for model evaluation
- **Confidence levels** for predictions
- **Classification reports** with precision/recall

## 📅 Automated Scheduling

The system supports multiple automation modes:

### Batch File Options
1. **Run once** - Single analysis execution
2. **30-minute intervals** - Continuous monitoring
3. **15-minute intervals** - High-frequency monitoring

### Custom Scheduling
```python
# Every 15 minutes during market hours
algo.run_continuous(15)

# Daily at specific times
schedule.every().day.at("09:30").do(run_analysis)
```

## 📊 Example Output

```
==================================================
ML ANALYSIS FOR HCLTECH
==================================================

[ML SUMMARY] HCLTECH:
  Random Forest: UP (0.644 confidence, 0.591 accuracy)
  Logistic Regression: DOWN (0.586 confidence, 0.500 accuracy)

=== ML PREDICTION SUMMARY ===
     Stock          Model  Accuracy Prediction  Confidence
0  HCLTECH  RANDOM FOREST     0.591         UP       0.644
1  HCLTECH  LOGISTIC REGRESSION     0.500       DOWN       0.586

GOOGLE SHEETS DASHBOARD: https://docs.google.com/spreadsheets/d/[YOUR_ID]
```

## 🗂️ Project Structure

```
trading-bot/
├── main.py                 # Main execution script
├── strategy.py            # Technical analysis strategies
├── ml_predictor.py        # Machine learning models
├── backtester.py          # Trade simulation engine
├── google_sheets_logger.py # Google Sheets integration
├── algorunner.py          # Automated scheduling
├── algorun.bat           # Windows batch runner
├── quick_scan.py         # Lightweight market scanner
├── credentials.json      # Google Cloud credentials (not in repo)
├── utils/
│   └── logger.py         # Logging utilities
├── data/                 # Generated analysis files
└── logs/                 # System logs
```

## ⚠️ Disclaimer

This trading bot is for **educational and research purposes only**. 

- **Not Financial Advice**: This system does not provide financial advice
- **Market Risk**: Trading involves substantial risk of loss
- **Paper Trading Recommended**: Test thoroughly before any real trading
- **No Guarantees**: Past performance does not guarantee future results

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🛠️ Support

For issues and questions:
- **GitHub Issues**: Report bugs and feature requests
- **Documentation**: Check code comments for implementation details
- **Logs**: Review `logs/data_fetch.log` for troubleshooting

## 🙏 Acknowledgments

- **yfinance** - Yahoo Finance data
- **scikit-learn** - Machine learning models
- **pandas** - Data manipulation
- **gspread** - Google Sheets integration
- **technical-analysis-library-in-python** - Technical indicators

---

**⭐ Star this repository if you find it helpful!**