"""
FastAPI Application
Gold Intelligence Platform API
"""

import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from typing import Optional
import pandas as pd
import json
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Constants
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
PLOTS_DIR = os.path.join(os.path.dirname(__file__), "plots")
HISTORY_FILE = os.path.join(DATA_DIR, "gold_history.csv")
PREDICTIONS_FILE = os.path.join(DATA_DIR, "gold_with_predictions.csv")
STATS_FILE = os.path.join(DATA_DIR, "dashboard_stats.json")

# Create FastAPI app
app = FastAPI(
    title="Gold Intelligence Platform API",
    description="API for historical gold prices, predictions, and analytics",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def load_gold_data() -> pd.DataFrame:
    """Load gold data, preferring predictions file if available."""
    if os.path.exists(PREDICTIONS_FILE):
        df = pd.read_csv(PREDICTIONS_FILE)
    elif os.path.exists(HISTORY_FILE):
        df = pd.read_csv(HISTORY_FILE)
    else:
        raise FileNotFoundError("No gold data files found. Run the data pipeline first.")
    
    # Ensure date column is datetime
    if 'date' in df.columns:
        df['date'] = pd.to_datetime(df['date'], errors='coerce')
    
    return df


@app.get("/")
async def root():
    """API root endpoint with information."""
    return {
        "name": "Gold Intelligence Platform API",
        "version": "1.0.0",
        "endpoints": {
            "/gold": "Get all historical gold price data",
            "/latest": "Get the latest gold price",
            "/stats": "Get summary statistics and KPIs",
            "/plot/{name}": "Get static plot images",
            "/forecast": "Get price forecasts",
            "/health": "Health check endpoint"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "gold-intelligence-api"}


@app.get("/gold")
async def get_gold_data(
    limit: Optional[int] = None,
    offset: Optional[int] = 0,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):
    """
    Get historical gold price data.
    
    Parameters:
    - limit: Maximum number of records to return
    - offset: Number of records to skip
    - start_date: Filter by start date (YYYY-MM-DD)
    - end_date: Filter by end date (YYYY-MM-DD)
    """
    try:
        df = load_gold_data()
        
        # Filter out forecasts
        if 'is_forecast' in df.columns:
            df = df[df['is_forecast'] == False]
        
        # Apply date filters
        if start_date:
            df = df[df['date'] >= pd.to_datetime(start_date)]
        if end_date:
            df = df[df['date'] <= pd.to_datetime(end_date)]
        
        # Sort by date
        df = df.sort_values('date')
        
        # Apply offset and limit
        if offset:
            df = df.iloc[offset:]
        if limit:
            df = df.head(limit)
        
        # Convert to response format
        records = []
        for _, row in df.iterrows():
            record = {
                "date": row['date'].isoformat(),
                "price": float(row['price']) if pd.notna(row['price']) else None
            }
            if 'predicted_price' in row and pd.notna(row['predicted_price']):
                record["predicted_price"] = float(row['predicted_price'])
            records.append(record)
        
        return {
            "total_records": len(records),
            "data": records
        }
    
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error fetching gold data: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/latest")
async def get_latest_price():
    """Get the most recent gold price."""
    try:
        df = load_gold_data()
        
        # Filter out forecasts
        if 'is_forecast' in df.columns:
            df = df[df['is_forecast'] == False]
        
        # Get latest record
        latest_idx = df['date'].idxmax()
        latest = df.loc[latest_idx]
        
        response = {
            "date": latest['date'].isoformat(),
            "price": float(latest['price']),
        }
        
        if 'predicted_price' in latest and pd.notna(latest['predicted_price']):
            response["predicted_price"] = float(latest['predicted_price'])
        
        # Calculate change from previous day
        df_sorted = df.sort_values('date')
        if len(df_sorted) > 1:
            prev_price = float(df_sorted.iloc[-2]['price'])
            change = response["price"] - prev_price
            change_pct = (change / prev_price) * 100
            response["change"] = change
            response["change_percent"] = change_pct
        
        return response
    
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error fetching latest price: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/stats")
async def get_stats():
    """Get summary statistics and KPIs."""
    try:
        # Try to load pre-computed stats
        if os.path.exists(STATS_FILE):
            with open(STATS_FILE, 'r') as f:
                return json.load(f)
        
        # Otherwise compute on the fly
        df = load_gold_data()
        
        # Filter out forecasts
        if 'is_forecast' in df.columns:
            historical = df[df['is_forecast'] == False]
        else:
            historical = df
        
        latest_idx = historical['date'].idxmax()
        current_price = float(historical.loc[latest_idx, 'price'])
        
        # Handle date formatting safely (may be datetime or string)
        start_date = historical['date'].min()
        end_date = historical['date'].max()
        start_str = start_date.isoformat() if hasattr(start_date, 'isoformat') else str(start_date)
        end_str = end_date.isoformat() if hasattr(end_date, 'isoformat') else str(end_date)
        
        stats = {
            "total_records": len(historical),
            "date_range": {
                "start": start_str,
                "end": end_str
            },
            "price": {
                "current": current_price,
                "all_time_high": float(historical['price'].max()),
                "all_time_low": float(historical['price'].min()),
                "average": float(historical['price'].mean()),
                "median": float(historical['price'].median()),
                "std_dev": float(historical['price'].std())
            }
        }
        
        return stats
    
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error fetching stats: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/plot/{name}")
async def get_plot(name: str):
    """
    Get a static plot image.
    
    Available plots:
    - time_series
    - price_distribution
    - rolling_trends
    - residuals
    - century_heatmap
    - yearly_returns
    """
    valid_plots = [
        "time_series", "price_distribution", "rolling_trends",
        "residuals", "century_heatmap", "yearly_returns"
    ]
    
    if name not in valid_plots:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid plot name. Valid options: {valid_plots}"
        )
    
    plot_path = os.path.join(PLOTS_DIR, f"{name}.png")
    
    if not os.path.exists(plot_path):
        raise HTTPException(
            status_code=404,
            detail=f"Plot '{name}' not found. Run visualization pipeline first."
        )
    
    return FileResponse(
        plot_path,
        media_type="image/png",
        filename=f"{name}.png"
    )


@app.get("/plots")
async def list_plots():
    """List all available plots."""
    if not os.path.exists(PLOTS_DIR):
        return {"available_plots": []}
    
    plots = []
    for file in os.listdir(PLOTS_DIR):
        if file.endswith('.png'):
            name = file.replace('.png', '')
            plots.append({
                "name": name,
                "url": f"/plot/{name}"
            })
    
    return {"available_plots": plots}


@app.get("/forecast")
async def get_forecast():
    """Get price forecasts."""
    try:
        df = load_gold_data()
        
        if 'is_forecast' not in df.columns:
            return {"forecast": [], "message": "No forecast data available"}
        
        forecast = df[df['is_forecast'] == True].sort_values('date')
        
        forecast_data = []
        for _, row in forecast.iterrows():
            forecast_data.append({
                "date": row['date'].isoformat(),
                "predicted_price": float(row['predicted_price']) if pd.notna(row['predicted_price']) else None
            })
        
        return {
            "total_records": len(forecast_data),
            "forecast": forecast_data
        }
    
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error fetching forecast: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
