import React, { useState } from 'react'
import axios from 'axios'
import './App.css'

const API_URL = 'http://localhost:8000'

function App() {
  const [jobDescription, setJobDescription] = useState('')
  const [prediction, setPrediction] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [history, setHistory] = useState([])
  const [showHistory, setShowHistory] = useState(false)

  const handlePredict = async (e) => {
    e.preventDefault()
    if (!jobDescription.trim()) {
      setError('Please enter a job description')
      return
    }

    setLoading(true)
    setError(null)
    setPrediction(null)

    try {
      const response = await axios.post(`${API_URL}/predict`, {
        description: jobDescription
      })
      setPrediction(response.data)
      // Refresh history after prediction
      fetchHistory()
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to predict. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const fetchHistory = async () => {
    try {
      const response = await axios.get(`${API_URL}/history?limit=10`)
      setHistory(response.data)
    } catch (err) {
      console.error('Failed to fetch history:', err)
    }
  }

  const getPredictionColor = (pred) => {
    if (pred === 'FAKE') return '#ef4444'
    return '#10b981'
  }

  const getConfidenceColor = (confidence) => {
    if (confidence > 0.7) return '#10b981'
    if (confidence > 0.5) return '#f59e0b'
    return '#ef4444'
  }

  return (
    <div className="app">
      <div className="container">
        <header className="header">
          <h1>🔍 Fake Job Post Predictor</h1>
          <p>Enter a job description to check if it's likely to be fake or real</p>
        </header>

        <div className="main-content">
          <form onSubmit={handlePredict} className="prediction-form">
            <div className="form-group">
              <label htmlFor="jobDescription">Job Description</label>
              <textarea
                id="jobDescription"
                value={jobDescription}
                onChange={(e) => setJobDescription(e.target.value)}
                placeholder="Paste the job description here..."
                rows="10"
                disabled={loading}
              />
            </div>

            <button 
              type="submit" 
              className="predict-button"
              disabled={loading || !jobDescription.trim()}
            >
              {loading ? 'Analyzing...' : 'Predict'}
            </button>
          </form>

          {error && (
            <div className="error-message">
              {error}
            </div>
          )}

          {prediction && (
            <div className="prediction-result">
              <h2>Prediction Result</h2>
              <div className="result-content">
                <div 
                  className="prediction-badge"
                  style={{ backgroundColor: getPredictionColor(prediction.prediction) }}
                >
                  {prediction.prediction}
                </div>
                <div className="confidence-info">
                  <span>Confidence: </span>
                  <span 
                    className="confidence-value"
                    style={{ color: getConfidenceColor(prediction.confidence) }}
                  >
                    {(prediction.confidence * 100).toFixed(2)}%
                  </span>
                </div>
              </div>
            </div>
          )}

          <div className="history-section">
            <button 
              className="history-toggle"
              onClick={() => {
                setShowHistory(!showHistory)
                if (!showHistory) {
                  fetchHistory()
                }
              }}
            >
              {showHistory ? 'Hide' : 'Show'} Prediction History
            </button>

            {showHistory && (
              <div className="history-list">
                {history.length === 0 ? (
                  <p className="no-history">No prediction history yet</p>
                ) : (
                  history.map((item) => (
                    <div key={item.id} className="history-item">
                      <div className="history-header">
                        <span 
                          className="history-badge"
                          style={{ backgroundColor: getPredictionColor(item.prediction) }}
                        >
                          {item.prediction}
                        </span>
                        <span className="history-date">
                          {new Date(item.created_at).toLocaleString()}
                        </span>
                      </div>
                      <p className="history-description">
                        {item.job_description.substring(0, 150)}
                        {item.job_description.length > 150 ? '...' : ''}
                      </p>
                      <div className="history-confidence">
                        Confidence: {(item.confidence * 100).toFixed(2)}%
                      </div>
                    </div>
                  ))
                )}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default App

