import React, { useState, useEffect } from 'react';
import axios from 'axios';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  Cell
} from 'recharts';

function TopDrugs({ apiUrl }) {
  const [data, setData] = useState([]);
  const [loading, setLoading] = useState(true);
  const [limit, setLimit] = useState(10);

  useEffect(() => {
    fetchData();
  }, [limit]);

  const fetchData = async () => {
    try {
      const response = await axios.get(`${apiUrl}/api/marts/top_drugs?limit=${limit}`);
      setData(response.data);
      setLoading(false);
    } catch (err) {
      console.error('Error fetching top drugs:', err);
      setLoading(false);
    }
  };

  if (loading) return <div className="loading">Loading chart...</div>;

  const colors = ['#8884d8', '#82ca9d', '#ffc658', '#ff7c7c', '#a4de6c', '#d084d0', '#8dd1e1', '#ffb347', '#ff6f61', '#6b5b95'];

  return (
    <div>
      <div style={{ marginBottom: '1rem' }}>
        <label htmlFor="limit-select" style={{ marginRight: '0.5rem', fontWeight: 500 }}>
          Show top:
        </label>
        <select 
          id="limit-select"
          value={limit} 
          onChange={(e) => setLimit(Number(e.target.value))}
          style={{ padding: '0.5rem', borderRadius: '6px', border: '1px solid #e2e8f0' }}
        >
          <option value={5}>5 drugs</option>
          <option value={10}>10 drugs</option>
          <option value={15}>15 drugs</option>
          <option value={20}>20 drugs</option>
        </select>
      </div>

      <ResponsiveContainer width="100%" height={400}>
        <BarChart data={data} layout="horizontal">
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis type="number" />
          <YAxis 
            type="category" 
            dataKey="atc_code" 
            width={80}
          />
          <Tooltip 
            content={({ active, payload }) => {
              if (active && payload && payload.length) {
                const data = payload[0].payload;
                return (
                  <div style={{ 
                    background: 'white', 
                    padding: '1rem', 
                    border: '1px solid #e2e8f0',
                    borderRadius: '8px',
                    boxShadow: '0 2px 8px rgba(0,0,0,0.1)'
                  }}>
                    <p style={{ fontWeight: 'bold', marginBottom: '0.5rem' }}>
                      {data.atc_code}
                    </p>
                    <p style={{ fontSize: '0.9rem', color: '#64748b' }}>
                      {data.therapeutic_area}
                    </p>
                    <p style={{ marginTop: '0.5rem' }}>
                      Total Sales: <strong>{data.total_quantity_sold.toLocaleString()}</strong>
                    </p>
                    <p>Avg Daily: <strong>{Math.round(data.avg_daily_quantity).toLocaleString()}</strong></p>
                    <p>Days Sold: <strong>{data.days_sold}</strong></p>
                    <p style={{ fontSize: '0.85rem', color: '#94a3b8', marginTop: '0.5rem' }}>
                      Rank: #{data.overall_rank}
                    </p>
                  </div>
                );
              }
              return null;
            }}
          />
          <Legend />
          <Bar dataKey="total_quantity_sold" name="Total Quantity Sold">
            {data.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={colors[index % colors.length]} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

export default TopDrugs;
