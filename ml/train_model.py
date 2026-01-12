"""
Machine Learning model training for UPI fraud detection using Logistic Regression.
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
import pickle
import os


def load_data(data_path: str) -> pd.DataFrame:
    """
    Load transaction data from CSV file.
    
    Args:
        data_path: Path to the transactions CSV file
        
    Returns:
        DataFrame with transaction data
    """
    df = pd.read_csv(data_path)
    return df


def preprocess_data(df: pd.DataFrame) -> tuple:
    """
    Preprocess data for model training.
    
    Args:
        df: Raw transaction DataFrame
        
    Returns:
        Tuple of (X, y) where X is features and y is target
    """
    # Select features as specified
    feature_columns = [
        'amount',
        'hour_of_day',
        'is_new_payee',
        'failed_attempts',
        'location_change',
        'device_change'
    ]
    
    # Check if all required columns exist
    missing_columns = [col for col in feature_columns if col not in df.columns]
    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")
    
    # Extract features
    X = df[feature_columns].copy()
    
    # Handle missing values
    X = X.fillna(0)
    
    # Target variable
    if 'fraud' not in df.columns:
        raise ValueError("Target column 'fraud' not found in dataset")
    
    y = df['fraud']
    
    return X, y


def train_model(X: pd.DataFrame, y: pd.Series) -> LogisticRegression:
    """
    Train a Logistic Regression classifier for fraud detection.
    
    Args:
        X: Feature matrix
        y: Target vector
        
    Returns:
        Trained model
    """
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Train Logistic Regression model
    model = LogisticRegression(
        random_state=42,
        max_iter=1000,
        class_weight='balanced'  # Handle class imbalance
    )
    
    print("Training Logistic Regression model...")
    model.fit(X_train, y_train)
    
    # Make predictions
    y_pred = model.predict(X_test)
    
    # Calculate accuracy
    accuracy = accuracy_score(y_test, y_pred)
    
    # Calculate confusion matrix
    cm = confusion_matrix(y_test, y_pred)
    
    # Print results
    print("\n" + "=" * 60)
    print("MODEL EVALUATION RESULTS")
    print("=" * 60)
    print(f"\nAccuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")
    
    print("\nConfusion Matrix:")
    print(" " * 20 + "Predicted")
    print(" " * 15 + "Legitimate" + " " * 5 + "Fraud")
    print("Actual Legitimate" + " " * 5 + f"{cm[0][0]:6d}" + " " * 5 + f"{cm[0][1]:6d}")
    print("Actual Fraud" + " " * 10 + f"{cm[1][0]:6d}" + " " * 5 + f"{cm[1][1]:6d}")
    
    print("\nConfusion Matrix (Detailed):")
    print(f"True Negatives (TN):  {cm[0][0]} - Correctly predicted legitimate")
    print(f"False Positives (FP): {cm[0][1]} - Legitimate predicted as fraud")
    print(f"False Negatives (FN): {cm[1][0]} - Fraud predicted as legitimate")
    print(f"True Positives (TP):  {cm[1][1]} - Correctly predicted fraud")
    
    # Calculate additional metrics
    tn, fp, fn, tp = cm.ravel()
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0
    f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
    
    print("\nAdditional Metrics:")
    print(f"Precision: {precision:.4f}")
    print(f"Recall:    {recall:.4f}")
    print(f"F1-Score:  {f1_score:.4f}")
    
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=['Legitimate', 'Fraud']))
    
    return model


def save_model(model: LogisticRegression, model_path: str):
    """
    Save trained model to pickle file.
    
    Args:
        model: Trained model
        model_path: Path to save the model
    """
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    with open(model_path, 'wb') as f:
        pickle.dump(model, f)
    print(f"\nModel saved to {model_path}")


def main():
    """Main training pipeline."""
    # Paths
    data_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'transactions.csv')
    model_path = os.path.join(os.path.dirname(__file__), '..', 'model', 'fraud_model.pkl')
    
    try:
        # Load and preprocess data
        print("=" * 60)
        print("UPI FRAUD DETECTION - MODEL TRAINING")
        print("=" * 60)
        print("\nLoading data...")
        df = load_data(data_path)
        print(f"Loaded {len(df)} transactions")
        
        # Display data info
        print(f"\nDataset Info:")
        print(f"  Columns: {list(df.columns)}")
        print(f"  Fraud cases: {df['fraud'].sum()} ({df['fraud'].mean()*100:.2f}%)")
        print(f"  Legitimate cases: {(df['fraud']==0).sum()} ({(df['fraud']==0).mean()*100:.2f}%)")
        
        # Preprocess
        print("\nPreprocessing data...")
        X, y = preprocess_data(df)
        print(f"Features used: {list(X.columns)}")
        print(f"Feature shape: {X.shape}")
        
        # Train model
        print("\n" + "=" * 60)
        model = train_model(X, y)
        
        # Save model
        print("\n" + "=" * 60)
        print("Saving model...")
        save_model(model, model_path)
        
        print("\n" + "=" * 60)
        print("Training completed successfully!")
        print("=" * 60)
        
    except FileNotFoundError:
        print(f"Error: Data file not found at {data_path}")
        print("Please ensure data/transactions.csv exists.")
    except Exception as e:
        print(f"Error: {str(e)}")
        raise


if __name__ == "__main__":
    main()
