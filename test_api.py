"""
Quick test script to verify API endpoints are working.
"""

import requests
import json

API_URL = "http://localhost:8000"

print("=" * 60)
print("Testing UPI Fraud Detection API")
print("=" * 60)

# Test 1: Health Check
print("\n1. Testing Health Endpoint...")
try:
    response = requests.get(f"{API_URL}/health")
    if response.status_code == 200:
        print("✅ Health check passed!")
        print(json.dumps(response.json(), indent=2))
    else:
        print(f"❌ Health check failed: {response.status_code}")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 2: Check Transaction
print("\n2. Testing Check Transaction Endpoint...")
test_transaction = {
    "user_id": "USER001",
    "amount": 15000.0,
    "hour_of_day": 3,
    "is_new_payee": 1,
    "failed_attempts": 3,
    "location_change": 1,
    "device_change": 0
}

try:
    response = requests.post(
        f"{API_URL}/check-transaction",
        json=test_transaction
    )
    if response.status_code == 200:
        print("✅ Transaction check successful!")
        result = response.json()
        print(f"   Risk Score: {result['risk_score']}")
        print(f"   Decision: {result['decision']}")
        print(f"   Rule Score: {result['rule_score']}")
        print(f"   ML Probability: {result.get('ml_probability', 'N/A')}")
        print("\n   Full Response:")
        print(json.dumps(result, indent=2))
    else:
        print(f"❌ Transaction check failed: {response.status_code}")
        print(response.text)
except Exception as e:
    print(f"❌ Error: {e}")

# Test 3: Another transaction (low risk)
print("\n3. Testing Low Risk Transaction...")
low_risk_transaction = {
    "user_id": "USER002",
    "amount": 1000.0,
    "hour_of_day": 14,
    "is_new_payee": 0,
    "failed_attempts": 0,
    "location_change": 0,
    "device_change": 0
}

try:
    response = requests.post(
        f"{API_URL}/check-transaction",
        json=low_risk_transaction
    )
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Low risk transaction check successful!")
        print(f"   Risk Score: {result['risk_score']}")
        print(f"   Decision: {result['decision']}")
    else:
        print(f"❌ Failed: {response.status_code}")
except Exception as e:
    print(f"❌ Error: {e}")

print("\n" + "=" * 60)
print("API Testing Complete!")
print("=" * 60)
print("\n💡 Next Step: Start the dashboard with:")
print("   streamlit run dashboard/app.py")
print("\n   Then open the dashboard in your browser for a visual interface!")

