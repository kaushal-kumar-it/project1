import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './App.css';
import KPICards from './components/KPICards.jsx';
import SalesByTherapeuticArea from './components/SalesByTherapeuticArea.jsx';
import TopDrugs from './components/TopDrugs.jsx';
import QualityScoreChart from './components/QualityScoreChart.jsx';
import QuarantineTable from './components/QuarantineTable.jsx';

// Use window.location.hostname to automatically use the same host as the frontend
const API_URL = `http://${window.location.hostname}:5000`;

function App() {
  const [salesSummary, setSalesSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchSalesSummary();
  }, []);

  const fetchSalesSummary = async () => {
    try {
      console.log('Fetching from:', `${API_URL}/api/marts/sales_summary`);
      const response = await axios.get(`${API_URL}/api/marts/sales_summary`);
      console.log('Received data:', response.data);
      setSalesSummary(response.data);
      setLoading(false);
    } catch (err) {
      console.error('Error fetching sales summary:', err);
      const errorMsg = err.response 
        ? `API Error: ${err.response.status} - ${err.response.statusText}`
        : err.message || 'Failed to load data. Make sure the API server is running and the pipeline has been executed.';
      setError(errorMsg);
      setLoading(false);
    }
  };

  return (
    <div className="App">
      <header className="header">
        <h1>🏥 PharmaFlow Analytics</h1>
        <p>End-to-End Pharma Commercial Analytics Pipeline Dashboard</p>
        <p style={{fontSize: '0.9em', opacity: 0.8}}>API URL: {API_URL}</p>
      </header>

      <div className="dashboard">
        {loading && (
          <div className="loading">
            <p>Loading dashboard data...</p>
            <p style={{fontSize: '0.9em'}}>Fetching from: {API_URL}/api/marts/sales_summary</p>
          </div>
        )}
        
        {error && (
          <div className="error">
            <h3>⚠️ Error Loading Data</h3>
            <p>{error}</p>
            <p style={{marginTop: '1rem', fontSize: '0.9em'}}>
              <strong>Troubleshooting:</strong><br/>
              1. Check if API is running: <code>docker ps</code><br/>
              2. Test API directly: <code>curl http://localhost:5000/api/marts/sales_summary</code><br/>
              3. Check browser console for errors (F12)<br/>
            </p>
            <button 
              onClick={fetchSalesSummary}
              style={{
                marginTop: '1rem',
                padding: '0.5rem 1rem',
                backgroundColor: '#667eea',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: 'pointer'
              }}
            >
              Retry
            </button>
          </div>
        )}
        
        {!loading && !error && salesSummary && (
          <>
            <div style={{
              background: '#d1fae5',
              padding: '1rem',
              borderRadius: '8px',
              marginBottom: '2rem',
              color: '#065f46'
            }}>
              Successfully connected to API
            </div>
            
            <KPICards summary={salesSummary} />
            
            <div className="chart-section">
              <h2>Sales by Therapeutic Area (Monthly Trends)</h2>
              <SalesByTherapeuticArea apiUrl={API_URL} />
            </div>
            
            <div className="chart-section">
              <h2>🏆 Top Drugs by Sales Volume</h2>
              <TopDrugs apiUrl={API_URL} />
            </div>
            
            <div className="chart-section">
              <h2>Data Quality Score Over Time</h2>
              <QualityScoreChart apiUrl={API_URL} />
            </div>
            
            <div className="chart-section">
              <h2>⚠️ Quarantined Data</h2>
              <QuarantineTable apiUrl={API_URL} />
            </div>
          </>
        )}
      </div>
    </div>
  );
}

export default App;
