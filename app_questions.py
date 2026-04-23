import streamlit as st
import pandas as pd
import numpy as np
import pickle
import os
from keras.models import load_model
import warnings
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import time

warnings.filterwarnings('ignore')

# ==================== PAGE CONFIG ====================
st.set_page_config(
    page_title="Churn Prediction - Customer Journey",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==================== CUSTOM CSS WITH ANIMATIONS ====================
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700;800&display=swap');
    
    * {
        font-family: 'Poppins', sans-serif;
    }
    
    body {
        overflow-x: hidden;
    }
    
    /* ============= GRADIENT NEON BACKGROUND ============= */
    .main {
        background: linear-gradient(135deg, #0a0e27 0%, #16213e 25%, #0f3460 50%, #1a0033 75%, #2d0a4e 100%);
        background-attachment: fixed;
        min-height: 100vh;
        position: relative;
        overflow-x: hidden;
    }
    
    .stApp > header {
        background: transparent !important;
    }
    
    .stApp > [data-testid="stDecoration"] {
        background: transparent !important;
    }
    
    /* ============= HEADER STYLING ============= */
    .header {
        background: linear-gradient(135deg, #00d4ff, #ff00ff, #ffb700);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-size: 3em;
        font-weight: 800;
        margin-bottom: 10px;
        text-align: center;
        animation: glowPulse 3s ease-in-out infinite;
        letter-spacing: 2px;
    }
    
    @keyframes glowPulse {
        0%, 100% { filter: drop-shadow(0 0 10px rgba(0, 212, 255, 0.5)); }
        50% { filter: drop-shadow(0 0 30px rgba(255, 0, 255, 0.8)); }
    }
    
    /* ============= QUESTION CARD STYLING ============= */
    .question-card {
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.1) 0%, rgba(255, 0, 255, 0.05) 100%);
        border: 2px solid rgba(0, 212, 255, 0.4);
        border-radius: 20px;
        padding: 40px;
        margin: 30px 0;
        backdrop-filter: blur(10px);
        box-shadow: 0 8px 32px rgba(0, 212, 255, 0.15);
        animation: slideInUp 0.6s cubic-bezier(0.34, 1.56, 0.64, 1);
        transition: all 0.3s ease;
    }
    
    .question-card:hover {
        transform: translateY(-5px);
        border-color: #00d4ff;
        box-shadow: 0 15px 40px rgba(0, 212, 255, 0.3), 0 0 20px rgba(255, 0, 255, 0.2);
    }
    
    @keyframes slideInUp {
        from {
            opacity: 0;
            transform: translateY(50px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .question-title {
        color: #00d4ff;
        font-size: 1.5em;
        font-weight: 700;
        margin-bottom: 20px;
        text-shadow: 0 0 10px rgba(0, 212, 255, 0.5);
    }
    
    .question-number {
        display: inline-block;
        background: linear-gradient(135deg, #00d4ff, #ff00ff);
        color: white;
        width: 40px;
        height: 40px;
        border-radius: 50%;
        text-align: center;
        line-height: 40px;
        font-weight: 700;
        margin-right: 15px;
        box-shadow: 0 0 15px rgba(0, 212, 255, 0.5);
    }
    
    /* ============= PROGRESS BAR STYLING ============= */
    .progress-container {
        background: rgba(0, 212, 255, 0.1);
        border: 2px solid rgba(0, 212, 255, 0.3);
        border-radius: 50px;
        padding: 8px;
        margin: 20px 0;
        overflow: hidden;
        height: 30px;
    }
    
    .progress-bar {
        background: linear-gradient(90deg, #00d4ff, #ff00ff, #ffb700);
        height: 100%;
        border-radius: 50px;
        animation: fillProgress 0.8s ease-out;
        box-shadow: 0 0 15px rgba(0, 212, 255, 0.5);
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
        font-weight: 700;
        font-size: 12px;
    }
    
    @keyframes fillProgress {
        from { width: 0%; }
        to { width: var(--width); }
    }
    
    /* ============= BUTTON ANIMATIONS ============= */
    .stButton > button {
        border: 2px solid #00d4ff;
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.2), rgba(255, 0, 255, 0.2));
        color: #00d4ff;
        font-weight: 700;
        letter-spacing: 1px;
        padding: 12px 30px;
        border-radius: 50px;
        transition: all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
        box-shadow: 0 0 15px rgba(0, 212, 255, 0.3);
        cursor: pointer;
        overflow: hidden;
        position: relative;
        font-size: 1em;
    }
    
    .stButton > button::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
        transition: left 0.5s;
    }
    
    .stButton > button:hover::before {
        left: 100%;
    }
    
    .stButton > button:hover {
        transform: translateY(-3px) scale(1.05);
        color: #ff00ff;
        border-color: #ff00ff;
        background: linear-gradient(135deg, rgba(255, 0, 255, 0.3), rgba(0, 212, 255, 0.3));
        box-shadow: 0 10px 30px rgba(0, 212, 255, 0.5), 0 0 20px rgba(255, 0, 255, 0.5);
    }
    
    /* ============= SELECT BOX & INPUT STYLING ============= */
    .stSelectbox div[data-baseweb="select"],
    .stNumberInput input,
    .stSlider div {
        border: 2px solid rgba(0, 212, 255, 0.3) !important;
        border-radius: 10px !important;
        background: rgba(0, 212, 255, 0.05) !important;
        transition: all 0.3s ease;
    }
    
    .stSelectbox div[data-baseweb="select"]:hover,
    .stNumberInput input:hover,
    .stSlider div:hover {
        border-color: rgba(0, 212, 255, 0.6) !important;
    }
    
    .stSelectbox div[data-baseweb="select"]:focus-within,
    .stNumberInput input:focus {
        border-color: #ff00ff !important;
        box-shadow: 0 0 20px rgba(0, 212, 255, 0.5), inset 0 0 10px rgba(255, 0, 255, 0.1) !important;
    }
    
    /* ============= DASHBOARD CARDS ============= */
    .metric-card {
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.1) 0%, rgba(255, 0, 255, 0.1) 100%);
        border: 2px solid rgba(0, 212, 255, 0.3);
        padding: 25px;
        border-radius: 15px;
        backdrop-filter: blur(10px);
        box-shadow: 0 8px 32px rgba(0, 212, 255, 0.1);
        transition: all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
        animation: fadeInUp 0.6s ease-out;
    }
    
    .metric-card:hover {
        transform: translateY(-8px) scale(1.02);
        border-color: #00d4ff;
        box-shadow: 0 15px 40px rgba(0, 212, 255, 0.3), 0 0 20px rgba(255, 0, 255, 0.2);
    }
    
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    /* ============= CHURN RISK INDICATOR ============= */
    .risk-indicator-high {
        background: linear-gradient(135deg, rgba(255, 59, 59, 0.2), rgba(255, 0, 0, 0.1));
        border: 2px solid rgba(255, 59, 59, 0.5);
        color: #ff3b3b;
    }
    
    .risk-indicator-medium {
        background: linear-gradient(135deg, rgba(255, 193, 7, 0.2), rgba(255, 152, 0, 0.1));
        border: 2px solid rgba(255, 193, 7, 0.5);
        color: #ffc107;
    }
    
    .risk-indicator-low {
        background: linear-gradient(135deg, rgba(76, 175, 80, 0.2), rgba(56, 142, 60, 0.1));
        border: 2px solid rgba(76, 175, 80, 0.5);
        color: #4caf50;
    }
    
    /* ============= RECOMMENDATION CARDS ============= */
    .recommendation-card {
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.08) 0%, rgba(255, 0, 255, 0.05) 100%);
        border-left: 4px solid #00d4ff;
        padding: 20px;
        margin: 15px 0;
        border-radius: 10px;
        animation: slideInLeft 0.6s ease-out;
    }
    
    @keyframes slideInLeft {
        from {
            opacity: 0;
            transform: translateX(-30px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    /* ============= CHART STYLING ============= */
    .stPlotlyChart {
        background: rgba(0, 212, 255, 0.03);
        border: 1px solid rgba(0, 212, 255, 0.2);
        border-radius: 10px;
        padding: 15px;
    }
    
    /* ============= TEXT STYLING ============= */
    .stMarkdown h2 {
        color: #00d4ff;
        font-weight: 700;
        text-shadow: 0 0 15px rgba(0, 212, 255, 0.5);
        border-bottom: 2px solid #ff00ff;
        padding-bottom: 10px;
        animation: slideInDown 0.6s ease-out;
    }
    
    @keyframes slideInDown {
        from {
            opacity: 0;
            transform: translateY(-20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .intro-text {
        color: #e0e7ff;
        font-size: 1.1em;
        text-align: center;
        margin: 30px 0;
        font-weight: 500;
        animation: fadeIn 0.8s ease-out;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }
    
    /* ============= RESULT DISPLAY ============= */
    .result-container {
        background: linear-gradient(135deg, rgba(0, 212, 255, 0.15) 0%, rgba(255, 0, 255, 0.15) 100%);
        border: 2px solid rgba(0, 212, 255, 0.5);
        border-radius: 20px;
        padding: 40px;
        text-align: center;
        margin: 30px 0;
        animation: scaleIn 0.6s cubic-bezier(0.34, 1.56, 0.64, 1);
    }
    
    @keyframes scaleIn {
        from {
            opacity: 0;
            transform: scale(0.9);
        }
        to {
            opacity: 1;
            transform: scale(1);
        }
    }
    
    </style>
""", unsafe_allow_html=True)

# ==================== LOAD MODEL & PREPROCESSING ====================
@st.cache_resource
def load_artifacts():
    """Load trained model and preprocessing objects"""
    try:
        model = load_model('churn_prediction_model.h5')
        with open('preprocessing_objects.pkl', 'rb') as f:
            preprocessing_objects = pickle.load(f)
        return model, preprocessing_objects
    except Exception as e:
        st.error(f"Error loading model: {e}")
        return None, None

# ==================== UTILITY FUNCTIONS ====================
def create_full_customer_record(answers):
    """Create a complete customer record from answers"""
    # Map answers to the required features
    customer_record = {
        'monthlyCharges': float(answers.get('monthlyCharges', 65)),
        'tenure': float(answers.get('tenure', 12)),
        'totalCharges': float(answers.get('totalCharges', 780)),
        'phoneService': 1.0 if answers.get('phoneService', 'No') == 'Yes' else 0.0,
        'MultipleLines_No phone service': 1.0 if answers.get('phoneService', 'No') == 'No phone service' else 0.0,
        'MultipleLines_Yes': 1.0 if answers.get('multipleLines', 'No') == 'Yes' else 0.0,
        'InternetService_DSL': 1.0 if answers.get('internetService', 'Fiber optic') == 'DSL' else 0.0,
        'InternetService_Fiber optic': 1.0 if answers.get('internetService', 'Fiber optic') == 'Fiber optic' else 0.0,
        'InternetService_No': 1.0 if answers.get('internetService', 'Fiber optic') == 'No' else 0.0,
        'OnlineSecurity_No': 1.0 if answers.get('onlineSecurity', 'No') == 'No' else 0.0,
        'OnlineSecurity_No internet service': 1.0 if answers.get('onlineSecurity', 'No') == 'No internet service' else 0.0,
        'OnlineSecurity_Yes': 1.0 if answers.get('onlineSecurity', 'No') == 'Yes' else 0.0,
        'OnlineBackup_No': 1.0 if answers.get('onlineBackup', 'No') == 'No' else 0.0,
        'OnlineBackup_No internet service': 1.0 if answers.get('onlineBackup', 'No') == 'No internet service' else 0.0,
        'OnlineBackup_Yes': 1.0 if answers.get('onlineBackup', 'No') == 'Yes' else 0.0,
        'TechSupport_No': 1.0 if answers.get('techSupport', 'No') == 'No' else 0.0,
        'TechSupport_No internet service': 1.0 if answers.get('techSupport', 'No') == 'No internet service' else 0.0,
        'TechSupport_Yes': 1.0 if answers.get('techSupport', 'No') == 'Yes' else 0.0,
        'StreamingTV_No': 1.0 if answers.get('streamingTV', 'No') == 'No' else 0.0,
        'StreamingTV_No internet service': 1.0 if answers.get('streamingTV', 'No') == 'No internet service' else 0.0,
        'StreamingTV_Yes': 1.0 if answers.get('streamingTV', 'No') == 'Yes' else 0.0,
        'StreamingMovies_No': 1.0 if answers.get('streamingMovies', 'No') == 'No' else 0.0,
        'StreamingMovies_No internet service': 1.0 if answers.get('streamingMovies', 'No') == 'No internet service' else 0.0,
        'StreamingMovies_Yes': 1.0 if answers.get('streamingMovies', 'No') == 'Yes' else 0.0,
        'Contract_Month-to-month': 1.0 if answers.get('contractType', 'Month-to-month') == 'Month-to-month' else 0.0,
        'Contract_One year': 1.0 if answers.get('contractType', 'Month-to-month') == 'One year' else 0.0,
        'Contract_Two year': 1.0 if answers.get('contractType', 'Month-to-month') == 'Two year' else 0.0,
        'PaymentMethod_Bank transfer': 1.0 if answers.get('paymentMethod', 'Electronic check') == 'Bank transfer' else 0.0,
        'PaymentMethod_Credit card': 1.0 if answers.get('paymentMethod', 'Electronic check') == 'Credit card' else 0.0,
        'PaymentMethod_Electronic check': 1.0 if answers.get('paymentMethod', 'Electronic check') == 'Electronic check' else 0.0,
        'PaymentMethod_Mailed check': 1.0 if answers.get('paymentMethod', 'Electronic check') == 'Mailed check' else 0.0,
    }
    return customer_record

def preprocess_input(customer_data, preprocessing):
    """Preprocess customer data for prediction"""
    feature_columns = preprocessing.get('feature_columns', [])
    
    # Create dataframe with all feature columns initialized to 0
    df_processed = pd.DataFrame(0, index=[0], columns=feature_columns)
    
    # Update with customer data
    for col, val in customer_data.items():
        if col in feature_columns:
            df_processed[col] = val
    
    # Ensure all columns are present and float type
    df_processed = df_processed.astype(float)
    return df_processed

def predict_churn(customer_data, preprocessing, model):
    """Predict churn probability"""
    try:
        df_processed = preprocess_input(customer_data, preprocessing)
        prediction = model.predict(df_processed, verbose=0)
        churn_probability = float(prediction[0][0])
        return churn_probability
    except Exception as e:
        st.error(f"Error in prediction: {e}")
        return None

def get_risk_level(probability):
    """Categorize risk level"""
    if probability >= 0.7:
        return "🔴 HIGH RISK", "high", probability
    elif probability >= 0.4:
        return "🟠 MEDIUM RISK", "medium", probability
    else:
        return "🟢 LOW RISK", "low", probability

def encode_single_choice(value, feature_col, encoding_dict):
    """Encode single choice values"""
    if feature_col in encoding_dict:
        encoded = encoding_dict[feature_col].get(str(value).strip(), {})
        return encoded
    return {}

# ==================== QUESTIONS DEFINITION ====================
QUESTIONS = [
    {
        "number": 1,
        "question": "What is the customer's monthly billing amount?",
        "type": "number",
        "options": None,
        "feature": "monthlyCharges",
        "min": 0,
        "max": 150,
        "default": 65,
        "step": 1,
        "unit": "$"
    },
    {
        "number": 2,
        "question": "How many months has the customer been with us?",
        "type": "number",
        "options": None,
        "feature": "tenure",
        "min": 0,
        "max": 72,
        "default": 12,
        "step": 1,
        "unit": "months"
    },
    {
        "number": 3,
        "question": "What type of internet service does the customer have?",
        "type": "select",
        "options": ["Fiber optic", "DSL", "No"],
        "feature": "internetService",
        "default": "Fiber optic"
    },
    {
        "number": 4,
        "question": "What is the customer's contract type?",
        "type": "select",
        "options": ["Month-to-month", "One year", "Two year"],
        "feature": "contractType",
        "default": "Month-to-month"
    },
    {
        "number": 5,
        "question": "Does the customer have online security service?",
        "type": "select",
        "options": ["Yes", "No", "No internet service"],
        "feature": "onlineSecurity",
        "default": "No"
    },
    {
        "number": 6,
        "question": "Does the customer have tech support?",
        "type": "select",
        "options": ["Yes", "No", "No internet service"],
        "feature": "techSupport",
        "default": "No"
    },
    {
        "number": 7,
        "question": "What is the customer's payment method?",
        "type": "select",
        "options": ["Electronic check", "Mailed check", "Bank transfer", "Credit card"],
        "feature": "paymentMethod",
        "default": "Electronic check"
    },
    {
        "number": 8,
        "question": "What is the total amount charged to the customer?",
        "type": "number",
        "options": None,
        "feature": "totalCharges",
        "min": 0,
        "max": 10000,
        "default": 780,
        "step": 10,
        "unit": "$"
    },
    {
        "number": 9,
        "question": "Does the customer have a phone service?",
        "type": "select",
        "options": ["Yes", "No"],
        "feature": "phoneService",
        "default": "No"
    },
    {
        "number": 10,
        "question": "Does the customer stream movies?",
        "type": "select",
        "options": ["Yes", "No", "No internet service"],
        "feature": "streamingMovies",
        "default": "No"
    }
]

# ==================== INITIALIZE SESSION STATE ====================
if 'current_question' not in st.session_state:
    st.session_state.current_question = 0
    st.session_state.answers = {}
    st.session_state.show_results = False
    st.session_state.churn_probability = None
    st.session_state.risk_level = None

# ==================== MAIN UI ====================
st.markdown('<div class="header">🎯 Churn Prediction Journey</div>', unsafe_allow_html=True)

st.markdown("""
    <div class="intro-text">
    ✨ Answer 10 simple questions about your customer to predict churn risk & get actionable insights
    </div>
""", unsafe_allow_html=True)

# Load model
model, preprocessing = load_artifacts()

if model is None or preprocessing is None:
    st.error("⚠️ Could not load model. Please ensure model files are in the same directory.")
    st.stop()

# ==================== QUESTION FLOW ====================
if not st.session_state.show_results:
    # Progress bar
    progress = st.session_state.current_question / len(QUESTIONS)
    progress_text = f"{st.session_state.current_question}/{len(QUESTIONS)} Complete"
    
    st.markdown(f"""
        <div class="progress-container">
            <div class="progress-bar" style="width: {progress*100}%; --width: {progress*100}%;">
                {progress_text}
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    if st.session_state.current_question < len(QUESTIONS):
        q = QUESTIONS[st.session_state.current_question]
        
        # Question card
        st.markdown(f"""
            <div class="question-card">
                <div style="display: flex; align-items: center; margin-bottom: 20px;">
                    <div class="question-number">{q['number']}</div>
                    <div class="question-title">{q['question']}</div>
                </div>
        """, unsafe_allow_html=True)
        
        # Input based on type
        if q['type'] == 'number':
            answer = st.number_input(
                label=q['question'],
                min_value=q['min'],
                max_value=q['max'],
                value=q['default'],
                step=q['step'],
                label_visibility='collapsed'
            )
            st.markdown(f"<p style='color: #00d4ff; text-align: center; font-weight: 600;'>{answer} {q['unit']}</p>", unsafe_allow_html=True)
        else:
            answer = st.selectbox(
                label=q['question'],
                options=q['options'],
                index=q['options'].index(q['default']),
                label_visibility='collapsed'
            )
        
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Navigation buttons
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col1:
            if st.session_state.current_question > 0:
                if st.button("← Previous", key="prev", use_container_width=True):
                    st.session_state.current_question -= 1
                    st.rerun()
        
        with col3:
            if st.button("Next →", key="next", use_container_width=True):
                st.session_state.answers[q['feature']] = answer
                if st.session_state.current_question < len(QUESTIONS) - 1:
                    st.session_state.current_question += 1
                else:
                    st.session_state.show_results = True
                st.rerun()
    
    else:
        st.session_state.show_results = True
        st.rerun()

# ==================== RESULTS & DASHBOARD ====================
else:
    # Prepare customer data from answers
    customer_data = create_full_customer_record(st.session_state.answers)
    
    # Get churn prediction
    if st.session_state.churn_probability is None:
        with st.spinner('🔮 Analyzing customer profile...'):
            time.sleep(0.5)
            st.session_state.churn_probability = predict_churn(customer_data, preprocessing, model)
    
    churn_prob = st.session_state.churn_probability
    if churn_prob is None:
        st.error("Could not generate prediction. Please try again.")
        if st.button("Start Over"):
            st.session_state.current_question = 0
            st.session_state.answers = {}
            st.session_state.show_results = False
            st.session_state.churn_probability = None
            st.rerun()
        st.stop()
    
    risk_text, risk_level, prob = get_risk_level(churn_prob)
    
    # Result display
    st.markdown(f"""
        <div class="result-container">
            <h2 style="color: #00d4ff; margin-top: 0;">Churn Prediction Result</h2>
            <div style="font-size: 3.5em; font-weight: 800; background: linear-gradient(135deg, #00d4ff, #ff00ff); 
                       -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
                       margin: 20px 0;">{churn_prob*100:.1f}%</div>
            <h3 style="color: #ffb700; margin-bottom: 10px;">{risk_text}</h3>
            <p style="color: #e0e7ff; font-size: 1.1em;">Likelihood of Customer Churn</p>
        </div>
    """, unsafe_allow_html=True)
    
    # Create tabs for dashboard
    tab1, tab2, tab3 = st.tabs(["📊 Analytics", "🎯 Recommendations", "📋 Summary"])
    
    with tab1:
        st.subheader("Customer Analytics Dashboard")
        
        # Key metrics
        col1, col2, col3, col4 = st.columns(4)
        
        monthly = float(st.session_state.answers.get('monthlyCharges', 0))
        tenure = int(st.session_state.answers.get('tenure', 0))
        total = float(st.session_state.answers.get('totalCharges', 0))
        lifetime_value = total if tenure > 0 else monthly * 12
        
        with col1:
            st.markdown(f"""
                <div class="metric-card">
                    <h4 style="color: #ffb700; margin-top: 0;">💰 Monthly Cost</h4>
                    <h2 style="color: #00d4ff; margin: 10px 0;">${monthly:.2f}</h2>
                </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
                <div class="metric-card">
                    <h4 style="color: #ffb700; margin-top: 0;">📅 Tenure</h4>
                    <h2 style="color: #00d4ff; margin: 10px 0;">{tenure} mo</h2>
                </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
                <div class="metric-card">
                    <h4 style="color: #ffb700; margin-top: 0;">💲 Total Paid</h4>
                    <h2 style="color: #00d4ff; margin: 10px 0;">${total:.2f}</h2>
                </div>
            """, unsafe_allow_html=True)
        
        with col4:
            avg_monthly = (total / max(tenure, 1)) if tenure > 0 else monthly
            st.markdown(f"""
                <div class="metric-card">
                    <h4 style="color: #ffb700; margin-top: 0;">📈 Lifetime Value</h4>
                    <h2 style="color: #00d4ff; margin: 10px 0;">${avg_monthly:.2f}/mo</h2>
                </div>
            """, unsafe_allow_html=True)
        
        # Visualizations
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 🎯 Churn Risk Gauge")
            
            # Create a better gauged chart
            fig, ax = plt.subplots(figsize=(10, 7), subplot_kw=dict(projection='polar'))
            fig.patch.set_facecolor('none')
            ax.set_facecolor('none')
            
            # Create risk zones
            theta = np.linspace(np.pi, 2*np.pi, 300)
            
            # Zone colors
            low_theta = theta[:100]
            med_theta = theta[100:200]
            high_theta = theta[200:]
            
            ax.fill_between(low_theta, 0, 1, color='#4caf50', alpha=0.3)
            ax.fill_between(med_theta, 0, 1, color='#ffc107', alpha=0.3)
            ax.fill_between(high_theta, 0, 1, color='#ff3b3b', alpha=0.3)
            
            # Needle indicator
            needle_angle = np.pi + (churn_prob * np.pi)
            ax.plot([needle_angle, needle_angle], [0, 1], color='#00d4ff', linewidth=4, zorder=5)
            ax.plot(needle_angle, 1, marker='o', markersize=15, color='#00d4ff', zorder=6,
                   markeredgecolor='#ff00ff', markeredgewidth=2)
            
            # Center circle
            circle = plt.Circle((0, 0), 0.15, color='#0a0e27', zorder=7)
            ax.add_patch(circle)
            
            ax.set_ylim(0, 1.15)
            ax.set_theta_offset(0)
            ax.set_theta_direction(-1)
            ax.set_xticks([np.pi, np.pi*1.5, 2*np.pi])
            ax.set_xticklabels(['Low\n0-33%', 'Medium\n34-67%', 'High\n67-100%'], 
                              color='#e0e7ff', fontsize=10, fontweight='bold')
            ax.set_yticks([0.25, 0.5, 0.75])
            ax.set_yticklabels(['', '', ''], color='#e0e7ff')
            
            # Style spines
            for spine in ax.spines.values():
                spine.set_color('#00d4ff')
                spine.set_alpha(0.2)
                spine.set_linewidth(2)
            
            # Add percentage text in center
            ax.text(0, 0, f'{churn_prob*100:.1f}%', ha='center', va='center',
                   fontsize=20, fontweight='bold', color='#00d4ff', zorder=8)
            
            st.pyplot(fig, use_container_width=True)
        
        with col2:
            st.markdown("#### 📊 Customer Profile Summary")
            
            profile_data = {
                'Internet Service': st.session_state.answers.get('internetService', 'N/A'),
                'Contract': st.session_state.answers.get('contractType', 'N/A'),
                'Online Security': st.session_state.answers.get('onlineSecurity', 'N/A'),
                'Tech Support': st.session_state.answers.get('techSupport', 'N/A'),
                'Payment Method': st.session_state.answers.get('paymentMethod', 'N/A'),
                'Phone Service': st.session_state.answers.get('phoneService', 'N/A'),
            }
            
            profile_df = pd.DataFrame(list(profile_data.items()), columns=['Feature', 'Value'])
            
            fig, ax = plt.subplots(figsize=(10, 6))
            fig.patch.set_facecolor('none')
            ax.axis('off')
            
            table = ax.table(cellText=profile_df.values, colLabels=profile_df.columns,
                           cellLoc='left', loc='center', colWidths=[0.35, 0.65])
            table.auto_set_font_size(False)
            table.set_fontsize(11)
            table.scale(1, 3)
            
            # Header styling
            for i in range(len(profile_df.columns)):
                cell = table[(0, i)]
                cell.set_facecolor('#00d4ff')
                cell.set_text_props(weight='bold', color='#0a0e27', fontsize=12)
                cell.set_height(0.1)
            
            # Data rows styling
            for i in range(1, len(profile_df) + 1):
                for j in range(len(profile_df.columns)):
                    cell = table[(i, j)]
                    if i % 2 == 0:
                        cell.set_facecolor((0, 212/255, 255/255, 0.12))
                    else:
                        cell.set_facecolor((255/255, 0, 255/255, 0.08))
                    cell.set_text_props(color='#e0e7ff', fontsize=10)
                    cell.set_linewidth(1)
                    cell.set_edgecolor((0, 212/255, 255/255, 0.2))
            
            st.pyplot(fig, use_container_width=True)
        
        # Churn probability comparison with similar customers
        st.markdown("#### 📈 Risk Distribution Analysis")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            fig, ax = plt.subplots(figsize=(10, 5))
            fig.patch.set_facecolor('none')
            ax.set_facecolor('none')
            
            # Risk distribution
            risk_ranges = ['Low Risk\n(0-33%)', 'Medium Risk\n(34-67%)', 'High Risk\n(67-100%)']
            risk_values = [33, 34, 33]
            colors_bar = ['#4caf50', '#ffc107', '#ff3b3b']
            
            bars = ax.barh(risk_ranges, risk_values, color=colors_bar, alpha=0.7, 
                           edgecolor='#00d4ff', linewidth=2)
            
            # Add customer position line
            customer_risk = churn_prob * 100
            ax.axvline(x=customer_risk, color='#00d4ff', linestyle='--', linewidth=3, 
                      label=f'This Customer: {customer_risk:.1f}%', zorder=5)
            
            # Styling
            ax.set_xlabel('Churn Probability Range (%)', color='#e0e7ff', fontweight='bold', fontsize=11)
            ax.tick_params(axis='both', colors='#e0e7ff', labelsize=10)
            ax.spines['bottom'].set_color('#00d4ff')
            ax.spines['left'].set_color('#00d4ff')
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            ax.legend(facecolor=(0, 0, 0, 0.3), edgecolor='#00d4ff', labelcolor='#e0e7ff',
                     loc='lower right', fontsize=10)
            ax.grid(axis='x', alpha=0.2, linestyle='--', color='#00d4ff')
            
            st.pyplot(fig, use_container_width=True)
        
        with col2:
            st.markdown("#### Risk Indicators")
            
            # Calculate risk score components
            tenure_risk = max(0, (12 - tenure) / 12) * 30  # 30 point max
            price_risk = min(monthly / 150, 1) * 30  # 30 point max
            contract_risk = {'Month-to-month': 20, 'One year': 10, 'Two year': 5}.get(
                st.session_state.answers.get('contractType', 'Month-to-month'), 15) / 20
            contract_risk *= 20  # 20 point max
            support_risk = (20 if st.session_state.answers.get('techSupport', 'No') == 'No' else 5) / 20 * 20
            
            total_risk_score = tenure_risk + price_risk + contract_risk + support_risk
            
            indicators = {
                'Tenure': tenure_risk,
                'Price': price_risk,
                'Contract': contract_risk,
                'Support': support_risk,
            }
            
            fig, ax = plt.subplots(figsize=(6, 6))
            fig.patch.set_facecolor('none')
            ax.set_facecolor('none')
            
            # Create horizontal bar for each indicator
            y_pos = np.arange(len(indicators))
            values = list(indicators.values())
            colors_ind = ['#ff3b3b' if v > 15 else '#ffc107' if v > 7 else '#4caf50' for v in values]
            
            bars = ax.barh(y_pos, values, color=colors_ind, alpha=0.8, edgecolor='#00d4ff', linewidth=2)
            ax.set_yticks(y_pos)
            ax.set_yticklabels(indicators.keys(), color='#e0e7ff', fontweight='bold')
            ax.set_xlim(0, 25)
            ax.set_xlabel('Risk Score', color='#e0e7ff', fontweight='bold')
            ax.tick_params(axis='x', colors='#e0e7ff')
            ax.spines['bottom'].set_color('#00d4ff')
            ax.spines['left'].set_color('#00d4ff')
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            ax.grid(axis='x', alpha=0.2, linestyle='--', color='#00d4ff')
            
            # Add value labels on bars
            for i, (bar, val) in enumerate(zip(bars, values)):
                ax.text(val + 0.5, i, f'{val:.1f}', va='center', color='#e0e7ff', fontweight='bold')
            
            st.pyplot(fig, use_container_width=True)
    
    with tab2:
        st.subheader("📌 Retention Recommendations")
        
        # Risk-based recommendations
        recommendations = []
        
        if risk_level == "high":
            recommendations = [
                ("🎁 Immediate Offer Premium Package", 
                 "Offer a bundle discount (15-20% off) with tech support and streaming services included. Due to high churn risk, this customer needs immediate attention."),
                ("📞 Dedicated Account Manager", 
                 "Assign a customer success manager for weekly check-ins. Personal attention significantly improves retention for high-risk customers."),
                ("💳 Contract Upgrade", 
                 "Propose a one-year contract with 10% discount or a two-year contract with 15% discount to increase switching costs."),
                ("🔧 Service Improvement Plan", 
                 "Conduct a service quality review and fix any issues ASAP. Many churn cases are due to service dissatisfaction."),
                ("⭐ VIP Status Benefit", 
                 "Grant VIP status with priority support, free upgrades, and exclusive perks for 3 months."),
            ]
        elif risk_level == "medium":
            recommendations = [
                ("💰 Loyalty Discount Program", 
                 "Offer 10% discount for 3 months commitment. This shows value and builds stickiness."),
                ("📊 Service Optimization", 
                 "Review their current service tier. They might be paying for services they don't need."),
                ("🎯 Targeted Bundle Offer", 
                 "Suggest relevant add-on services (tech support, security) that complement their current services."),
                ("📧 Engagement Campaign", 
                 "Send personalized content about underutilized services and tips to maximize their subscription value."),
                ("🎁 Seasonal Promotions", 
                 "Include in quarterly promotional campaigns with special limited-time offers."),
            ]
        else:
            recommendations = [
                ("🌟 VIP Loyalty Program", 
                 "Enroll in loyalty program to reward long-term commitment and encourage future upgrades."),
                ("📈 Upsell Opportunities", 
                 "Identify services they might want to upgrade to (premium tier, additional features)."),
                ("💌 Satisfaction Survey", 
                 "Send quarterly satisfaction surveys to maintain awareness of their needs and satisfaction levels."),
                ("🎯 Proactive Support", 
                 "Offer proactive support to ensure they're getting maximum value from services."),
                ("🏆 Recognition", 
                 "Acknowledge their loyalty with exclusive beta access to new features or early-bird discounts."),
            ]
        
        for i, (title, desc) in enumerate(recommendations, 1):
            st.markdown(f"""
                <div class="recommendation-card">
                    <h4 style="color: #00d4ff; margin-top: 0;">{title}</h4>
                    <p style="color: #e0e7ff; margin-bottom: 0;">{desc}</p>
                </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        st.markdown("""
            <div style="background: rgba(0, 212, 255, 0.08); border-left: 4px solid #ff00ff; padding: 20px; 
                       border-radius: 10px; margin-top: 20px;">
                <h4 style="color: #ff00ff; margin-top: 0;">💡 Pro Tips for Success</h4>
                <ul style="color: #e0e7ff;">
                    <li><strong>Timing is Key:</strong> Reach out within the next 7 days for maximum impact</li>
                    <li><strong>Personalization:</strong> Use customer's usage patterns to customize offers</li>
                    <li><strong>Multiple Touchpoints:</strong> Combine email, SMS, and in-app messaging</li>
                    <li><strong>Track Results:</strong> Monitor engagement metrics after each intervention</li>
                    <li><strong>Follow-up:</strong> Schedule follow-up conversation after 2 weeks</li>
                </ul>
            </div>
        """, unsafe_allow_html=True)
    
    with tab3:
        st.subheader("📋 Analysis Summary")
        
        summary_text = f"""
        **Churn Risk Assessment Report**
        
        Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        
        ---
        
        **Key Findings:**
        
        1. **Churn Probability:** {churn_prob*100:.1f}%
        2. **Risk Level:** {risk_text}
        3. **Monthly Charges:** ${st.session_state.answers.get('monthlyCharges', 0):.2f}
        4. **Customer Tenure:** {int(st.session_state.answers.get('tenure', 0))} months
        5. **Total Revenue to Date:** ${st.session_state.answers.get('totalCharges', 0):.2f}
        
        ---
        
        **Customer Profile:**
        
        - **Internet Service:** {st.session_state.answers.get('internetService', 'N/A')}
        - **Contract Type:** {st.session_state.answers.get('contractType', 'N/A')}
        - **Online Security:** {st.session_state.answers.get('onlineSecurity', 'N/A')}
        - **Tech Support:** {st.session_state.answers.get('techSupport', 'N/A')}
        - **Payment Method:** {st.session_state.answers.get('paymentMethod', 'N/A')}
        - **Phone Service:** {'Yes' if st.session_state.answers.get('phoneService') == 'Yes' else 'No'}
        - **Streaming Movies:** {st.session_state.answers.get('streamingMovies', 'N/A')}
        
        ---
        
        **Action Items:**
        
        - [ ] Review customer account for service issues
        - [ ] Schedule retention call within 7 days
        - [ ] Prepare personalized retention offer
        - [ ] Track engagement metrics post-intervention
        - [ ] Follow-up in 2 weeks
        
        ---
        
        **Next Steps:**
        
        1. Review recommendations in the 'Recommendations' tab above
        2. Tailor approach based on risk level
        3. Execute retention strategy within 7 days
        4. Monitor customer engagement metrics
        5. Document outcomes for future reference
        """
        
        st.markdown(summary_text)
        
        # Reset button
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            if st.button("🔄 Start New Assessment", use_container_width=True, key="reset"):
                st.session_state.current_question = 0
                st.session_state.answers = {}
                st.session_state.show_results = False
                st.session_state.churn_probability = None
                st.session_state.risk_level = None
                st.rerun()
