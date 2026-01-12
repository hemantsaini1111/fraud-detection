"""
Dashboard application for UPI fraud detection monitoring.
"""

import streamlit as st
import pandas as pd
import requests
import os
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# API endpoint
API_URL = os.getenv("API_URL", "http://localhost:8000")


def check_api_health():
    """Check if API is available."""
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        return response.status_code == 200, response.json()
    except:
        return False, None


def check_transaction(transaction_data):
    """Call check-transaction API endpoint."""
    try:
        response = requests.post(
            f"{API_URL}/check-transaction",
            json=transaction_data,
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ConnectionError:
        return None
    except requests.exceptions.Timeout:
        return None
    except Exception as e:
        # Only show error in Streamlit context if we're in the main thread
        try:
            st.error(f"Error calling API: {str(e)}")
        except:
            pass
        return None


def detect_fraud(transaction_data):
    """Call fraud detection API."""
    try:
        response = requests.post(
            f"{API_URL}/detect-fraud",
            json=transaction_data,
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Error calling API: {str(e)}")
        return None


def load_transactions():
    """Load transactions from CSV file."""
    # Get the project root directory (parent of dashboard)
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(current_dir)
    data_path = os.path.join(project_root, 'data', 'transactions.csv')
    
    try:
        if os.path.exists(data_path):
            df = pd.read_csv(data_path)
            return df
        else:
            return None
    except Exception as e:
        st.error(f"Error loading transactions: {str(e)}")
        return None


def analyze_transactions(df):
    """Analyze transactions and get risk scores."""
    results = []
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    for idx, row in df.iterrows():
        status_text.text(f"Analyzing transaction {idx + 1}/{len(df)}...")
        
        try:
            transaction_data = {
                "user_id": str(row.get('user_id', 'USER001')),
                "amount": float(row.get('amount', 0)),
                "hour_of_day": int(row.get('hour_of_day', 12)),
                "is_new_payee": int(row.get('is_new_payee', 0)),
                "failed_attempts": int(row.get('failed_attempts', 0)),
                "location_change": int(row.get('location_change', 0)),
                "device_change": int(row.get('device_change', 0))
            }
            
            result = check_transaction(transaction_data)
            if result:
                # Add original transaction data
                result['transaction_id'] = row.get('transaction_id', f'TXN{idx+1}')
                result['actual_fraud'] = int(row.get('fraud', 0))
                results.append(result)
        except Exception as e:
            st.warning(f"Error processing transaction {idx + 1}: {str(e)}")
            continue
        
        progress_bar.progress((idx + 1) / len(df))
    
    status_text.empty()
    progress_bar.empty()
    
    if not results:
        return pd.DataFrame()
    
    return pd.DataFrame(results)


def main():
    """Main dashboard application."""
    st.set_page_config(
        page_title="UPI Fraud Detection Dashboard",
        page_icon="🔒",
        layout="wide"
    )
    
    st.title("🔒 UPI Fraud Detection Dashboard")
    
    # Check API health
    is_healthy, health_data = check_api_health()
    if is_healthy:
        st.success("✅ API is healthy")
        if health_data:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.info(f"ML Model: {'✅ Loaded' if health_data.get('ml_model_loaded', False) else '❌ Not Loaded'}")
            with col2:
                st.info(f"Rule Engine: ✅ Ready")
            with col3:
                st.info(f"Avg Amount: ₹{health_data.get('average_amount', 0):.2f}")
    else:
        st.error("❌ API is not available. Please ensure the API server is running.")
        st.info("Start the API server with: `python api/main.py` or `uvicorn api.main:app`")
        st.stop()
    
    st.sidebar.title("Navigation")
    page = st.sidebar.selectbox("Choose a page", [
        "Transaction Analysis", 
        "Manual Testing", 
        "Statistics"
    ])
    
    if page == "Transaction Analysis":
        st.header("📊 Transaction Analysis")
        
        # Load transactions
        df = load_transactions()
        
        if df is None:
            st.warning("⚠️ No transaction data found. Please ensure data/transactions.csv exists.")
            st.info("Generate data using: `python generate_data.py`")
        else:
            st.subheader("Transaction Data")
            st.write(f"Total transactions: {len(df)}")
            
            # Display sample of transactions
            with st.expander("View Transaction Data", expanded=False):
                st.dataframe(df.head(100))
            
            if st.button("🔍 Analyze All Transactions", type="primary"):
                with st.spinner("Analyzing transactions... This may take a moment."):
                    results_df = analyze_transactions(df)
                
                if results_df is not None and not results_df.empty:
                    # Store results in session state
                    st.session_state['analysis_results'] = results_df
                    
                    # Display results
                    st.subheader("Analysis Results")
                    
                    # Metrics
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Total Transactions", len(results_df))
                    with col2:
                        fraud_count = (results_df['decision'] == 'BLOCK').sum() if 'decision' in results_df.columns else 0
                        st.metric("Blocked", fraud_count)
                    with col3:
                        otp_count = (results_df['decision'] == 'OTP').sum() if 'decision' in results_df.columns else 0
                        st.metric("OTP Required", otp_count)
                    with col4:
                        allow_count = (results_df['decision'] == 'ALLOW').sum() if 'decision' in results_df.columns else 0
                        st.metric("Allowed", allow_count)
                    
                    # Display results table
                    # Handle missing columns gracefully
                    available_columns = []
                    column_mapping = {
                        'transaction_id': 'Transaction ID',
                        'risk_score': 'Risk Score',
                        'rule_score': 'Rule Score',
                        'ml_probability': 'ML Probability',
                        'decision': 'Decision',
                        'actual_fraud': 'Actual Fraud'
                    }
                    
                    for col in column_mapping.keys():
                        if col in results_df.columns:
                            available_columns.append(col)
                    
                    display_df = results_df[available_columns].copy()
                    
                    # Handle actual_fraud column if it exists
                    if 'actual_fraud' in display_df.columns:
                        display_df['actual_fraud'] = display_df['actual_fraud'].map({0: 'No', 1: 'Yes'})
                    
                    # Rename columns
                    display_df = display_df.rename(columns=column_mapping)
                    
                    st.dataframe(display_df, use_container_width=True)
                    
                    # Fraud vs Non-Fraud Bar Chart
                    st.subheader("📈 Fraud vs Non-Fraud Distribution")
                    
                    # Create fraud classification based on decision
                    if 'decision' in results_df.columns:
                        results_df['fraud_category'] = results_df['decision'].map({
                            'ALLOW': 'Legitimate',
                            'OTP': 'Suspicious',
                            'BLOCK': 'Fraud'
                        })
                        
                        # Count by category
                        fraud_counts = results_df['fraud_category'].value_counts()
                    else:
                        fraud_counts = pd.Series()
                    
                    # Create bar chart
                    if not fraud_counts.empty:
                        fig = px.bar(
                            x=fraud_counts.index,
                            y=fraud_counts.values,
                            labels={'x': 'Category', 'y': 'Count'},
                            title='Transaction Classification Distribution',
                            color=fraud_counts.index,
                            color_discrete_map={
                                'Legitimate': '#2ecc71',
                                'Suspicious': '#f39c12',
                                'Fraud': '#e74c3c'
                            }
                        )
                        fig.update_layout(showlegend=False)
                        st.plotly_chart(fig, use_container_width=True)
                    
                    # Risk Score Distribution
                    if 'risk_score' in results_df.columns:
                        st.subheader("📊 Risk Score Distribution")
                        fig2 = px.histogram(
                            results_df,
                            x='risk_score',
                            nbins=30,
                            title='Risk Score Distribution',
                            labels={'risk_score': 'Risk Score', 'count': 'Number of Transactions'}
                        )
                        st.plotly_chart(fig2, use_container_width=True)
                    
                    # Decision breakdown
                    if 'decision' in results_df.columns:
                        st.subheader("Decision Breakdown")
                        decision_counts = results_df['decision'].value_counts()
                        if not decision_counts.empty:
                            fig3 = px.pie(
                                values=decision_counts.values,
                                names=decision_counts.index,
                                title='Transaction Decisions'
                            )
                            st.plotly_chart(fig3, use_container_width=True)
                else:
                    st.warning("⚠️ No results returned. Please check if the API is running and try again.")
    
    elif page == "Manual Testing":
        st.header("🧪 Manual Transaction Testing")
        st.write("Test individual transactions using the fraud detection system")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Transaction Details")
            user_id = st.text_input("User ID", value="USER001")
            amount = st.number_input("Amount (₹)", min_value=0.0, value=1000.0, step=100.0)
            hour_of_day = st.slider("Hour of Day", min_value=0, max_value=23, value=12)
            
        with col2:
            st.subheader("Risk Indicators")
            is_new_payee = st.selectbox("Is New Payee?", [0, 1], index=0, format_func=lambda x: "Yes" if x == 1 else "No")
            failed_attempts = st.slider("Failed Attempts", min_value=0, max_value=5, value=0)
            location_change = st.selectbox("Location Change?", [0, 1], index=0, format_func=lambda x: "Yes" if x == 1 else "No")
            device_change = st.selectbox("Device Change?", [0, 1], index=0, format_func=lambda x: "Yes" if x == 1 else "No")
        
        if st.button("🔍 Check Transaction", type="primary"):
            transaction_data = {
                "user_id": user_id,
                "amount": amount,
                "hour_of_day": hour_of_day,
                "is_new_payee": is_new_payee,
                "failed_attempts": failed_attempts,
                "location_change": location_change,
                "device_change": device_change
            }
            
            with st.spinner("Analyzing transaction..."):
                result = check_transaction(transaction_data)
            
            if result:
                st.subheader("Analysis Result")
                
                # Decision display
                col1, col2, col3 = st.columns(3)
                with col1:
                    if result['decision'] == 'BLOCK':
                        st.error(f"🚨 **Decision: {result['decision']}**")
                    elif result['decision'] == 'OTP':
                        st.warning(f"⚠️ **Decision: {result['decision']}**")
                    else:
                        st.success(f"✅ **Decision: {result['decision']}**")
                
                with col2:
                    st.metric("Risk Score", f"{result['risk_score']:.2f}")
                
                with col3:
                    st.metric("Rule Score", f"{result['rule_score']:.2f}")
                
                # Detailed metrics
                st.subheader("Detailed Metrics")
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("ML Probability", f"{result.get('ml_probability', 0):.4f}" if result.get('ml_probability') else "N/A")
                with col2:
                    if result.get('triggered_rules'):
                        st.write("**Triggered Rules:**")
                        for rule in result['triggered_rules']:
                            st.write(f"- {rule}")
                    else:
                        st.write("**Triggered Rules:** None")
                
                # Visual risk indicator
                st.subheader("Risk Visualization")
                risk_score = result['risk_score']
                risk_percentage = min(risk_score / 140 * 100, 100)  # Normalize to 0-100%
                
                # Color based on decision
                if result['decision'] == 'BLOCK':
                    color = '#e74c3c'
                elif result['decision'] == 'OTP':
                    color = '#f39c12'
                else:
                    color = '#2ecc71'
                
                fig = go.Figure(go.Indicator(
                    mode = "gauge+number",
                    value = risk_percentage,
                    domain = {'x': [0, 1], 'y': [0, 1]},
                    title = {'text': "Risk Level"},
                    gauge = {
                        'axis': {'range': [None, 100]},
                        'bar': {'color': color},
                        'steps': [
                            {'range': [0, 50], 'color': '#ecf0f1'},
                            {'range': [50, 80], 'color': '#fef5e7'},
                            {'range': [80, 100], 'color': '#fadbd8'}
                        ],
                        'threshold': {
                            'line': {'color': "red", 'width': 4},
                            'thickness': 0.75,
                            'value': 90
                        }
                    }
                ))
                fig.update_layout(height=300)
                st.plotly_chart(fig, use_container_width=True)
                
                # JSON response
                with st.expander("View Raw Response"):
                    st.json(result)
    
    elif page == "Statistics":
        st.header("📈 Statistics")
        
        # Check if we have analysis results
        if 'analysis_results' in st.session_state and not st.session_state['analysis_results'].empty:
            results_df = st.session_state['analysis_results']
            
            st.subheader("Overall Statistics")
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Transactions", len(results_df))
            with col2:
                avg_risk = results_df['risk_score'].mean()
                st.metric("Average Risk Score", f"{avg_risk:.2f}")
            with col3:
                max_risk = results_df['risk_score'].max()
                st.metric("Max Risk Score", f"{max_risk:.2f}")
            with col4:
                min_risk = results_df['risk_score'].min()
                st.metric("Min Risk Score", f"{min_risk:.2f}")
            
            # Decision statistics
            st.subheader("Decision Statistics")
            decision_stats = results_df['decision'].value_counts()
            st.bar_chart(decision_stats)
            
            # Risk score by decision
            st.subheader("Risk Score by Decision")
            fig = px.box(
                results_df,
                x='decision',
                y='risk_score',
                title='Risk Score Distribution by Decision',
                labels={'decision': 'Decision', 'risk_score': 'Risk Score'}
            )
            st.plotly_chart(fig, use_container_width=True)
            
        else:
            st.info("ℹ️ No analysis results available. Please run transaction analysis first.")
            st.info("👉 Use the sidebar to navigate to 'Transaction Analysis' page to analyze transactions.")


if __name__ == "__main__":
    main()
