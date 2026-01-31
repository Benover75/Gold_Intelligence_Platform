import { useState, useEffect } from 'react'
import GoldChart from './components/GoldChart'
import StatsPanel from './components/StatsPanel'
import StaticPlots from './components/StaticPlots'
import './App.css'

const API_BASE_URL = 'http://localhost:8000'

function App() {
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [activeTab, setActiveTab] = useState('overview')

  useEffect(() => {
    fetchStats()
  }, [])

  const fetchStats = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/stats`)
      if (!response.ok) throw new Error('Failed to fetch stats')
      const data = await response.json()
      setStats(data)
      setLoading(false)
    } catch (err) {
      setError(err.message)
      setLoading(false)
    }
  }

  return (
    <div className="app">
      <header className="header">
        <div className="header-content">
          <div className="logo">
            <span className="gold-icon">🏆</span>
            <h1>Gold Intelligence Platform</h1>
          </div>
          <p className="subtitle">Historical Gold Price Analysis & ML Predictions</p>
        </div>
      </header>

      <nav className="nav-tabs">
        <button
          className={`nav-tab ${activeTab === 'overview' ? 'active' : ''}`}
          onClick={() => setActiveTab('overview')}
        >
          📊 Overview
        </button>
        <button
          className={`nav-tab ${activeTab === 'charts' ? 'active' : ''}`}
          onClick={() => setActiveTab('charts')}
        >
          📈 Charts
        </button>
        <button
          className={`nav-tab ${activeTab === 'analysis' ? 'active' : ''}`}
          onClick={() => setActiveTab('analysis')}
        >
          🔬 Analysis
        </button>
      </nav>

      <main className="main-content">
        {loading && (
          <div className="loading-container">
            <div className="loading-spinner"></div>
            <p>Loading gold data...</p>
          </div>
        )}

        {error && (
          <div className="error-container">
            <span className="error-icon">⚠️</span>
            <h3>Connection Error</h3>
            <p>{error}</p>
            <p className="error-hint">Make sure the backend API is running on port 8000</p>
            <button onClick={fetchStats} className="retry-btn">Retry</button>
          </div>
        )}

        {!loading && !error && (
          <>
            {activeTab === 'overview' && (
              <div className="overview-grid">
                <StatsPanel stats={stats} apiBaseUrl={API_BASE_URL} />
                <div className="chart-container">
                  <h2>Price History</h2>
                  <GoldChart apiBaseUrl={API_BASE_URL} />
                </div>
              </div>
            )}

            {activeTab === 'charts' && (
              <div className="charts-section">
                <h2>Interactive Price Chart</h2>
                <div className="full-chart-container">
                  <GoldChart apiBaseUrl={API_BASE_URL} showForecast={true} />
                </div>
              </div>
            )}

            {activeTab === 'analysis' && (
              <div className="analysis-section">
                <h2>Statistical Analysis</h2>
                <StaticPlots apiBaseUrl={API_BASE_URL} />
              </div>
            )}
          </>
        )}
      </main>

      <footer className="footer">
        <p>Gold Intelligence Platform • Data from 1258 to Present</p>
        <p className="footer-tech">Built with React, FastAPI, scikit-learn & Chart.js</p>
      </footer>
    </div>
  )
}

export default App
