import { useState, useEffect } from 'react'

const PLOT_CONFIGS = [
  { name: 'time_series', title: 'Time Series Analysis', icon: '📈', description: 'Historical price trends over time' },
  { name: 'price_distribution', title: 'Price Distribution', icon: '📊', description: 'Statistical distribution of prices' },
  { name: 'rolling_trends', title: 'Rolling Averages', icon: '📉', description: 'Moving averages and trends' },
  { name: 'residuals', title: 'Model Residuals', icon: '🔬', description: 'Prediction accuracy analysis' },
  { name: 'century_heatmap', title: 'Decade Analysis', icon: '🗓️', description: 'Performance by decade' },
  { name: 'yearly_returns', title: 'Annual Returns', icon: '💰', description: 'Year-over-year returns' }
]

function StaticPlots({ apiBaseUrl }) {
  const [availablePlots, setAvailablePlots] = useState([])
  const [loading, setLoading] = useState(true)
  const [selectedPlot, setSelectedPlot] = useState(null)

  useEffect(() => {
    fetchAvailablePlots()
  }, [])

  const fetchAvailablePlots = async () => {
    try {
      const response = await fetch(`${apiBaseUrl}/plots`)
      if (response.ok) {
        const data = await response.json()
        setAvailablePlots(data.available_plots || [])
      }
      setLoading(false)
    } catch (err) {
      console.log('Could not fetch plots list:', err)
      setLoading(false)
    }
  }

  const isPlotAvailable = (plotName) => {
    return availablePlots.some(p => p.name === plotName)
  }

  const getPlotUrl = (plotName) => {
    return `${apiBaseUrl}/plot/${plotName}`
  }

  if (loading) {
    return (
      <div className="plot-loading">
        <div className="loading-spinner"></div>
        <p>Loading analysis plots...</p>
      </div>
    )
  }

  if (availablePlots.length === 0) {
    return (
      <div className="plots-empty">
        <div className="empty-visual">
          <span className="empty-icon">📊</span>
          <div className="empty-rings"></div>
        </div>
        <h3>No Plots Available</h3>
        <p>Run the visualization pipeline to generate analysis plots.</p>
        <code>python backend/visualize_static.py</code>
      </div>
    )
  }

  return (
    <div className="static-plots">
      <div className="plots-grid">
        {PLOT_CONFIGS.map((plot, index) => (
          <div
            key={plot.name}
            className={`plot-card ${isPlotAvailable(plot.name) ? '' : 'unavailable'}`}
            onClick={() => isPlotAvailable(plot.name) && setSelectedPlot(plot)}
            style={{ animationDelay: `${index * 0.05}s` }}
          >
            <div className="plot-header">
              <span className="plot-icon">{plot.icon}</span>
              <div className="plot-info">
                <h3>{plot.title}</h3>
                <p className="plot-description">{plot.description}</p>
              </div>
            </div>
            <div className="plot-preview">
              {isPlotAvailable(plot.name) ? (
                <img
                  src={getPlotUrl(plot.name)}
                  alt={plot.title}
                  loading="lazy"
                  onError={(e) => {
                    e.target.onerror = null
                    e.target.src = 'data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300"><rect fill="%231a1a25" width="400" height="300"/><text x="200" y="150" fill="%236B7280" text-anchor="middle" font-family="sans-serif">Loading...</text></svg>'
                  }}
                />
              ) : (
                <div className="plot-unavailable">
                  <span className="unavailable-icon">🔒</span>
                  <span>Generate plot first</span>
                </div>
              )}
            </div>
            {isPlotAvailable(plot.name) && (
              <div className="plot-action">
                <span>Click to expand</span>
                <span className="expand-icon">↗</span>
              </div>
            )}
          </div>
        ))}
      </div>

      {selectedPlot && (
        <div className="plot-modal" onClick={() => setSelectedPlot(null)}>
          <div className="plot-modal-content" onClick={e => e.stopPropagation()}>
            <div className="modal-header">
              <div className="modal-title">
                <span className="modal-icon">{selectedPlot.icon}</span>
                <div>
                  <h2>{selectedPlot.title}</h2>
                  <p>{selectedPlot.description}</p>
                </div>
              </div>
              <button className="close-btn" onClick={() => setSelectedPlot(null)}>
                <span>✕</span>
              </button>
            </div>
            <div className="modal-body">
              <img
                src={getPlotUrl(selectedPlot.name)}
                alt={selectedPlot.title}
              />
            </div>
          </div>
        </div>
      )}

      <style>{`
                .static-plots {
                    width: 100%;
                }
                .plots-grid {
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(380px, 1fr));
                    gap: 1.25rem;
                }
                .plot-card {
                    background: rgba(26, 26, 37, 0.6);
                    backdrop-filter: blur(10px);
                    border: 1px solid rgba(255, 255, 255, 0.06);
                    border-radius: 16px;
                    overflow: hidden;
                    cursor: pointer;
                    transition: all 0.35s cubic-bezier(0.4, 0, 0.2, 1);
                    animation: fadeInUp 0.5s ease-out both;
                }
                @keyframes fadeInUp {
                    from {
                        opacity: 0;
                        transform: translateY(20px);
                    }
                    to {
                        opacity: 1;
                        transform: translateY(0);
                    }
                }
                .plot-card:hover {
                    transform: translateY(-6px);
                    border-color: rgba(255, 215, 0, 0.25);
                    box-shadow: 
                        0 20px 40px rgba(0, 0, 0, 0.4),
                        0 0 30px rgba(255, 215, 0, 0.08);
                }
                .plot-card.unavailable {
                    opacity: 0.5;
                    cursor: not-allowed;
                }
                .plot-card.unavailable:hover {
                    transform: none;
                    border-color: rgba(255, 255, 255, 0.06);
                    box-shadow: none;
                }
                .plot-header {
                    display: flex;
                    align-items: flex-start;
                    gap: 1rem;
                    padding: 1.25rem;
                    background: linear-gradient(135deg, rgba(255, 215, 0, 0.06), transparent);
                    border-bottom: 1px solid rgba(255, 255, 255, 0.04);
                }
                .plot-icon {
                    font-size: 1.75rem;
                    filter: drop-shadow(0 0 8px rgba(255, 215, 0, 0.3));
                }
                .plot-info h3 {
                    font-family: 'Outfit', sans-serif;
                    font-size: 1rem;
                    font-weight: 600;
                    color: #ffffff;
                    margin-bottom: 0.25rem;
                }
                .plot-description {
                    font-size: 0.8rem;
                    color: #6B7280;
                    line-height: 1.4;
                }
                .plot-preview {
                    position: relative;
                    aspect-ratio: 4/3;
                    overflow: hidden;
                }
                .plot-preview img {
                    width: 100%;
                    height: 100%;
                    object-fit: cover;
                    transition: transform 0.5s ease;
                }
                .plot-card:hover .plot-preview img {
                    transform: scale(1.02);
                }
                .plot-unavailable {
                    display: flex;
                    flex-direction: column;
                    align-items: center;
                    justify-content: center;
                    height: 100%;
                    color: #6B7280;
                    gap: 0.75rem;
                    background: rgba(0, 0, 0, 0.2);
                }
                .unavailable-icon {
                    font-size: 2rem;
                    opacity: 0.5;
                }
                .plot-action {
                    display: flex;
                    align-items: center;
                    justify-content: space-between;
                    padding: 0.875rem 1.25rem;
                    background: rgba(255, 215, 0, 0.05);
                    font-size: 0.8rem;
                    color: #9CA3AF;
                    border-top: 1px solid rgba(255, 255, 255, 0.04);
                }
                .expand-icon {
                    color: #FFD700;
                    font-weight: 600;
                }
                .plots-empty {
                    text-align: center;
                    padding: 4rem 2rem;
                    color: #9CA3AF;
                }
                .empty-visual {
                    position: relative;
                    display: inline-block;
                    margin-bottom: 1.5rem;
                }
                .empty-icon {
                    font-size: 4rem;
                    display: block;
                    position: relative;
                    z-index: 1;
                }
                .plots-empty h3 {
                    font-family: 'Outfit', sans-serif;
                    color: #ffffff;
                    font-size: 1.5rem;
                    margin-bottom: 0.5rem;
                }
                .plots-empty code {
                    display: inline-block;
                    background: rgba(16, 185, 129, 0.1);
                    border: 1px solid rgba(16, 185, 129, 0.2);
                    padding: 0.75rem 1.25rem;
                    border-radius: 10px;
                    margin-top: 1.5rem;
                    font-family: 'JetBrains Mono', monospace;
                    color: #10B981;
                    font-size: 0.9rem;
                }
                .plot-modal {
                    position: fixed;
                    inset: 0;
                    background: rgba(0, 0, 0, 0.9);
                    backdrop-filter: blur(10px);
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    z-index: 1000;
                    padding: 2rem;
                    animation: fadeIn 0.2s ease-out;
                }
                @keyframes fadeIn {
                    from { opacity: 0; }
                    to { opacity: 1; }
                }
                .plot-modal-content {
                    background: #12121A;
                    border: 1px solid rgba(255, 255, 255, 0.1);
                    border-radius: 20px;
                    max-width: 95vw;
                    max-height: 95vh;
                    overflow: hidden;
                    box-shadow: 0 25px 80px rgba(0, 0, 0, 0.7);
                    animation: scaleIn 0.3s ease-out;
                }
                @keyframes scaleIn {
                    from { 
                        opacity: 0;
                        transform: scale(0.95);
                    }
                    to { 
                        opacity: 1;
                        transform: scale(1);
                    }
                }
                .modal-header {
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                    padding: 1.25rem 1.5rem;
                    background: rgba(255, 215, 0, 0.05);
                    border-bottom: 1px solid rgba(255, 255, 255, 0.06);
                }
                .modal-title {
                    display: flex;
                    align-items: center;
                    gap: 1rem;
                }
                .modal-icon {
                    font-size: 1.75rem;
                }
                .modal-title h2 {
                    font-family: 'Outfit', sans-serif;
                    font-size: 1.25rem;
                    font-weight: 600;
                    color: #ffffff;
                    margin-bottom: 0.125rem;
                }
                .modal-title p {
                    font-size: 0.85rem;
                    color: #6B7280;
                }
                .close-btn {
                    width: 40px;
                    height: 40px;
                    border: 1px solid rgba(255, 255, 255, 0.1);
                    background: rgba(255, 255, 255, 0.05);
                    color: #9CA3AF;
                    font-size: 1rem;
                    border-radius: 12px;
                    cursor: pointer;
                    transition: all 0.2s ease;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                }
                .close-btn:hover {
                    background: rgba(239, 68, 68, 0.2);
                    border-color: rgba(239, 68, 68, 0.3);
                    color: #EF4444;
                }
                .modal-body {
                    padding: 1rem;
                    overflow: auto;
                }
                .modal-body img {
                    max-width: 100%;
                    height: auto;
                    display: block;
                    border-radius: 8px;
                }
            `}</style>
    </div>
  )
}

export default StaticPlots
