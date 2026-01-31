# Gold Intelligence Platform 🏆

A full-stack, autonomous AI-powered system to analyze, model, and visualize historical gold prices (1258–present) with ML predictions, advanced visualizations, and a React dashboard.

![Gold Dashboard](docs/dashboard-preview.png)

## 🚀 Features

- **Historical Gold Data**: Fetches data from 1258 to present via API
- **ML Predictions**: Linear Regression model with future price forecasting
- **Research-Grade Visualizations**: Matplotlib/Seaborn plots for analysis
- **Interactive Dashboard**: React frontend with Chart.js
- **FastAPI Backend**: CORS-enabled JSON API
- **CI/CD Pipeline**: GitHub Actions for daily updates
- **Docker Support**: Containerized deployment

## 📁 Project Structure

```
gold-intelligence-platform/
├── backend/
│   ├── app.py                  # FastAPI JSON API
│   ├── data_pipeline.py        # Fetch JSON API → CSV
│   ├── data_validation.py      # Validate data integrity
│   ├── model.py                # Train Linear Regression
│   ├── visualize_static.py     # Matplotlib + Seaborn plots
│   ├── visualize_dashboard.py  # Export stats for frontend
│   ├── orchestrator.py         # Agentic pipeline orchestration
│   ├── data/                   # CSV files
│   └── plots/                  # Generated figures
│
├── frontend/
│   └── src/
│       ├── App.jsx
│       └── components/
│           ├── GoldChart.jsx
│           ├── StatsPanel.jsx
│           └── StaticPlots.jsx
│
├── .github/workflows/
│   └── pipeline.yml            # CI/CD pipeline
│
├── requirements.txt
├── docker-compose.yml
└── README.md
```

## 🛠️ Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- npm or yarn

### Backend Setup

```bash
# Install Python dependencies
pip install -r requirements.txt

# Run the full pipeline
cd backend
python orchestrator.py

# Start the API server
uvicorn app:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

### Access the Application

- **Frontend Dashboard**: http://localhost:5173
- **API Documentation**: http://localhost:8000/docs
- **API Endpoints**:
  - `GET /gold` - All historical data
  - `GET /latest` - Latest gold price
  - `GET /stats` - Summary statistics
  - `GET /plot/{name}` - Static plot images
  - `GET /forecast` - Price predictions

## 📊 API Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /` | API information |
| `GET /health` | Health check |
| `GET /gold` | Historical gold prices (supports `limit`, `offset`, `start_date`, `end_date`) |
| `GET /latest` | Most recent gold price with daily change |
| `GET /stats` | Summary statistics and KPIs |
| `GET /plots` | List available plots |
| `GET /plot/{name}` | Get specific plot image |
| `GET /forecast` | Future price predictions |

## 🐳 Docker Deployment

```bash
# Build and run all services
docker-compose up -d

# Run data pipeline
docker-compose --profile pipeline up pipeline

# Access services
# Frontend: http://localhost:3000
# Backend: http://localhost:8000
```

## 🔄 CI/CD Pipeline

The GitHub Actions pipeline runs daily to:

1. Fetch latest gold price data
2. Validate data integrity
3. Retrain ML model
4. Generate updated visualizations
5. Export dashboard statistics
6. Commit updates to repository

## 📈 Visualizations

The platform generates the following plots:

- **Time Series**: Historical gold prices with predictions
- **Price Distribution**: Histogram with KDE
- **Rolling Trends**: 30-day and 365-day moving averages
- **Residuals Analysis**: Model error distribution
- **Decade Analysis**: Average prices by decade
- **Annual Returns**: Year-over-year performance

## 🧠 ML Model

The platform uses **Linear Regression** as a baseline model:

- Features: Time ordinal (days since start)
- Target: Gold price (USD/oz)
- Metrics: R², RMSE, MAE
- Forecast: 365 days into the future

### Future Upgrades

- LSTM/Transformer for time-series forecasting
- Feature engineering with economic indicators
- Ensemble models for improved accuracy

## 📜 License

MIT License - See [LICENSE](LICENSE) for details.

## 🙏 Acknowledgments

- Gold price data from [FreeGoldAPI](https://freegoldapi.com)
- Built with FastAPI, React, scikit-learn, Chart.js
