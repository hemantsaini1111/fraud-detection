"""
Rule-based fraud detection engine for UPI transactions.
"""

from typing import Dict, Any, Optional, List

try:
    import pandas as pd
except ImportError:
    pd = None


class RuleEngine:
    """Rule-based fraud detection engine."""
    
    def __init__(self, average_amount: Optional[float] = None, historical_transactions: Optional[Any] = None):
        """
        Initialize the rule engine.
        
        Args:
            average_amount: Average transaction amount (if None, will be calculated from historical data)
            historical_transactions: DataFrame with historical transactions to calculate average amount
        """
        if average_amount is not None:
            self.average_amount = average_amount
        elif historical_transactions is not None and pd is not None and 'amount' in historical_transactions.columns:
            self.average_amount = historical_transactions['amount'].mean()
        else:
            # Default average amount (can be updated later)
            self.average_amount = 5000.0
    
    def rule_amount_threshold(self, transaction: Dict[str, Any]) -> int:
        """
        Rule 1: If amount > 5x average amount → +30
        
        Args:
            transaction: Transaction data dictionary
            
        Returns:
            Risk score points (0 or 30)
        """
        amount = transaction.get('amount', 0)
        if amount > 5 * self.average_amount:
            return 30
        return 0
    
    def rule_new_payee_high_amount(self, transaction: Dict[str, Any]) -> int:
        """
        Rule 2: If new payee and amount > 10000 → +25
        
        Args:
            transaction: Transaction data dictionary
            
        Returns:
            Risk score points (0 or 25)
        """
        is_new_payee = transaction.get('is_new_payee', 0)
        amount = transaction.get('amount', 0)
        
        if is_new_payee == 1 and amount > 10000:
            return 25
        return 0
    
    def rule_failed_attempts(self, transaction: Dict[str, Any]) -> int:
        """
        Rule 3: If failed_attempts >= 3 → +20
        
        Args:
            transaction: Transaction data dictionary
            
        Returns:
            Risk score points (0 or 20)
        """
        failed_attempts = transaction.get('failed_attempts', 0)
        
        if failed_attempts >= 3:
            return 20
        return 0
    
    def rule_night_transaction(self, transaction: Dict[str, Any]) -> int:
        """
        Rule 4: If hour_of_day between 0 and 5 → +15
        
        Args:
            transaction: Transaction data dictionary
            
        Returns:
            Risk score points (0 or 15)
        """
        hour_of_day = transaction.get('hour_of_day', -1)
        
        if 0 <= hour_of_day <= 5:
            return 15
        return 0
    
    def rule_location_device_change(self, transaction: Dict[str, Any]) -> int:
        """
        Rule 5: If location_change or device_change → +20
        
        Args:
            transaction: Transaction data dictionary
            
        Returns:
            Risk score points (0 or 20)
        """
        location_change = transaction.get('location_change', 0)
        device_change = transaction.get('device_change', 0)
        
        if location_change == 1 or device_change == 1:
            return 20
        return 0
    
    def evaluate_transaction(self, transaction: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate a transaction against all rules and return risk score.
        
        Args:
            transaction: Transaction data dictionary with keys:
                - amount: float
                - is_new_payee: int (0 or 1)
                - failed_attempts: int
                - hour_of_day: int (0-23)
                - location_change: int (0 or 1)
                - device_change: int (0 or 1)
            
        Returns:
            Dictionary with:
                - risk_score: int (0-100)
                - is_fraud: bool (True if risk_score >= 50)
                - triggered_rules: list of rule names that were triggered
        """
        risk_score = 0
        triggered_rules = []
        
        # Apply all rules
        rule_results = [
            ('amount_threshold', self.rule_amount_threshold(transaction)),
            ('new_payee_high_amount', self.rule_new_payee_high_amount(transaction)),
            ('failed_attempts', self.rule_failed_attempts(transaction)),
            ('night_transaction', self.rule_night_transaction(transaction)),
            ('location_device_change', self.rule_location_device_change(transaction))
        ]
        
        # Sum up risk scores and track triggered rules
        for rule_name, score in rule_results:
            if score > 0:
                risk_score += score
                triggered_rules.append(rule_name)
        
        # Ensure risk score is between 0 and 100
        risk_score = min(risk_score, 100)
        
        # Flag as fraud if risk score >= 50
        is_fraud = risk_score >= 50
        
        return {
            'risk_score': risk_score,
            'is_fraud': is_fraud,
            'triggered_rules': triggered_rules
        }
    
    def evaluate_batch(self, transactions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Evaluate multiple transactions.
        
        Args:
            transactions: List of transaction dictionaries
            
        Returns:
            List of evaluation results
        """
        return [self.evaluate_transaction(txn) for txn in transactions]
    
    def update_average_amount(self, average_amount: float):
        """
        Update the average transaction amount.
        
        Args:
            average_amount: New average transaction amount
        """
        self.average_amount = average_amount


def create_default_rule_engine(average_amount: Optional[float] = None, 
                                historical_transactions: Optional[Any] = None) -> RuleEngine:
    """
    Create a rule engine with default rules.
    
    Args:
        average_amount: Average transaction amount (optional)
        historical_transactions: DataFrame with historical transactions (optional)
        
    Returns:
        Configured RuleEngine instance
    """
    return RuleEngine(average_amount=average_amount, historical_transactions=historical_transactions)


if __name__ == "__main__":
    # Example usage
    import os
    
    # Try to load historical data to calculate average amount
    data_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'transactions.csv')
    historical_transactions = None
    
    try:
        if os.path.exists(data_path):
            historical_transactions = pd.read_csv(data_path)
            print(f"Loaded historical data: {len(historical_transactions)} transactions")
    except Exception as e:
        print(f"Could not load historical data: {e}")
    
    # Create engine with historical data
    engine = create_default_rule_engine(historical_transactions=historical_transactions)
    print(f"Average transaction amount: ₹{engine.average_amount:.2f}\n")
    
    # Test cases
    test_transactions = [
        {
            'amount': 30000,  # > 5x average (if avg is 5000)
            'is_new_payee': 0,
            'failed_attempts': 0,
            'hour_of_day': 10,
            'location_change': 0,
            'device_change': 0
        },
        {
            'amount': 15000,  # New payee + high amount
            'is_new_payee': 1,
            'failed_attempts': 0,
            'hour_of_day': 14,
            'location_change': 0,
            'device_change': 0
        },
        {
            'amount': 5000,
            'is_new_payee': 0,
            'failed_attempts': 3,  # >= 3 failed attempts
            'hour_of_day': 12,
            'location_change': 0,
            'device_change': 0
        },
        {
            'amount': 3000,
            'is_new_payee': 0,
            'failed_attempts': 0,
            'hour_of_day': 3,  # Night transaction (0-5)
            'location_change': 0,
            'device_change': 0
        },
        {
            'amount': 2000,
            'is_new_payee': 0,
            'failed_attempts': 0,
            'hour_of_day': 15,
            'location_change': 1,  # Location change
            'device_change': 0
        },
        {
            'amount': 35000,  # Multiple rules triggered
            'is_new_payee': 1,
            'failed_attempts': 4,
            'hour_of_day': 2,
            'location_change': 1,
            'device_change': 1
        }
    ]
    
    print("Testing Rule Engine:")
    print("=" * 80)
    
    for i, txn in enumerate(test_transactions, 1):
        result = engine.evaluate_transaction(txn)
        print(f"\nTest Case {i}:")
        print(f"  Transaction: Amount=₹{txn['amount']}, New Payee={txn['is_new_payee']}, "
              f"Failed Attempts={txn['failed_attempts']}, Hour={txn['hour_of_day']}, "
              f"Location Change={txn['location_change']}, Device Change={txn['device_change']}")
        print(f"  Risk Score: {result['risk_score']}/100")
        print(f"  Fraud Detected: {result['is_fraud']}")
        print(f"  Triggered Rules: {', '.join(result['triggered_rules']) if result['triggered_rules'] else 'None'}")
