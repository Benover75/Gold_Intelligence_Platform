"""
Data Validation Module
Validates gold price data integrity and generates statistics
"""

import os
import pandas as pd
import numpy as np
import logging
from typing import Dict, Tuple, Any

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Constants
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
INPUT_FILE = os.path.join(DATA_DIR, "gold_history.csv")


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
    
    # Don't parse dates as datetime - keep as strings due to historical dates before 1677
    df = pd.read_csv(filepath)
    logger.info(f"Loaded {len(df)} records from {filepath}")
    return df


def validate_date_monotonicity(df: pd.DataFrame) -> Tuple[bool, str]:
    """
    Validate that dates are in chronological order.
    
    Args:
        df: DataFrame with 'date' column
        
    Returns:
        Tuple[bool, str]: (is_valid, message)
    """
    if 'date' not in df.columns:
        return False, "Missing 'date' column"
    
    # String dates in YYYY-MM-DD format sort correctly as strings
    is_sorted = df['date'].is_monotonic_increasing
    
    if is_sorted:
        return True, "Dates are in chronological order"
    else:
        return False, "Dates are not in chronological order"


def validate_no_missing_prices(df: pd.DataFrame) -> Tuple[bool, str]:
    """
    Validate that there are no missing price values.
    
    Args:
        df: DataFrame with 'price' column
        
    Returns:
        Tuple[bool, str]: (is_valid, message)
    """
    if 'price' not in df.columns:
        return False, "Missing 'price' column"
    
    missing_count = df['price'].isna().sum()
    
    if missing_count == 0:
        return True, "No missing price values"
    else:
        missing_pct = (missing_count / len(df)) * 100
        return False, f"Found {missing_count} missing prices ({missing_pct:.2f}%)"


def validate_price_range(df: pd.DataFrame, min_price: float = 0, max_price: float = 100000) -> Tuple[bool, str]:
    """
    Validate that prices are within reasonable range.
    
    Args:
        df: DataFrame with 'price' column
        min_price: Minimum acceptable price
        max_price: Maximum acceptable price
        
    Returns:
        Tuple[bool, str]: (is_valid, message)
    """
    if 'price' not in df.columns:
        return False, "Missing 'price' column"
    
    out_of_range = df[(df['price'] < min_price) | (df['price'] > max_price)]
    
    if len(out_of_range) == 0:
        return True, f"All prices within range [${min_price}, ${max_price}]"
    else:
        return False, f"Found {len(out_of_range)} prices outside valid range"


def validate_no_duplicates(df: pd.DataFrame) -> Tuple[bool, str]:
    """
    Validate that there are no duplicate dates.
    
    Args:
        df: DataFrame with 'date' column
        
    Returns:
        Tuple[bool, str]: (is_valid, message)
    """
    if 'date' not in df.columns:
        return False, "Missing 'date' column"
    
    duplicates = df['date'].duplicated().sum()
    
    if duplicates == 0:
        return True, "No duplicate dates found"
    else:
        return False, f"Found {duplicates} duplicate dates"


def generate_basic_stats(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Generate basic statistics for the gold price data.
    
    Args:
        df: DataFrame with gold price data
        
    Returns:
        Dict: Statistics dictionary
    """
    stats = {
        'total_records': len(df),
        'date_range': {
            'start': str(df['date'].min()) if 'date' in df.columns else None,
            'end': str(df['date'].max()) if 'date' in df.columns else None
        },
        'price_stats': {
            'min': float(df['price'].min()) if 'price' in df.columns else None,
            'max': float(df['price'].max()) if 'price' in df.columns else None,
            'mean': float(df['price'].mean()) if 'price' in df.columns else None,
            'median': float(df['price'].median()) if 'price' in df.columns else None,
            'std': float(df['price'].std()) if 'price' in df.columns else None
        },
        'missing_values': {
            'date': int(df['date'].isna().sum()) if 'date' in df.columns else None,
            'price': int(df['price'].isna().sum()) if 'price' in df.columns else None
        }
    }
    
    # Add current price (most recent - last row since sorted)
    if 'price' in df.columns and 'date' in df.columns:
        latest_idx = df['date'].idxmax()
        stats['current_price'] = float(df.loc[latest_idx, 'price'])
        stats['current_date'] = str(df.loc[latest_idx, 'date'])
    
    return stats


def run_validation(filepath: str = None) -> Tuple[bool, Dict[str, Any]]:
    """
    Run complete data validation pipeline.
    
    Args:
        filepath: Path to CSV file to validate
        
    Returns:
        Tuple[bool, Dict]: (all_valid, validation_report)
    """
    logger.info("Starting data validation...")
    
    # Load data
    df = load_data(filepath)
    
    # Run validations
    validations = {
        'date_monotonicity': validate_date_monotonicity(df),
        'no_missing_prices': validate_no_missing_prices(df),
        'price_range': validate_price_range(df),
        'no_duplicates': validate_no_duplicates(df)
    }
    
    # Generate report
    report = {
        'validations': {},
        'statistics': generate_basic_stats(df),
        'all_valid': True
    }
    
    for name, (is_valid, message) in validations.items():
        report['validations'][name] = {
            'valid': is_valid,
            'message': message
        }
        if not is_valid:
            report['all_valid'] = False
            logger.warning(f"Validation failed - {name}: {message}")
        else:
            logger.info(f"Validation passed - {name}: {message}")
    
    logger.info(f"Data validation completed. All valid: {report['all_valid']}")
    return report['all_valid'], report


if __name__ == "__main__":
    is_valid, report = run_validation()
    
    print("\n" + "="*50)
    print("DATA VALIDATION REPORT")
    print("="*50)
    
    print("\nValidation Results:")
    for name, result in report['validations'].items():
        status = "✓" if result['valid'] else "✗"
        print(f"  {status} {name}: {result['message']}")
    
    print("\nStatistics:")
    stats = report['statistics']
    print(f"  Total Records: {stats['total_records']}")
    if stats['date_range']['start']:
        print(f"  Date Range: {stats['date_range']['start']} to {stats['date_range']['end']}")
    if stats['price_stats']['min']:
        print(f"  Price Range: ${stats['price_stats']['min']:.2f} to ${stats['price_stats']['max']:.2f}")
        print(f"  Mean Price: ${stats['price_stats']['mean']:.2f}")
        print(f"  Median Price: ${stats['price_stats']['median']:.2f}")
    
    print("\n" + "="*50)
    print(f"OVERALL STATUS: {'PASSED' if is_valid else 'FAILED'}")
    print("="*50)
