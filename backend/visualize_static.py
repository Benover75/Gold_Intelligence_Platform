"""
Static Visualization Module
Generates Matplotlib + Seaborn plots for gold price analysis
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import logging
from typing import Optional

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Constants
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
PLOTS_DIR = os.path.join(os.path.dirname(__file__), "plots")
INPUT_FILE = os.path.join(DATA_DIR, "gold_with_predictions.csv")
HISTORY_FILE = os.path.join(DATA_DIR, "gold_history.csv")

# Set style
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")


def ensure_plots_directory() -> None:
    """Create plots directory if it doesn't exist."""
    os.makedirs(PLOTS_DIR, exist_ok=True)
    logger.info(f"Plots directory ensured: {PLOTS_DIR}")


def load_data(with_predictions: bool = True) -> pd.DataFrame:
    """
    Load gold price data from CSV.
    
    Args:
        with_predictions: Whether to load predictions file
        
    Returns:
        pd.DataFrame: Loaded data
    """
    filepath = INPUT_FILE if with_predictions else HISTORY_FILE
    
    if not os.path.exists(filepath):
        filepath = HISTORY_FILE
    
    df = pd.read_csv(filepath)
    if 'date' in df.columns:
        df['date'] = pd.to_datetime(df['date'], errors='coerce')
        
    logger.info(f"Loaded {len(df)} records from {filepath}")
    return df


