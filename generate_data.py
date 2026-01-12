"""
Generate synthetic UPI transaction dataset for fraud detection.
"""

import pandas as pd
import numpy as np
import os


def generate_synthetic_transactions(n_samples: int = 3000, fraud_ratio: float = 0.1, random_seed: int = 42):
    """
    Generate synthetic UPI transaction data.
    
    Args:
        n_samples: Number of transactions to generate
        fraud_ratio: Proportion of fraudulent transactions (default: 10%)
        random_seed: Random seed for reproducibility
        
    Returns:
        DataFrame with synthetic transaction data
    """
    np.random.seed(random_seed)
    
    # Calculate number of fraud and legitimate transactions
    n_fraud = int(n_samples * fraud_ratio)
    n_legitimate = n_samples - n_fraud
    
    # Generate transaction IDs
    transaction_ids = [f'TXN{i+1:06d}' for i in range(n_samples)]
    
    # Generate user IDs (assuming ~500 unique users)
    n_users = 500
    user_ids = [f'USER{i+1:04d}' for i in np.random.randint(0, n_users, n_samples)]
    
    # Generate fraud labels
    fraud_labels = np.concatenate([
        np.ones(n_fraud, dtype=int),
        np.zeros(n_legitimate, dtype=int)
    ])
    np.random.shuffle(fraud_labels)
    
    # Initialize lists for features
    amounts = []
    hours_of_day = []
    is_new_payee = []
    failed_attempts = []
    location_change = []
    device_change = []
    
    for i, is_fraud in enumerate(fraud_labels):
        if is_fraud == 1:
            # Fraud transactions characteristics
            # Higher amounts (skewed towards higher values)
            amount = np.random.lognormal(mean=8.5, sigma=1.2)
            amount = min(amount, 100000)  # Cap at 100k
            
            # More night transactions (hours 22-6)
            if np.random.random() < 0.4:  # 40% chance of night transaction
                hour = np.random.choice([22, 23, 0, 1, 2, 3, 4, 5, 6])
            else:
                hour = np.random.randint(7, 22)
            
            # More new payees (higher probability)
            is_new_payee_val = np.random.choice([0, 1], p=[0.3, 0.7])
            
            # More failed attempts
            failed_attempts_val = np.random.choice([0, 1, 2, 3, 4], p=[0.2, 0.2, 0.3, 0.2, 0.1])
            
            # More location changes
            location_change_val = np.random.choice([0, 1], p=[0.4, 0.6])
            
            # More device changes
            device_change_val = np.random.choice([0, 1], p=[0.3, 0.7])
        else:
            # Legitimate transactions characteristics
            # Normal amounts (lower average)
            amount = np.random.lognormal(mean=6.5, sigma=1.0)
            amount = min(amount, 50000)  # Cap at 50k
            
            # Normal distribution of hours (less night transactions)
            if np.random.random() < 0.1:  # 10% chance of night transaction
                hour = np.random.choice([22, 23, 0, 1, 2, 3, 4, 5, 6])
            else:
                hour = np.random.randint(7, 22)
            
            # Fewer new payees
            is_new_payee_val = np.random.choice([0, 1], p=[0.7, 0.3])
            
            # Fewer failed attempts
            failed_attempts_val = np.random.choice([0, 1, 2], p=[0.8, 0.15, 0.05])
            
            # Fewer location changes
            location_change_val = np.random.choice([0, 1], p=[0.8, 0.2])
            
            # Fewer device changes
            device_change_val = np.random.choice([0, 1], p=[0.85, 0.15])
        
        amounts.append(round(amount, 2))
        hours_of_day.append(hour)
        is_new_payee.append(is_new_payee_val)
        failed_attempts.append(failed_attempts_val)
        location_change.append(location_change_val)
        device_change.append(device_change_val)
    
    # Create DataFrame
    df = pd.DataFrame({
        'transaction_id': transaction_ids,
        'user_id': user_ids,
        'amount': amounts,
        'hour_of_day': hours_of_day,
        'is_new_payee': is_new_payee,
        'failed_attempts': failed_attempts,
        'location_change': location_change,
        'device_change': device_change,
        'fraud': fraud_labels
    })
    
    return df


def main():
    """Main function to generate and save the dataset."""
    print("Generating synthetic UPI transaction dataset...")
    
    # Generate data
    df = generate_synthetic_transactions(n_samples=3000, fraud_ratio=0.1)
    
    # Ensure data directory exists
    data_dir = os.path.join(os.path.dirname(__file__), 'data')
    os.makedirs(data_dir, exist_ok=True)
    
    # Save to CSV
    output_path = os.path.join(data_dir, 'transactions.csv')
    df.to_csv(output_path, index=False)
    
    print(f"Dataset generated successfully!")
    print(f"Saved to: {output_path}")
    print(f"\nDataset Statistics:")
    print(f"Total transactions: {len(df)}")
    print(f"Fraudulent transactions: {df['fraud'].sum()} ({df['fraud'].mean()*100:.1f}%)")
    print(f"Legitimate transactions: {(df['fraud']==0).sum()} ({(df['fraud']==0).mean()*100:.1f}%)")
    print(f"\nFraud vs Legitimate Comparison:")
    print(f"Average amount - Fraud: ₹{df[df['fraud']==1]['amount'].mean():.2f}, Legitimate: ₹{df[df['fraud']==0]['amount'].mean():.2f}")
    print(f"New payee rate - Fraud: {df[df['fraud']==1]['is_new_payee'].mean()*100:.1f}%, Legitimate: {df[df['fraud']==0]['is_new_payee'].mean()*100:.1f}%")
    print(f"Avg failed attempts - Fraud: {df[df['fraud']==1]['failed_attempts'].mean():.2f}, Legitimate: {df[df['fraud']==0]['failed_attempts'].mean():.2f}")
    print(f"Night transactions (22-6) - Fraud: {(df[df['fraud']==1]['hour_of_day'].isin([22,23,0,1,2,3,4,5,6])).mean()*100:.1f}%, Legitimate: {(df[df['fraud']==0]['hour_of_day'].isin([22,23,0,1,2,3,4,5,6])).mean()*100:.1f}%")
    print(f"\nFirst few rows:")
    print(df.head())


if __name__ == "__main__":
    main()

