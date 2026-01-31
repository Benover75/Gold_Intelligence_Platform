"""
Data Pipeline Module
Fetches gold price data from API and saves to CSV
"""

import os
import requests
import pandas as pd
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Constants
API_URL = "https://freegoldapi.com/data/latest.json"
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
OUTPUT_FILE = os.path.join(DATA_DIR, "gold_history.csv")


def ensure_data_directory() -> None:
    """Create data directory if it doesn't exist."""
    os.makedirs(DATA_DIR, exist_ok=True)
    logger.info(f"Data directory ensured: {DATA_DIR}")


def fetch_gold_data() -> list:
    """
    Fetch gold price data from the API.
    
    Returns:
        list: JSON response from the API (list of records)
        
    Raises:
        requests.RequestException: If API request fails
    """
    logger.info(f"Fetching data from {API_URL}")
    
    response = requests.get(API_URL, timeout=30)
    response.raise_for_status()
    
    data = response.json()
    logger.info(f"Successfully fetched {len(data)} records")
    
    return data


def parse_gold_data(raw_data: list) -> pd.DataFrame:
    """
    Parse raw API response into a pandas DataFrame.
    
    Args:
        raw_data: Raw JSON response from API (list of records)
        
    Returns:
        pd.DataFrame: Parsed gold price data with columns [date, price]
    """
    # The API returns a list of records directly
    df = pd.DataFrame(raw_data)
    
    # Standardize column names (lowercase)
    df.columns = df.columns.str.lower()
    
    # Keep date as string since pandas can't handle dates before 1677 as datetime64[ns]
    # The date column is already in YYYY-MM-DD format from the API
    
    # Sort by date string (works because format is YYYY-MM-DD)
    if 'date' in df.columns:
        df = df.sort_values('date').reset_index(drop=True)
    
    logger.info(f"Parsed {len(df)} records into DataFrame")
    return df


def save_to_csv(df: pd.DataFrame, filepath: str = None) -> str:
    """
    Save DataFrame to CSV file.
    
    Args:
        df: DataFrame to save
        filepath: Output file path (defaults to OUTPUT_FILE)
        
    Returns:
        str: Path to saved file
    """
    if filepath is None:
        filepath = OUTPUT_FILE
    
    df.to_csv(filepath, index=False)
    logger.info(f"Saved {len(df)} records to {filepath}")
    
    return filepath


def run_pipeline() -> pd.DataFrame:
    """
    Run the complete data ingestion pipeline.
    
    Returns:
        pd.DataFrame: The fetched and processed gold price data
    """
    logger.info("Starting data pipeline...")
    
    # Ensure data directory exists
    ensure_data_directory()
    
    # Fetch data from API
    raw_data = fetch_gold_data()
    
    # Parse into DataFrame
    df = parse_gold_data(raw_data)
    
    # Save to CSV
    save_to_csv(df)
    
    logger.info("Data pipeline completed successfully!")
    return df


if __name__ == "__main__":
    df = run_pipeline()
    print(f"\nData Summary:")
    print(f"  Total records: {len(df)}")
    if 'date' in df.columns:
        print(f"  Date range: {df['date'].min()} to {df['date'].max()}")
    if 'price' in df.columns:
        print(f"  Price range: ${df['price'].min():.2f} to ${df['price'].max():.2f}")
