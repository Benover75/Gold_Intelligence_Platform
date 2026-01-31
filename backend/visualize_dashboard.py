"""
Dashboard Visualization Module
Exports statistics and data for frontend dashboard
"""

import os
import json
import pandas as pd
import numpy as np
import logging
from typing import Dict, Any, List
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Constants
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
INPUT_FILE = os.path.join(DATA_DIR, "gold_with_predictions.csv")
HISTORY_FILE = os.path.join(DATA_DIR, "gold_history.csv")
STATS_FILE = os.path.join(DATA_DIR, "dashboard_stats.json")


def load_data() -> pd.DataFrame:
    """
    Load gold price data from CSV.
    
    Returns:
        pd.DataFrame: Loaded data
    """
    filepath = INPUT_FILE if os.path.exists(INPUT_FILE) else HISTORY_FILE
    # Keep date as string since historical data goes back to 1258
    df = pd.read_csv(filepath)
    logger.info(f"Loaded {len(df)} records from {filepath}")
    return df


def calculate_kpis(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Calculate key performance indicators for dashboard.
    
    Args:
        df: DataFrame with gold price data
        
    Returns:
        Dict: KPI values
    """
    # Filter to historical data
    historical = df[~df.get('is_forecast', False)] if 'is_forecast' in df.columns else df
    historical = historical.dropna(subset=['price'])
    
    # Current/latest values (dates are strings in YYYY-MM-DD format)
    latest_idx = historical['date'].idxmax()
    current_price = float(historical.loc[latest_idx, 'price'])
    current_date = str(historical.loc[latest_idx, 'date'])
    
    # Price statistics
    price_stats = {
        'current': current_price,
        'current_date': current_date,
        'all_time_high': float(historical['price'].max()),
        'all_time_low': float(historical['price'].min()),
        'average': float(historical['price'].mean()),
        'median': float(historical['price'].median()),
        'std_dev': float(historical['price'].std())
    }
    
    # Sort by date (string comparison works for YYYY-MM-DD)
    historical = historical.sort_values('date')
    
    # Calculate returns - using simple index-based estimates instead of date math
    returns = {}
    
    # All time return (from first record)
    first_price = float(historical.iloc[0]['price'])
    returns['all_time'] = ((current_price - first_price) / first_price) * 100
    
    # Recent trend (last 30 records)
    if len(historical) > 30:
        recent_data = historical.tail(30)
        recent_change = float(recent_data.iloc[-1]['price'] - recent_data.iloc[0]['price'])
        recent_pct = (recent_change / float(recent_data.iloc[0]['price'])) * 100
        trend = {
            'change': recent_change,
            'percent': recent_pct,
            'direction': 'up' if recent_change > 0 else 'down'
        }
    else:
        trend = {'change': 0, 'percent': 0, 'direction': 'flat'}
    
    kpis = {
        'price': price_stats,
        'returns': returns,
        'trend': trend,
        'data_range': {
            'start': str(historical['date'].min()),
            'end': str(historical['date'].max()),
            'total_records': len(historical)
        }
    }
    
    return kpis


def get_chart_data(df: pd.DataFrame, sample_size: int = 1000) -> List[Dict]:
    """
    Get data formatted for Chart.js.
    
    Args:
        df: DataFrame with gold price data
        sample_size: Maximum number of points to return
        
    Returns:
        List: Chart data points
    """
    historical = df[~df.get('is_forecast', False)] if 'is_forecast' in df.columns else df
    historical = historical.sort_values('date')
    
    # Sample if too many records
    if len(historical) > sample_size:
        indices = np.linspace(0, len(historical) - 1, sample_size, dtype=int)
        historical = historical.iloc[indices]
    
    chart_data = []
    for _, row in historical.iterrows():
        point = {
            'date': str(row['date']),
            'price': float(row['price']) if pd.notna(row['price']) else None
        }
        if 'predicted_price' in row and pd.notna(row['predicted_price']):
            point['predicted'] = float(row['predicted_price'])
        chart_data.append(point)
    
    return chart_data


def get_forecast_data(df: pd.DataFrame) -> List[Dict]:
    """
    Get forecast data formatted for charts.
    
    Args:
        df: DataFrame with forecast data
        
    Returns:
        List: Forecast data points
    """
    if 'is_forecast' not in df.columns:
        return []
    
    forecast = df[df['is_forecast'] == True].sort_values('date')
    
    forecast_data = []
    for _, row in forecast.iterrows():
        forecast_data.append({
            'date': str(row['date']),
            'predicted': float(row['predicted_price']) if pd.notna(row['predicted_price']) else None
        })
    
    return forecast_data


def export_dashboard_data() -> Dict[str, Any]:
    """
    Export all data needed for dashboard.
    
    Returns:
        Dict: Complete dashboard data
    """
    logger.info("Exporting dashboard data...")
    
    df = load_data()
    
    dashboard_data = {
        'generated_at': datetime.now().isoformat(),
        'kpis': calculate_kpis(df),
        'chart_data': get_chart_data(df),
        'forecast_data': get_forecast_data(df)
    }
    
    # Save to JSON file
    with open(STATS_FILE, 'w') as f:
        json.dump(dashboard_data, f, indent=2, default=str)
    
    logger.info(f"Dashboard data exported to {STATS_FILE}")
    return dashboard_data


def get_summary_stats() -> Dict[str, Any]:
    """
    Get summary statistics for API endpoint.
    
    Returns:
        Dict: Summary statistics
    """
    df = load_data()
    historical = df[~df.get('is_forecast', False)] if 'is_forecast' in df.columns else df
    historical = historical.dropna(subset=['price'])
    
    return {
        'total_records': len(historical),
        'date_range': {
            'start': str(historical['date'].min()),
            'end': str(historical['date'].max())
        },
        'current_price': float(historical.loc[historical['date'].idxmax(), 'price']),
        'all_time_high': float(historical['price'].max()),
        'all_time_low': float(historical['price'].min()),
        'average_price': float(historical['price'].mean()),
        'price_std_dev': float(historical['price'].std())
    }


if __name__ == "__main__":
    data = export_dashboard_data()
    
    print("\n" + "="*50)
    print("DASHBOARD DATA EXPORT REPORT")
    print("="*50)
    
    kpis = data['kpis']
    
    print("\nPrice KPIs:")
    print(f"  Current Price: ${kpis['price']['current']:,.2f}")
    print(f"  All-Time High: ${kpis['price']['all_time_high']:,.2f}")
    print(f"  All-Time Low: ${kpis['price']['all_time_low']:,.2f}")
    print(f"  Average: ${kpis['price']['average']:,.2f}")
    
    print("\nReturns:")
    for period, value in kpis['returns'].items():
        print(f"  {period.replace('_', ' ').title()}: {value:+.2f}%")
    
    print("\n30-Day Trend:")
    trend = kpis['trend']
    print(f"  Direction: {trend['direction'].upper()}")
    print(f"  Change: ${trend['change']:+,.2f} ({trend['percent']:+.2f}%)")
    
    print("\nData Export:")
    print(f"  Chart points: {len(data['chart_data'])}")
    print(f"  Forecast points: {len(data['forecast_data'])}")
    print(f"  Saved to: {STATS_FILE}")
    
    print("\n" + "="*50)
