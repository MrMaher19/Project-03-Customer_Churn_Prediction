@echo off
REM Quick Start Script for Churn Prediction Dashboard

echo.
echo ====================================
echo  Churn Prediction Dashboard
echo  Quick Start
echo ====================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python not found. Please install Python 3.8+
    pause
    exit /b 1
)

echo [1/3] Checking dependencies...
pip install --quiet -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Could not install dependencies
    pause
    exit /b 1
)
echo [OK] Dependencies installed

echo.
echo [2/3] Verifying model files...
if not exist "churn_prediction_model.h5" (
    echo ERROR: churn_prediction_model.h5 not found
    pause
    exit /b 1
)
if not exist "preprocessing_objects.pkl" (
    echo ERROR: preprocessing_objects.pkl not found
    pause
    exit /b 1
)
echo [OK] Model files found

echo.
echo [3/3] Starting Streamlit app...
echo.
echo Dashboard will open at: http://localhost:8501
echo Press Ctrl+C to stop
echo.

streamlit run app.py --server.port=8501

pause
