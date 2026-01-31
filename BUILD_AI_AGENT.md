
1️⃣ Project Overview
Goal: Build a full-stack, autonomous AI-powered system to analyze, model, and visualize historical gold prices (1258–present) with ML predictions, advanced visualizations, and a React dashboard.
Features:
•	Fetch gold data via CORS-enabled JSON API (https://freegoldapi.com/data/latest.json)
•	Time-series ML modeling (Linear Regression baseline, optional LSTM upgrade)
•	Seaborn + Matplotlib research-grade visuals
•	Interactive React dashboard with charts, stats, and plots
•	Agentic pipeline orchestration (data → validation → model → visualization)
•	GitHub CI/CD pipeline for daily updates and retraining
•	Full file structure with modular code

2️⃣ Project Plan / Phases
Phase	Tasks
1. Data Ingestion	Fetch JSON from API, validate, store locally as CSV
2. Data Validation	Ensure date monotonicity, no missing prices, basic stats
3. ML Modeling	Train Linear Regression, generate predictions
4. Visualizations	Generate static plots (Matplotlib/Seaborn) for time series, distribution, rolling trends, residuals, century heatmap
5. Dashboard	React UI with charts (Chart.js/Plotly), KPI panels, static plots
6. Backend API	FastAPI JSON API for gold, latest, plot/{name}, stats
7. Orchestration	Agentic pipeline to run ingestion → validation → model → visualization
8. MLOps	GitHub Actions pipeline for CI/CD daily runs
9. Optional Upgrade	LSTM or Transformer forecasting, interactive timeline slider, event annotation (wars, crises, inflation), cloud deployment

3️⃣ Technical Specs
Backend
•	Python 3.10+
•	FastAPI
•	Pandas, NumPy
•	scikit-learn
•	Matplotlib, Seaborn
•	Requests
Frontend
•	React 18
•	Chart.js / Plotly
•	Tailwind CSS (optional)
•	Axios / Fetch API
DevOps / MLOps
•	GitHub Actions CI/CD
•	Docker / Docker Compose
•	Daily cron for API ingestion and retraining

4️⃣ Required Skills for AI Agent
•	Python scripting, data processing
•	ML modeling (linear regression, time-series forecasting)
•	Matplotlib / Seaborn visualization
•	FastAPI development
•	React dashboard integration
•	File and folder orchestration
•	CI/CD pipelines (GitHub Actions)
•	JSON API handling and CORS awareness
•	Basic MLOps knowledge (cron jobs, agent loops)

5️⃣ File Structure (to generate automatically)
gold-intelligence-platform/
│
├── backend/
│   ├── app.py                  # FastAPI JSON API
│   ├── data_pipeline.py        # Fetch JSON API → CSV
│   ├── data_validation.py      # Validate data integrity
│   ├── model.py                # Train Linear Regression
│   ├── visualize_static.py     # Matplotlib + Seaborn plots
│   ├── visualize_dashboard.py  # Export stats for frontend
│   ├── orchestrator.py         # Agentic pipeline orchestration
│   ├── data/                   # Store CSV files
│   │   └── gold_history.csv
│   │   └── gold_with_predictions.csv
│   └── plots/                  # Store generated figures
│
├── frontend/
│   ├── package.json
│   └── src/
│       ├── App.js
│       ├── index.js
│       └── components/
│           ├── GoldChart.js
│           ├── StatsPanel.js
│           └── StaticPlots.js
│
├── requirements.txt
├── README.md
├── docker-compose.yml
└── .github/
    └── workflows/
        └── pipeline.yml


6️⃣ AI Agent Instructions
1.	Create all folders as above (backend/data, backend/plots, frontend/src/components).
2.	Generate Python backend files with the logic:
a.	data_pipeline.py → fetch JSON → save CSV
b.	data_validation.py → validate CSV
c.	model.py → train Linear Regression → save predictions CSV
d.	visualize_static.py → generate plots with Matplotlib + Seaborn
e.	visualize_dashboard.py → export summary stats JSON
f.	app.py → FastAPI endpoints (/gold, /latest, /plot/{name}, /stats)
g.	orchestrator.py → run full pipeline sequentially
3.	Generate frontend React files:
a.	App.js → main dashboard container
b.	GoldChart.js → fetch /gold endpoint and show time-series chart
c.	StatsPanel.js → fetch /stats and display KPIs
d.	StaticPlots.js → display backend static plot PNGs
4.	Setup MLOps / CI/CD:
a.	.github/workflows/pipeline.yml → daily ingestion + retraining + visualization
5.	Create requirements.txt with Python dependencies.
6.	Optional: Dockerfile + docker-compose.yml to containerize backend.
7.	Ensure AI agent writes code with modular functions (one function per step, reusable).
8.	Agent should generate all plots, CSVs, and stats automatically when pipeline runs.
9.	All URLs should be CORS-enabled so frontend can fetch data without proxy.

7️⃣ Skills Map for Agent
Module	Skills Required
Data Ingestion	Python, requests, JSON → CSV, datetime
Validation	Pandas assertions, monotonic checks, missing values
ML Model	scikit-learn, linear regression, time-series index
Visualization	Matplotlib, Seaborn, rolling averages, heatmaps
Backend API	FastAPI, CORS, JSON responses, FileResponse
Frontend	React, Chart.js / Plotly, Fetch API
Orchestration	Python subprocess, agent loop design
MLOps	GitHub Actions, Docker, scheduling, cron jobs

8️⃣ Execution Flow (Agentic Loop)
[Fetch API] → [Validate Data] → [Train Model] → [Generate Plots] → [Export Dashboard Stats] → [Serve FastAPI] → [React Dashboard Fetches Data + Plots]

•	Agent should be able to run full pipeline by executing orchestrator.py.
•	Daily updates and plotting handled automatically in CI/CD.

9️⃣ Deliverables
•	Fully functional backend Python modules
•	Generated CSVs (gold_history.csv, gold_with_predictions.csv)
•	Seaborn + Matplotlib plots
•	FastAPI JSON endpoints
•	React dashboard with charts and KPI panels
•	Agentic orchestrator pipeline
•	GitHub Actions CI/CD
•	Optional: Dockerized deployment

This BUILD_AI_AGENT.md gives complete instructions for an AI agent to automatically create the project exactly as we discussed.