def plot_time_series(df: pd.DataFrame, save_path: Optional[str] = None) -> str:
    """
    Create time series plot of gold prices.
    
    Args:
        df: DataFrame with date and price columns
        save_path: Path to save plot
        
    Returns:
        str: Path to saved plot
    """
    if save_path is None:
        save_path = os.path.join(PLOTS_DIR, "time_series.png")
    
    # Filter to historical data only
    historical = df[~df.get('is_forecast', False)] if 'is_forecast' in df.columns else df
    
    fig, ax = plt.subplots(figsize=(14, 7))
    
    # Plot actual prices
    ax.plot(historical['date'], historical['price'], 
            color='#FFD700', linewidth=1.5, label='Gold Price', alpha=0.9)
    
    # Plot predictions if available
    if 'predicted_price' in df.columns:
        ax.plot(historical['date'], historical['predicted_price'], 
                color='#FF6B6B', linewidth=2, label='Model Prediction', linestyle='--', alpha=0.7)
        
        # Plot forecast
        forecast = df[df.get('is_forecast', False)] if 'is_forecast' in df.columns else pd.DataFrame()
        if len(forecast) > 0:
            ax.plot(forecast['date'], forecast['predicted_price'], 
                    color='#4ECDC4', linewidth=2, label='Future Forecast', linestyle=':')
    
    ax.set_xlabel('Date', fontsize=12)
    ax.set_ylabel('Price (USD/oz)', fontsize=12)
    ax.set_title('Historical Gold Prices (1258-Present)', fontsize=16, fontweight='bold')
    ax.legend(loc='upper left')
    ax.grid(True, alpha=0.3)
    
    # Format y-axis as currency
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x:,.0f}'))
    
    plt.tight_layout()
    fig.savefig(save_path, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    
    logger.info(f"Time series plot saved to {save_path}")
    return save_path


def plot_price_distribution(df: pd.DataFrame, save_path: Optional[str] = None) -> str:
    """
    Create price distribution histogram.
    
    Args:
        df: DataFrame with price column
        save_path: Path to save plot
        
    Returns:
        str: Path to saved plot
    """
    if save_path is None:
        save_path = os.path.join(PLOTS_DIR, "price_distribution.png")
    
    historical = df[~df.get('is_forecast', False)] if 'is_forecast' in df.columns else df
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Create histogram with KDE
    sns.histplot(data=historical, x='price', bins=50, kde=True, 
                 color='#FFD700', alpha=0.7, edgecolor='black', ax=ax)
    
    # Add vertical lines for statistics
    mean_price = historical['price'].mean()
    median_price = historical['price'].median()
    
    ax.axvline(mean_price, color='#FF6B6B', linestyle='--', linewidth=2, label=f'Mean: ${mean_price:,.0f}')
    ax.axvline(median_price, color='#4ECDC4', linestyle='--', linewidth=2, label=f'Median: ${median_price:,.0f}')
    
    ax.set_xlabel('Price (USD/oz)', fontsize=12)
    ax.set_ylabel('Frequency', fontsize=12)
    ax.set_title('Gold Price Distribution', fontsize=16, fontweight='bold')
    ax.legend()
    
    plt.tight_layout()
    fig.savefig(save_path, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    
    logger.info(f"Price distribution plot saved to {save_path}")
    return save_path


def plot_rolling_trends(df: pd.DataFrame, save_path: Optional[str] = None) -> str:
    """
    Create rolling average trends plot.
    
    Args:
        df: DataFrame with date and price columns
        save_path: Path to save plot
        
    Returns:
        str: Path to saved plot
    """
    if save_path is None:
        save_path = os.path.join(PLOTS_DIR, "rolling_trends.png")
    
    historical = df[~df.get('is_forecast', False)] if 'is_forecast' in df.columns else df
    historical = historical.copy()
    
    # Calculate rolling averages
    historical['MA_30'] = historical['price'].rolling(window=30, min_periods=1).mean()
    historical['MA_365'] = historical['price'].rolling(window=365, min_periods=1).mean()
    
    fig, ax = plt.subplots(figsize=(14, 7))
    
    # Plot price and moving averages
    ax.plot(historical['date'], historical['price'], 
            color='#FFD700', alpha=0.5, linewidth=1, label='Daily Price')
    ax.plot(historical['date'], historical['MA_30'], 
            color='#FF6B6B', linewidth=2, label='30-Day MA')
    ax.plot(historical['date'], historical['MA_365'], 
            color='#4ECDC4', linewidth=2.5, label='365-Day MA')
    
    ax.set_xlabel('Date', fontsize=12)
    ax.set_ylabel('Price (USD/oz)', fontsize=12)
    ax.set_title('Gold Price Rolling Averages', fontsize=16, fontweight='bold')
    ax.legend(loc='upper left')
    ax.grid(True, alpha=0.3)
    
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x:,.0f}'))
    
    plt.tight_layout()
    fig.savefig(save_path, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    
    logger.info(f"Rolling trends plot saved to {save_path}")
    return save_path


def plot_residuals(df: pd.DataFrame, save_path: Optional[str] = None) -> str:
    """
    Create residuals analysis plot.
    
    Args:
        df: DataFrame with residual column
        save_path: Path to save plot
        
    Returns:
        str: Path to saved plot
    """
    if save_path is None:
        save_path = os.path.join(PLOTS_DIR, "residuals.png")
    
    if 'residual' not in df.columns:
        logger.warning("No residual column found, skipping residuals plot")
        return ""
    
    historical = df[~df.get('is_forecast', False)] if 'is_forecast' in df.columns else df
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    # Residuals over time
    axes[0].scatter(historical['date'], historical['residual'], 
                    alpha=0.5, s=10, color='#FFD700')
    axes[0].axhline(y=0, color='#FF6B6B', linestyle='--', linewidth=2)
    axes[0].set_xlabel('Date', fontsize=11)
    axes[0].set_ylabel('Residual (USD)', fontsize=11)
    axes[0].set_title('Residuals Over Time', fontsize=14, fontweight='bold')
    
    # Residuals distribution
    sns.histplot(data=historical, x='residual', bins=50, kde=True, 
                 color='#4ECDC4', alpha=0.7, ax=axes[1])
    axes[1].axvline(x=0, color='#FF6B6B', linestyle='--', linewidth=2)
    axes[1].set_xlabel('Residual (USD)', fontsize=11)
    axes[1].set_ylabel('Frequency', fontsize=11)
    axes[1].set_title('Residuals Distribution', fontsize=14, fontweight='bold')
    
    plt.suptitle('Model Residuals Analysis', fontsize=16, fontweight='bold', y=1.02)
    plt.tight_layout()
    fig.savefig(save_path, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    
    logger.info(f"Residuals plot saved to {save_path}")
    return save_path


def plot_century_heatmap(df: pd.DataFrame, save_path: Optional[str] = None) -> str:
    """
    Create century heatmap of average prices.
    
    Args:
        df: DataFrame with date and price columns
        save_path: Path to save plot
        
    Returns:
        str: Path to saved plot
    """
    if save_path is None:
        save_path = os.path.join(PLOTS_DIR, "century_heatmap.png")
    
    historical = df[~df.get('is_forecast', False)] if 'is_forecast' in df.columns else df
    historical = historical.copy()
    
    # Extract year and decade
    historical['year'] = historical['date'].dt.year
    historical['decade'] = (historical['year'] // 10) * 10
    historical['century'] = (historical['year'] // 100) * 100
    
    # Group by decade and calculate average
    decade_avg = historical.groupby('decade')['price'].mean().reset_index()
    
    # Create heatmap data
    fig, ax = plt.subplots(figsize=(14, 6))
    
    # Create bar chart instead of heatmap for better visualization
    colors = plt.cm.YlOrRd(np.linspace(0.2, 0.9, len(decade_avg)))
    bars = ax.bar(decade_avg['decade'].astype(str), decade_avg['price'], 
                  color=colors, edgecolor='black', alpha=0.8)
    
    ax.set_xlabel('Decade', fontsize=12)
    ax.set_ylabel('Average Price (USD/oz)', fontsize=12)
    ax.set_title('Average Gold Price by Decade', fontsize=16, fontweight='bold')
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x:,.0f}'))
    
    # Rotate x labels
    plt.xticks(rotation=45, ha='right')
    
    # Add value labels on bars
    for bar, val in zip(bars, decade_avg['price']):
        if val > 0:
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 20, 
                   f'${val:,.0f}', ha='center', va='bottom', fontsize=8, rotation=45)
    
    plt.tight_layout()
    fig.savefig(save_path, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    
    logger.info(f"Century heatmap saved to {save_path}")
    return save_path


def plot_yearly_returns(df: pd.DataFrame, save_path: Optional[str] = None) -> str:
    """
    Create yearly returns plot.
    
    Args:
        df: DataFrame with date and price columns
        save_path: Path to save plot
        
    Returns:
        str: Path to saved plot
    """
    if save_path is None:
        save_path = os.path.join(PLOTS_DIR, "yearly_returns.png")
    
    historical = df[~df.get('is_forecast', False)] if 'is_forecast' in df.columns else df
    historical = historical.copy()
    
    # Calculate yearly returns
    historical['year'] = historical['date'].dt.year
    yearly = historical.groupby('year')['price'].agg(['first', 'last']).reset_index()
    yearly['return'] = ((yearly['last'] - yearly['first']) / yearly['first']) * 100
    
    # Filter to last 50 years for readability
    yearly = yearly.tail(50)
    
    fig, ax = plt.subplots(figsize=(14, 6))
    
    colors = ['#4ECDC4' if r >= 0 else '#FF6B6B' for r in yearly['return']]
    ax.bar(yearly['year'], yearly['return'], color=colors, edgecolor='black', alpha=0.8)
    
    ax.axhline(y=0, color='black', linestyle='-', linewidth=1)
    ax.set_xlabel('Year', fontsize=12)
    ax.set_ylabel('Annual Return (%)', fontsize=12)
    ax.set_title('Gold Annual Returns (Last 50 Years)', fontsize=16, fontweight='bold')
    
    plt.tight_layout()
    fig.savefig(save_path, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    
    logger.info(f"Yearly returns plot saved to {save_path}")
    return save_path


def generate_all_plots() -> dict:
    """
    Generate all static visualization plots.
    
    Returns:
        dict: Dictionary of plot names to file paths
    """
    logger.info("Starting static visualization generation...")
    
    ensure_plots_directory()
    df = load_data()
    
    plots = {}
    
    try:
        plots['time_series'] = plot_time_series(df)
    except Exception as e:
        logger.error(f"Failed to generate time series plot: {e}")
    
    try:
        plots['price_distribution'] = plot_price_distribution(df)
    except Exception as e:
        logger.error(f"Failed to generate price distribution plot: {e}")
    
    try:
        plots['rolling_trends'] = plot_rolling_trends(df)
    except Exception as e:
        logger.error(f"Failed to generate rolling trends plot: {e}")
    
    try:
        plots['residuals'] = plot_residuals(df)
    except Exception as e:
        logger.error(f"Failed to generate residuals plot: {e}")
    
    try:
        plots['century_heatmap'] = plot_century_heatmap(df)
    except Exception as e:
        logger.error(f"Failed to generate century heatmap: {e}")
    
    try:
        plots['yearly_returns'] = plot_yearly_returns(df)
    except Exception as e:
        logger.error(f"Failed to generate yearly returns plot: {e}")
    
    logger.info(f"Generated {len(plots)} plots successfully!")
    return plots


if __name__ == "__main__":
    plots = generate_all_plots()
    
    print("\n" + "="*50)
    print("VISUALIZATION GENERATION REPORT")
    print("="*50)
    
    print("\nGenerated Plots:")
    for name, path in plots.items():
        if path:
            print(f"  [OK] {name}: {path}")
        else:
            print(f"  [FAILED] {name}: Failed")
    
    print("\n" + "="*50)
