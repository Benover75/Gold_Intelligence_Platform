import { useState, useEffect } from 'react'
import {
    Chart as ChartJS,
    CategoryScale,
    LinearScale,
    PointElement,
    LineElement,
    Title,
    Tooltip,
    Legend,
    Filler
} from 'chart.js'
import { Line } from 'react-chartjs-2'

ChartJS.register(
    CategoryScale,
    LinearScale,
    PointElement,
    LineElement,
    Title,
    Tooltip,
    Legend,
    Filler
)

function GoldChart({ apiBaseUrl, showForecast = false }) {
    const [chartData, setChartData] = useState(null)
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState(null)
    const [timeRange, setTimeRange] = useState('all')

    useEffect(() => {
        fetchChartData()
    }, [])

    const fetchChartData = async () => {
        try {
            setLoading(true)
            const response = await fetch(`${apiBaseUrl}/gold?limit=1000`)
            if (!response.ok) throw new Error('Failed to fetch data')
            const data = await response.json()

            let forecastData = []
            if (showForecast) {
                try {
                    const forecastResponse = await fetch(`${apiBaseUrl}/forecast`)
                    if (forecastResponse.ok) {
                        const forecast = await forecastResponse.json()
                        forecastData = forecast.forecast || []
                    }
                } catch (e) {
                    console.log('No forecast data available')
                }
            }

            processChartData(data.data, forecastData)
            setLoading(false)
        } catch (err) {
            setError(err.message)
            setLoading(false)
        }
    }

    const filterDataByRange = (data, range) => {
        if (range === 'all') return data

        const now = new Date()
        let cutoffDate

        switch (range) {
            case '1y':
                cutoffDate = new Date(now.setFullYear(now.getFullYear() - 1))
                break
            case '5y':
                cutoffDate = new Date(now.setFullYear(now.getFullYear() - 5))
                break
            case '10y':
                cutoffDate = new Date(now.setFullYear(now.getFullYear() - 10))
                break
            case '50y':
                cutoffDate = new Date(now.setFullYear(now.getFullYear() - 50))
                break
            default:
                return data
        }

        return data.filter(d => new Date(d.date) >= cutoffDate)
    }

    const processChartData = (data, forecastData = []) => {
        const filteredData = filterDataByRange(data, timeRange)

        let sampledData = filteredData
        if (filteredData.length > 500) {
            const step = Math.ceil(filteredData.length / 500)
            sampledData = filteredData.filter((_, i) => i % step === 0)
        }

        const labels = sampledData.map(d => {
            const date = new Date(d.date)
            return date.toLocaleDateString('en-US', { year: 'numeric', month: 'short' })
        })

        const prices = sampledData.map(d => d.price)
        const predictions = sampledData.map(d => d.predicted || null)

        const datasets = [
            {
                label: 'Gold Price (USD/oz)',
                data: prices,
                borderColor: '#FFD700',
                backgroundColor: (context) => {
                    const ctx = context.chart.ctx;
                    const gradient = ctx.createLinearGradient(0, 0, 0, 400);
                    gradient.addColorStop(0, 'rgba(255, 215, 0, 0.25)');
                    gradient.addColorStop(0.5, 'rgba(255, 215, 0, 0.08)');
                    gradient.addColorStop(1, 'rgba(255, 215, 0, 0)');
                    return gradient;
                },
                borderWidth: 2.5,
                pointRadius: 0,
                pointHoverRadius: 6,
                pointHoverBackgroundColor: '#FFD700',
                pointHoverBorderColor: '#0A0A0F',
                pointHoverBorderWidth: 3,
                tension: 0.4,
                fill: true,
            }
        ]

        if (predictions.some(p => p !== null)) {
            datasets.push({
                label: 'Model Prediction',
                data: predictions,
                borderColor: '#8B5CF6',
                borderWidth: 2,
                pointRadius: 0,
                borderDash: [6, 4],
                tension: 0.4,
                fill: false,
            })
        }

        if (showForecast && forecastData.length > 0) {
            const forecastLabels = forecastData.slice(0, 100).map(d => {
                const date = new Date(d.date)
                return date.toLocaleDateString('en-US', { year: 'numeric', month: 'short' })
            })
            const forecastPrices = forecastData.slice(0, 100).map(d => d.predicted_price)

            const paddedForecast = [...Array(prices.length - 1).fill(null), prices[prices.length - 1], ...forecastPrices]

            datasets.push({
                label: 'Forecast',
                data: paddedForecast.slice(0, labels.length + forecastLabels.length),
                borderColor: '#10B981',
                borderWidth: 2.5,
                pointRadius: 0,
                borderDash: [4, 4],
                tension: 0.4,
                fill: false,
            })

            labels.push(...forecastLabels)
        }

        setChartData({
            labels,
            datasets
        })
    }

    useEffect(() => {
        if (chartData) {
            fetchChartData()
        }
    }, [timeRange])

    const options = {
        responsive: true,
        maintainAspectRatio: false,
        interaction: {
            mode: 'index',
            intersect: false,
        },
        plugins: {
            legend: {
                display: true,
                position: 'top',
                align: 'end',
                labels: {
                    color: '#9CA3AF',
                    font: {
                        family: "'Inter', sans-serif",
                        size: 12,
                        weight: 500
                    },
                    usePointStyle: true,
                    pointStyle: 'circle',
                    padding: 20,
                    boxWidth: 8,
                    boxHeight: 8,
                }
            },
            tooltip: {
                backgroundColor: 'rgba(10, 10, 15, 0.95)',
                titleColor: '#FFD700',
                titleFont: {
                    family: "'Outfit', sans-serif",
                    size: 14,
                    weight: 600
                },
                bodyColor: '#ffffff',
                bodyFont: {
                    family: "'Inter', sans-serif",
                    size: 13
                },
                borderColor: 'rgba(255, 215, 0, 0.3)',
                borderWidth: 1,
                cornerRadius: 12,
                padding: 14,
                displayColors: true,
                boxWidth: 8,
                boxHeight: 8,
                usePointStyle: true,
                callbacks: {
                    label: function (context) {
                        if (context.parsed.y !== null) {
                            return ` ${context.dataset.label}: $${context.parsed.y.toLocaleString()}`
                        }
                        return ''
                    }
                }
            }
        },
        scales: {
            x: {
                ticks: {
                    color: '#6B7280',
                    font: {
                        size: 11,
                        family: "'Inter', sans-serif"
                    },
                    maxRotation: 0,
                    maxTicksLimit: 8,
                    padding: 8
                },
                grid: {
                    color: 'rgba(255, 255, 255, 0.03)',
                    drawBorder: false,
                },
                border: {
                    display: false
                }
            },
            y: {
                position: 'right',
                ticks: {
                    color: '#6B7280',
                    font: {
                        size: 11,
                        family: "'Inter', sans-serif"
                    },
                    padding: 12,
                    callback: function (value) {
                        return '$' + value.toLocaleString()
                    }
                },
                grid: {
                    color: 'rgba(255, 255, 255, 0.03)',
                    drawBorder: false,
                },
                border: {
                    display: false
                }
            }
        }
    }

    if (loading) {
        return (
            <div className="chart-loading">
                <div className="loading-spinner"></div>
                <p>Loading chart data...</p>
            </div>
        )
    }

    if (error) {
        return (
            <div className="chart-error">
                <p>Error loading chart: {error}</p>
            </div>
        )
    }

    return (
        <div className="gold-chart">
            <div className="time-range-selector">
                {['1y', '5y', '10y', '50y', 'all'].map(range => (
                    <button
                        key={range}
                        className={`range-btn ${timeRange === range ? 'active' : ''}`}
                        onClick={() => setTimeRange(range)}
                    >
                        {range === 'all' ? 'ALL' : range.toUpperCase()}
                    </button>
                ))}
            </div>
            <div style={{ height: showForecast ? '480px' : '380px' }}>
                {chartData && <Line data={chartData} options={options} />}
            </div>
            <style>{`
        .gold-chart {
          width: 100%;
        }
        .time-range-selector {
          display: flex;
          gap: 0.5rem;
          margin-bottom: 1.5rem;
        }
        .range-btn {
          padding: 0.625rem 1.25rem;
          border: 1px solid rgba(255, 255, 255, 0.08);
          background: rgba(255, 255, 255, 0.02);
          color: #9CA3AF;
          border-radius: 10px;
          cursor: pointer;
          transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
          font-size: 0.8rem;
          font-weight: 600;
          font-family: 'Inter', sans-serif;
          letter-spacing: 0.02em;
        }
        .range-btn:hover {
          border-color: rgba(255, 215, 0, 0.3);
          color: #FFD700;
          background: rgba(255, 215, 0, 0.05);
        }
        .range-btn.active {
          background: linear-gradient(135deg, #FFD700, #FFA500);
          color: #0A0A0F;
          border-color: transparent;
          box-shadow: 0 4px 15px rgba(255, 215, 0, 0.25);
        }
        .chart-loading, .chart-error {
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          min-height: 350px;
          color: #9CA3AF;
        }
      `}</style>
        </div>
    )
}

export default GoldChart
