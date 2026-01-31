"""
ML Model Module
Trains Linear Regression model for gold price prediction
"""

import os
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import logging
from typing import Dict, Any, Tuple
import pickle

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Constants
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
INPUT_FILE = os.path.join(DATA_DIR, "gold_history.csv")
OUTPUT_FILE = os.path.join(DATA_DIR, "gold_with_predictions.csv")
MODEL_FILE = os.path.join(DATA_DIR, "model.pkl")


def load_data(filepath: str = None) -> pd.DataFrame:
    """
    Load gold price data from CSV.
    
    Args:
        filepath: Path to CSV file
        
    Returns:
        pd.DataFrame: Loaded data
    """
    if filepath is None:
        filepath = INPUT_FILE
    
    # Keep date as string - will create ordinal index manually
    df = pd.read_csv(filepath)
    logger.info(f"Loaded {len(df)} records from {filepath}")
    return df


def prepare_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Prepare features for ML model.
    
    Args:
        df: DataFrame with date and price columns
        
    Returns:
        pd.DataFrame: DataFrame with additional features
    """
    df = df.copy()
    
    # Use simple row index as ordinal (data is already sorted by date)
    df['date_ordinal'] = np.arange(len(df))
    
    # Extract year from date string (YYYY-MM-DD format)
    if 'date' in df.columns:
        df['year'] = df['date'].str[:4].astype(int)
    
    # Create rolling averages (handle edge cases)
    if len(df) > 30:
        df['rolling_mean_30'] = df['price'].rolling(window=30, min_periods=1).mean()
    else:
        df['rolling_mean_30'] = df['price'].expanding().mean()
    
    if len(df) > 365:
        df['rolling_mean_365'] = df['price'].rolling(window=365, min_periods=1).mean()
    else:
        df['rolling_mean_365'] = df['price'].expanding().mean()
    
    # Calculate price changes
    df['price_change'] = df['price'].diff().fillna(0)
    df['price_pct_change'] = df['price'].pct_change().fillna(0)
    
    logger.info(f"Prepared {len(df.columns)} features")
    return df


def train_model(df: pd.DataFrame, test_size: float = 0.2) -> Tuple[LinearRegression, Dict[str, float]]:
    """
    Train Linear Regression model.
    
    Args:
        df: DataFrame with features
        test_size: Proportion of data for testing
        
    Returns:
        Tuple[LinearRegression, Dict]: Trained model and metrics
    """
    # Prepare features (using date_ordinal as primary feature for time series)
    feature_cols = ['date_ordinal']
    X = df[feature_cols].values
    y = df['price'].values
    
    # Split data (maintaining temporal order)
    split_idx = int(len(df) * (1 - test_size))
    X_train, X_test = X[:split_idx], X[split_idx:]
    y_train, y_test = y[:split_idx], y[split_idx:]
    
    logger.info(f"Training on {len(X_train)} samples, testing on {len(X_test)} samples")
    
    # Train model
    model = LinearRegression()
    model.fit(X_train, y_train)
    
    # Make predictions
    y_pred_train = model.predict(X_train)
    y_pred_test = model.predict(X_test)
    
    # Calculate metrics
    metrics = {
        'train_rmse': float(np.sqrt(mean_squared_error(y_train, y_pred_train))),
        'test_rmse': float(np.sqrt(mean_squared_error(y_test, y_pred_test))),
        'train_mae': float(mean_absolute_error(y_train, y_pred_train)),
        'test_mae': float(mean_absolute_error(y_test, y_pred_test)),
        'train_r2': float(r2_score(y_train, y_pred_train)),
        'test_r2': float(r2_score(y_test, y_pred_test)),
        'coefficient': float(model.coef_[0]),
        'intercept': float(model.intercept_)
    }
    
    logger.info(f"Model trained - Test R²: {metrics['test_r2']:.4f}, Test RMSE: ${metrics['test_rmse']:.2f}")
    
    return model, metrics


def generate_predictions(model: LinearRegression, df: pd.DataFrame, future_days: int = 365) -> pd.DataFrame:
    """
    Generate predictions for existing data and future dates.
    
    Args:
        model: Trained model
        df: DataFrame with prepared features
        future_days: Number of days to predict into future
        
    Returns:
        pd.DataFrame: Data with predictions
    """
    df = df.copy()
    
    # Predict for existing data
    X = df[['date_ordinal']].values
    df['predicted_price'] = model.predict(X)
    
    # Calculate residuals
    df['residual'] = df['price'] - df['predicted_price']
    
    # Generate future predictions using ordinal index
    last_date = df['date'].max()  # String format YYYY-MM-DD
    last_ordinal = df['date_ordinal'].max()
    
    # Generate future date strings and ordinals
    future_ordinals = np.arange(last_ordinal + 1, last_ordinal + future_days + 1)
    future_predictions = model.predict(future_ordinals.reshape(-1, 1))
    
    # Generate future dates as strings
    from datetime import datetime, timedelta
    last_date_obj = datetime.strptime(last_date, '%Y-%m-%d')
    future_dates = [(last_date_obj + timedelta(days=i+1)).strftime('%Y-%m-%d') for i in range(future_days)]
    
    future_df = pd.DataFrame({
        'date': future_dates,
        'date_ordinal': future_ordinals,
        'price': np.nan,  # No actual price for future
        'predicted_price': future_predictions,
        'is_forecast': True
    })
    
    df['is_forecast'] = False
    
    # Combine historical and future
    result_df = pd.concat([df, future_df], ignore_index=True)
    
    logger.info(f"Generated predictions for {len(df)} historical + {future_days} future days")
    
    return result_df


def save_model(model: LinearRegression, filepath: str = None) -> str:
    """
    Save trained model to file.
    
    Args:
        model: Trained model
        filepath: Output file path
        
    Returns:
        str: Path to saved model
    """
    if filepath is None:
        filepath = MODEL_FILE
    
    with open(filepath, 'wb') as f:
        pickle.dump(model, f)
    
    logger.info(f"Model saved to {filepath}")
    return filepath


def save_predictions(df: pd.DataFrame, filepath: str = None) -> str:
    """
    Save predictions to CSV.
    
    Args:
        df: DataFrame with predictions
        filepath: Output file path
        
    Returns:
        str: Path to saved file
    """
    if filepath is None:
        filepath = OUTPUT_FILE
    
    # Select columns to save
    save_cols = ['date', 'price', 'predicted_price', 'residual', 'is_forecast']
    save_cols = [c for c in save_cols if c in df.columns]
    
    df[save_cols].to_csv(filepath, index=False)
    logger.info(f"Predictions saved to {filepath}")
    
    return filepath


def run_modeling() -> Tuple[LinearRegression, Dict[str, Any], pd.DataFrame]:
    """
    Run complete modeling pipeline.
    
    Returns:
        Tuple: (model, metrics, predictions_df)
    """
    logger.info("Starting ML modeling pipeline...")
    
    # Load and prepare data
    df = load_data()
    df = prepare_features(df)
    
    # Train model
    model, metrics = train_model(df)
    
    # Generate predictions
    predictions_df = generate_predictions(model, df)
    
    # Save outputs
    save_model(model)
    save_predictions(predictions_df)
    
    logger.info("ML modeling pipeline completed!")
    
    return model, metrics, predictions_df


if __name__ == "__main__":
    model, metrics, predictions = run_modeling()
    
    print("\n" + "="*50)
    print("ML MODEL TRAINING REPORT")
    print("="*50)
    
    print("\nModel Performance:")
    print(f"  Training R²: {metrics['train_r2']:.4f}")
    print(f"  Test R²: {metrics['test_r2']:.4f}")
    print(f"  Training RMSE: ${metrics['train_rmse']:.2f}")
    print(f"  Test RMSE: ${metrics['test_rmse']:.2f}")
    print(f"  Training MAE: ${metrics['train_mae']:.2f}")
    print(f"  Test MAE: ${metrics['test_mae']:.2f}")
    
    print("\nModel Parameters:")
    print(f"  Coefficient (slope): {metrics['coefficient']:.6f}")
    print(f"  Intercept: ${metrics['intercept']:.2f}")
    
    print("\nPredictions:")
    historical = predictions[~predictions['is_forecast']]
    forecast = predictions[predictions['is_forecast']]
    print(f"  Historical records: {len(historical)}")
    print(f"  Forecast records: {len(forecast)}")
    if len(forecast) > 0:
        print(f"  Forecast range: {forecast['predicted_price'].min():.2f} to ${forecast['predicted_price'].max():.2f}")
    
    print("\n" + "="*50)
