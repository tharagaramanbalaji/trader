@echo off
REM simple_trading_algo.bat
echo 🤖 Simple Trading Algorithm
echo ==========================
echo.

cd /d "%~dp0"

echo 🎯 Choose mode:
echo 1. Run once
echo 2. Run continuously (every 30 minutes)
echo 3. Run continuously (every 15 minutes)
echo.

set /p choice="Enter choice (1-3): "

if "%choice%"=="1" (
    echo 🚀 Running single analysis...
    python main.py
    pause
) else if "%choice%"=="2" (
    echo 🚀 Starting continuous mode (30 min intervals)...
    python simple_algo.py
) else if "%choice%"=="3" (
    echo 🚀 Starting continuous mode (15 min intervals)...
    python -c "from simple_algo import SimpleAlgoRunner; SimpleAlgoRunner().run_continuous(15)"
) else (
    echo ❌ Invalid choice
    pause
)