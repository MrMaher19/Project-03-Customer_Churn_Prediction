#!/bin/bash

# Churn Prediction - Question-Based UI
# Run script for Linux/Mac

echo ""
echo "========================================"
echo " Churn Prediction - Question-Based UI"
echo "========================================"
echo ""
echo "Starting Streamlit application..."
echo ""

cd "$(dirname "$0")"
streamlit run app_questions.py

read -p "Press enter to exit..."
