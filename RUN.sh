#!/bin/bash
# Quick Start Script for Churn Prediction Dashboard (Mac/Linux)

echo ""
echo "===================================="
echo " Churn Prediction Dashboard"
echo " Quick Start"
echo "===================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 not found. Please install Python 3.8+"
    exit 1
fi

echo "[1/3] Checking dependencies..."
pip3 install --quiet -r requirements.txt
if [ $? -ne 0 ]; then
    echo "ERROR: Could not install dependencies"
    exit 1
fi
echo "[OK] Dependencies installed"

echo ""
echo "[2/3] Verifying model files..."
if [ ! -f "churn_prediction_model.h5" ]; then
    echo "ERROR: churn_prediction_model.h5 not found"
    exit 1
fi
if [ ! -f "preprocessing_objects.pkl" ]; then
    echo "ERROR: preprocessing_objects.pkl not found"
    exit 1
fi
echo "[OK] Model files found"

echo ""
echo "[3/3] Starting Streamlit app..."
echo ""
echo "Dashboard will open at: http://localhost:8501"
echo "Press Ctrl+C to stop"
echo ""

streamlit run app.py --server.port=8501
