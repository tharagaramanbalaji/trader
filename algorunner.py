# simple_algo.py
import time
import subprocess
import sys
from datetime import datetime
import os

class SimpleAlgoRunner:
    def __init__(self):
        self.main_script = "main.py"
        
    def run_trading_analysis(self):
        """Run your existing main.py script"""
        try:
            print(f"🤖 {datetime.now().strftime('%H:%M:%S')} - Running trading analysis...")
            
            # Run your existing main.py
            result = subprocess.run([sys.executable, self.main_script], 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                print("✅ Trading analysis completed successfully!")
                # Extract key info from output
                output_lines = result.stdout.split('\n')
                for line in output_lines:
                    if 'buy signal(s) found' in line or 'ML SUMMARY' in line:
                        print(f"   📊 {line.strip()}")
            else:
                print(f"❌ Error: {result.stderr}")
                
        except Exception as e:
            print(f"❌ Error running analysis: {e}")
    
    def scan_and_alert(self):
        """Simple scan that checks for new signals"""
        print(f"\n🔍 {datetime.now().strftime('%H:%M:%S')} - Quick Market Scan")
        
        # Check if we have recent signal files
        signal_files = ['HCLTECH_signals.csv', 'BAJAJ-AUTO_signals.csv', 'TECHM_signals.csv']
        
        for file in signal_files:
            file_path = f"data/{file}"
            if os.path.exists(file_path):
                # Check file modification time
                mod_time = os.path.getmtime(file_path)
                time_diff = time.time() - mod_time
                
                if time_diff < 3600:  # Less than 1 hour old
                    stock_name = file.replace('_signals.csv', '')
                    print(f"🚨 {stock_name}: Recent signals detected!")
                else:
                    stock_name = file.replace('_signals.csv', '')
                    print(f"⏳ {stock_name}: No recent signals")
    
    def run_continuous(self, interval_minutes=30):
        """Run the algo continuously"""
        print("🚀 Simple Trading Algo Started!")
        print(f"📅 Will run every {interval_minutes} minutes")
        print("🛑 Press Ctrl+C to stop")
        
        while True:
            try:
                # Run full analysis
                self.run_trading_analysis()
                
                # Quick scan
                self.scan_and_alert()
                
                # Wait for next run
                print(f"⏰ Next run in {interval_minutes} minutes...")
                time.sleep(interval_minutes * 60)
                
            except KeyboardInterrupt:
                print("\n🛑 Algo stopped by user")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
                print(f"⏰ Retrying in {interval_minutes} minutes...")
                time.sleep(interval_minutes * 60)

if __name__ == "__main__":
    algo = SimpleAlgoRunner()
    
    # Run once immediately
    print("🎯 Running initial analysis...")
    algo.run_trading_analysis()
    
    # Ask if user wants continuous mode
    choice = input("\n🤖 Start continuous mode? (y/n): ").lower()
    
    if choice == 'y':
        interval = input("📅 Run every X minutes (default 30): ")
        try:
            interval = int(interval) if interval else 30
        except:
            interval = 30
            
        algo.run_continuous(interval)
    else:
        print("✅ Single run completed!")