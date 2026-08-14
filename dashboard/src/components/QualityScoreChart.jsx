import React, { useState, useEffect } from 'react';
import axios from 'axios';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  ReferenceLine
} from 'recharts';

function QualityScoreChart({ apiUrl }) {
  const [data, setData] = useState([]);
  const [loading, setLoading] = useState(true);
  const [latestScore, setLatestScore] = useState(null);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const response = await axios.get(`${apiUrl}/api/quality/score_history`);
      
      const chartData = response.data.map(entry => ({
        timestamp: new Date(entry.timestamp).toLocaleString('en-US', {
          month: 'short',
          day: 'numeric',
          hour: '2-digit',
          minute: '2-digit'
        }),
        score: entry.quality_score
      }));
      
      setData(chartData);
      if (chartData.length > 0) {
        setLatestScore(chartData[chartData.length - 1].score);
      }
      setLoading(false);
    } catch (err) {
      console.error('Error fetching quality score history:', err);
      setLoading(false);
    }
  };

  if (loading) return <div className="loading">Loading quality data...</div>;

  if (data.length === 0) {
    return (
      <div style={{ padding: '2rem', textAlign: 'center', color: '#64748b' }}>
        <p>No quality score history available yet.</p>
        <p style={{ fontSize: '0.9rem', marginTop: '0.5rem' }}>
          Run the pipeline to start tracking quality scores.
        </p>
      </div>
    );
  }

  const getScoreClass = (score) => {
    if (score >= 95) return 'quality-excellent';
    if (score >= 85) return 'quality-good';
    return 'quality-poor';
  };

  return (
    <div>
      {latestScore !== null && (
        <div style={{ marginBottom: '1.5rem', textAlign: 'center' }}>
          <span style={{ fontSize: '0.9rem', color: '#64748b', marginRight: '1rem' }}>
            Latest Quality Score:
          </span>
          <span className={`quality-score ${getScoreClass(latestScore)}`}>
            {latestScore.toFixed(2)}%
          </span>
        </div>
      )}

      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis 
            dataKey="timestamp" 
            angle={-45}
            textAnchor="end"
            height={80}
            interval="preserveStartEnd"
          />
          <YAxis domain={[0, 100]} />
          <Tooltip />
          <Legend />
          <ReferenceLine y={90} stroke="#fbbf24" strokeDasharray="3 3" label="Target: 90%" />
          <Line 
            type="monotone" 
            dataKey="score" 
            stroke="#8884d8" 
            strokeWidth={3}
            name="Quality Score (%)"
            dot={{ r: 4 }}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

export default QualityScoreChart;
