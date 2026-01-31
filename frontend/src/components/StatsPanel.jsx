import { useState, useEffect } from 'react'

function StatsPanel({ stats, apiBaseUrl }) {
    const [latestData, setLatestData] = useState(null)

    useEffect(() => {
        fetchLatest()
    }, [])

    const fetchLatest = async () => {
        try {
            const response = await fetch(`${apiBaseUrl}/latest`)
            if (response.ok) {
                const data = await response.json()
                setLatestData(data)
            }
        } catch (err) {
            console.log('Could not fetch latest price:', err)
        }
    }

    const formatPrice = (price) => {
        if (price === null || price === undefined) return '—'
        return '$' + price.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })
    }

    const formatPercent = (percent) => {
        if (percent === null || percent === undefined) return '—'
        const sign = percent >= 0 ? '+' : ''
        return sign + percent.toFixed(2) + '%'
    }

    const formatNumber = (num) => {
        if (num === null || num === undefined) return '—'
        return num.toLocaleString()
    }

    const priceStats = stats?.price || stats?.kpis?.price || {}
    const returns = stats?.returns || stats?.kpis?.returns || {}
    const trend = stats?.trend || stats?.kpis?.trend || {}

    const currentPrice = latestData?.price || priceStats.current
    const priceChange = latestData?.change
    const priceChangePercent = latestData?.change_percent

    return (
        <div className="stats-panel">
            <div className="panel-header">
                <h2>📊 Market Overview</h2>
                <span className="live-indicator">
                    <span className="pulse"></span>
                    LIVE
                </span>
            </div>

            <div className="current-price">
                <div className="price-label">Gold Spot Price</div>
                <div className="price-value">{formatPrice(currentPrice)}</div>
                <div className="price-sublabel">per troy ounce</div>
                {(priceChange !== undefined || trend.change) && (
                    <div className={`price-change ${(priceChange || trend.change) >= 0 ? 'up' : 'down'}`}>
                        <span className="change-icon">
                            {(priceChange || trend.change) >= 0 ? '↑' : '↓'}
                        </span>
                        <span className="change-value">{formatPrice(Math.abs(priceChange || trend.change))}</span>
                        <span className="change-percent">({formatPercent(priceChangePercent || trend.percent)})</span>
                    </div>
                )}
            </div>

            <div className="stats-section">
                <h3>Price Range</h3>
                <div className="stats-grid">
                    <div className="stat-card highlight">
                        <div className="stat-icon">🏆</div>
                        <div className="stat-content">
                            <div className="stat-label">All-Time High</div>
                            <div className="stat-value gold">{formatPrice(priceStats.all_time_high)}</div>
                        </div>
                    </div>

                    <div className="stat-card">
                        <div className="stat-icon">📉</div>
                        <div className="stat-content">
                            <div className="stat-label">All-Time Low</div>
                            <div className="stat-value">{formatPrice(priceStats.all_time_low)}</div>
                        </div>
                    </div>

                    <div className="stat-card">
                        <div className="stat-icon">📊</div>
                        <div className="stat-content">
                            <div className="stat-label">Average</div>
                            <div className="stat-value">{formatPrice(priceStats.average)}</div>
                        </div>
                    </div>

                    <div className="stat-card">
                        <div className="stat-icon">⚖️</div>
                        <div className="stat-content">
                            <div className="stat-label">Median</div>
                            <div className="stat-value">{formatPrice(priceStats.median)}</div>
                        </div>
                    </div>
                </div>
            </div>

            {(returns['1_year'] !== undefined || returns['5_year'] !== undefined) && (
                <div className="stats-section">
                    <h3>Historical Returns</h3>
                    <div className="returns-grid">
                        {returns['1_year'] !== undefined && (
                            <div className={`return-item ${returns['1_year'] >= 0 ? 'positive' : 'negative'}`}>
                                <span className="return-period">1Y</span>
                                <span className="return-value">{formatPercent(returns['1_year'])}</span>
                            </div>
                        )}
                        {returns['5_year'] !== undefined && (
                            <div className={`return-item ${returns['5_year'] >= 0 ? 'positive' : 'negative'}`}>
                                <span className="return-period">5Y</span>
                                <span className="return-value">{formatPercent(returns['5_year'])}</span>
                            </div>
                        )}
                        {returns['10_year'] !== undefined && (
                            <div className={`return-item ${returns['10_year'] >= 0 ? 'positive' : 'negative'}`}>
                                <span className="return-period">10Y</span>
                                <span className="return-value">{formatPercent(returns['10_year'])}</span>
                            </div>
                        )}
                        {returns['all_time'] !== undefined && (
                            <div className={`return-item ${returns['all_time'] >= 0 ? 'positive' : 'negative'}`}>
                                <span className="return-period">ALL</span>
                                <span className="return-value">{formatPercent(returns['all_time'])}</span>
                            </div>
                        )}
                    </div>
                </div>
            )}

            <div className="data-info">
                <div className="info-item">
                    <span className="info-icon">📅</span>
                    <span className="info-text">
                        {stats?.date_range?.start?.split('T')[0] || '—'} → {stats?.date_range?.end?.split('T')[0] || '—'}
                    </span>
                </div>
                <div className="info-item">
                    <span className="info-icon">📈</span>
                    <span className="info-text">{formatNumber(stats?.total_records)} data points</span>
                </div>
            </div>

            <style>{`
                .panel-header {
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                    margin-bottom: 1.5rem;
                }
                .panel-header h2 {
                    margin: 0;
                }
                .live-indicator {
                    display: flex;
                    align-items: center;
                    gap: 0.5rem;
                    font-size: 0.7rem;
                    font-weight: 700;
                    letter-spacing: 0.1em;
                    color: #10B981;
                    background: rgba(16, 185, 129, 0.1);
                    padding: 0.4rem 0.75rem;
                    border-radius: 20px;
                    border: 1px solid rgba(16, 185, 129, 0.2);
                }
                .pulse {
                    width: 6px;
                    height: 6px;
                    background: #10B981;
                    border-radius: 50%;
                    animation: pulse-live 2s infinite;
                }
                @keyframes pulse-live {
                    0%, 100% { opacity: 1; transform: scale(1); }
                    50% { opacity: 0.5; transform: scale(1.2); }
                }
                .price-sublabel {
                    font-size: 0.75rem;
                    color: #6B7280;
                    margin-top: 0.25rem;
                    text-transform: uppercase;
                    letter-spacing: 0.1em;
                }
                .price-change {
                    display: inline-flex;
                    align-items: center;
                    gap: 0.5rem;
                }
                .change-icon {
                    font-size: 1rem;
                }
                .change-value {
                    font-weight: 600;
                }
                .change-percent {
                    font-weight: 500;
                    opacity: 0.8;
                }
                .stats-section {
                    margin-top: 1.5rem;
                }
                .stats-section h3 {
                    font-size: 0.75rem;
                    font-weight: 600;
                    color: #6B7280;
                    text-transform: uppercase;
                    letter-spacing: 0.08em;
                    margin-bottom: 0.75rem;
                }
                .stat-card {
                    display: flex;
                    align-items: center;
                    gap: 0.75rem;
                    padding: 0.875rem;
                }
                .stat-card.highlight {
                    background: linear-gradient(135deg, rgba(255, 215, 0, 0.08), rgba(255, 165, 0, 0.04));
                    border-color: rgba(255, 215, 0, 0.15);
                }
                .stat-icon {
                    font-size: 1.25rem;
                    opacity: 0.8;
                }
                .stat-content {
                    flex: 1;
                }
                .stat-value.gold {
                    color: #FFD700;
                }
                .returns-grid {
                    display: grid;
                    grid-template-columns: repeat(4, 1fr);
                    gap: 0.5rem;
                }
                .return-item {
                    display: flex;
                    flex-direction: column;
                    align-items: center;
                    padding: 0.875rem 0.5rem;
                    background: rgba(255, 255, 255, 0.02);
                    border: 1px solid rgba(255, 255, 255, 0.06);
                    border-radius: 10px;
                    transition: all 0.2s ease;
                }
                .return-item:hover {
                    background: rgba(255, 255, 255, 0.04);
                }
                .return-period {
                    font-size: 0.7rem;
                    font-weight: 600;
                    color: #6B7280;
                    margin-bottom: 0.25rem;
                    letter-spacing: 0.05em;
                }
                .return-value {
                    font-family: 'Outfit', sans-serif;
                    font-size: 0.95rem;
                    font-weight: 700;
                }
                .return-item.positive .return-value {
                    color: #10B981;
                }
                .return-item.negative .return-value {
                    color: #EF4444;
                }
                .data-info {
                    margin-top: 1.5rem;
                    padding-top: 1rem;
                    border-top: 1px solid rgba(255, 255, 255, 0.06);
                    display: flex;
                    flex-direction: column;
                    gap: 0.5rem;
                }
                .info-item {
                    display: flex;
                    align-items: center;
                    gap: 0.5rem;
                    font-size: 0.8rem;
                    color: #6B7280;
                }
                .info-icon {
                    font-size: 0.9rem;
                    opacity: 0.7;
                }
            `}</style>
        </div>
    )
}

export default StatsPanel
