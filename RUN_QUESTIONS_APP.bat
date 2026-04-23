@echo off
echo.
echo ========================================
echo  Churn Prediction - Question-Based UI
echo ========================================
echo.
echo Starting Streamlit application...
echo.

cd /d "%~dp0"
streamlit run app_questions.py

pause
