"""
REST API for UPI fraud detection.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional
from enum import Enum
import pickle
import os
import sys

# Add parent directory to path to import rule_engine
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rules.rule_engine import RuleEngine, create_default_rule_engine

try:
    import pandas as pd
except ImportError:
    pd = None

app = FastAPI(title="UPI Fraud Detection API", version="1.0.0")

# Load historical data to calculate average amount for rule engine
data_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'transactions.csv')
historical_transactions = None
average_amount = None

try:
    if pd is not None and os.path.exists(data_path):
        historical_transactions = pd.read_csv(data_path)
        if 'amount' in historical_transactions.columns:
            average_amount = historical_transactions['amount'].mean()
            print(f"Loaded historical data: {len(historical_transactions)} transactions")
            print(f"Average transaction amount: ₹{average_amount:.2f}")
except Exception as e:
    print(f"Warning: Could not load historical data: {e}")

# Initialize rule engine with average amount
if average_amount is not None:
    rule_engine = RuleEngine(average_amount=average_amount)
else:
    rule_engine = create_default_rule_engine()
    print(f"Using default average amount: ₹{rule_engine.average_amount:.2f}")

# Load ML model
model_path = os.path.join(os.path.dirname(__file__), '..', 'model', 'fraud_model.pkl')
ml_model = None

try:
    if os.path.exists(model_path):
        with open(model_path, 'rb') as f:
            ml_model = pickle.load(f)
        print(f"ML model loaded from {model_path}")
    else:
        print(f"Warning: ML model not found at {model_path}. Using rule-based detection only.")
except Exception as e:
    print(f"Error loading ML model: {e}")


class Decision(str, Enum):
    """Transaction decision types."""
    ALLOW = "ALLOW"
    OTP = "OTP"
    BLOCK = "BLOCK"


class CheckTransactionRequest(BaseModel):
    """Transaction check request model."""
    user_id: str
    amount: float
    hour_of_day: int
    is_new_payee: int
    failed_attempts: int
    location_change: int
    device_change: int


class CheckTransactionResponse(BaseModel):
    """Transaction check response model."""
    risk_score: float
    decision: Decision
    rule_score: float
    ml_probability: Optional[float] = None
    triggered_rules: Optional[list] = None


class TransactionRequest(BaseModel):
    """Transaction request model."""
    transaction_id: str
    amount: float
    timestamp: str
    merchant_id: str
    user_id: str
    device_id: Optional[str] = None
    location: Optional[str] = None


class FraudResponse(BaseModel):
    """Fraud detection response model."""
    transaction_id: str
    is_fraud: bool
    risk_score: float
    method: str
    triggered_rules: Optional[list] = None


def get_decision(risk_score: float) -> Decision:
    """
    Determine transaction decision based on risk score.
    
    Args:
        risk_score: Combined risk score (0-140)
        
    Returns:
        Decision: ALLOW, OTP, or BLOCK
    """
    if risk_score < 50:
        return Decision.ALLOW
    elif risk_score < 80:
        return Decision.OTP
    else:
        return Decision.BLOCK


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "UPI Fraud Detection API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "check_transaction": "/check-transaction",
            "detect_fraud": "/detect-fraud"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "ml_model_loaded": ml_model is not None,
        "rule_engine_ready": True,
        "average_amount": rule_engine.average_amount
    }


@app.post("/check-transaction", response_model=CheckTransactionResponse)
async def check_transaction(transaction: CheckTransactionRequest):
    """
    Check transaction for fraud risk and return decision.
    
    Steps:
    1. Calculate rule-based risk score (0-100)
    2. Get ML model fraud probability (0-1)
    3. Calculate final risk score = rule_score + (ml_probability * 40)
    4. Return decision: ALLOW / OTP / BLOCK
    
    Args:
        transaction: Transaction data with required fields
        
    Returns:
        Response with risk score and decision
    """
    try:
        # Convert to dictionary for rule engine
        transaction_dict = {
            'amount': transaction.amount,
            'hour_of_day': transaction.hour_of_day,
            'is_new_payee': transaction.is_new_payee,
            'failed_attempts': transaction.failed_attempts,
            'location_change': transaction.location_change,
            'device_change': transaction.device_change
        }
        
        # Step 1: Calculate rule-based risk score (0-100)
        rule_result = rule_engine.evaluate_transaction(transaction_dict)
        rule_score = rule_result['risk_score']
        triggered_rules = rule_result.get('triggered_rules', [])
        
        # Step 2: Get ML model fraud probability
        ml_probability = None
        if ml_model is not None:
            try:
                # Prepare features in the same order as training
                features = [[
                    transaction.amount,
                    transaction.hour_of_day,
                    transaction.is_new_payee,
                    transaction.failed_attempts,
                    transaction.location_change,
                    transaction.device_change
                ]]
                
                # Get probability of fraud (class 1)
                probabilities = ml_model.predict_proba(features)[0]
                ml_probability = float(probabilities[1])  # Probability of fraud
            except Exception as e:
                print(f"ML prediction error: {e}")
                ml_probability = None
        
        # Step 3: Calculate final risk score
        # Final risk score = rule_score + (ml_probability * 40)
        if ml_probability is not None:
            final_risk_score = rule_score + (ml_probability * 40)
        else:
            # If ML model not available, use only rule score
            final_risk_score = rule_score
            ml_probability = 0.0
        
        # Ensure risk score is capped at reasonable maximum (140 = 100 + 40)
        final_risk_score = min(final_risk_score, 140)
        
        # Step 4: Determine decision
        decision = get_decision(final_risk_score)
        
        response = CheckTransactionResponse(
            risk_score=round(final_risk_score, 2),
            decision=decision,
            rule_score=round(rule_score, 2),
            ml_probability=round(ml_probability, 4) if ml_probability is not None else None,
            triggered_rules=triggered_rules if triggered_rules else None
        )
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing transaction: {str(e)}")


@app.post("/detect-fraud", response_model=FraudResponse)
async def detect_fraud(transaction: TransactionRequest):
    """
    Detect fraud in a transaction.
    
    Uses both rule-based and ML-based detection.
    """
    try:
        # Convert to dictionary
        transaction_dict = transaction.dict()
        
        # Rule-based detection
        rule_result = rule_engine.evaluate_transaction(transaction_dict)
        
        # ML-based detection (if model is available)
        ml_result = None
        if ml_model is not None:
            try:
                # Prepare features for ML model
                features = [[transaction.amount]]  # Add more features as needed
                ml_prediction = ml_model.predict(features)[0]
                ml_probability = ml_model.predict_proba(features)[0]
                ml_result = {
                    'is_fraud': bool(ml_prediction),
                    'probability': float(max(ml_probability))
                }
            except Exception as e:
                print(f"ML prediction error: {e}")
        
        # Combine results (prefer ML if available, fallback to rules)
        if ml_result:
            is_fraud = ml_result['is_fraud']
            risk_score = ml_result['probability']
            method = "ml"
        else:
            is_fraud = rule_result['is_fraud']
            risk_score = rule_result['risk_score']
            method = "rule_based"
            triggered_rules = rule_result.get('triggered_rules', [])
        
        response = FraudResponse(
            transaction_id=transaction.transaction_id,
            is_fraud=is_fraud,
            risk_score=risk_score,
            method=method,
            triggered_rules=rule_result.get('triggered_rules') if method == "rule_based" else None
        )
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing transaction: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
