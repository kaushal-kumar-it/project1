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
  ResponsiveContainer
} from 'recharts';

function SalesByTherapeuticArea({ apiUrl }) {
  const [data, setData] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedArea, setSelectedArea] = useState('all');
  const [therapeuticAreas, setTherapeuticAreas] = useState([]);

  useEffect(() => {
    fetchData();
    fetchTherapeuticAreas();
  }, [selectedArea]);

  const fetchTherapeuticAreas = async () => {
    try {
      const response = await axios.get(`${apiUrl}/api/reference/therapeutic_areas`);
      setTherapeuticAreas(response.data);
    } catch (err) {
      console.error('Error fetching therapeutic areas:', err);
    }
  };

  const fetchData = async () => {
    try {
      const url = selectedArea === 'all' 
        ? `${apiUrl}/api/marts/sales_by_therapeutic_area?limit=500`
        : `${apiUrl}/api/marts/sales_by_therapeutic_area?therapeutic_area=${selectedArea}&limit=500`;
      
      const response = await axios.get(url);
      
      // Group by month for line chart
      const groupedData = {};
      response.data.forEach(item => {
        const month = item.year_month;
        if (!groupedData[month]) {
          groupedData[month] = { month };
        }
        groupedData[month][item.therapeutic_area] = item.total_quantity;
      });
      
      const chartData = Object.values(groupedData).sort((a, b) => 
        a.month.localeCompare(b.month)
      );
      
      setData(chartData);
      setLoading(false);
    } catch (err) {
      console.error('Error fetching sales data:', err);
      setLoading(false);
    }
  };

  if (loading) return <div className="loading">Loading chart...</div>;

  const colors = ['#8884d8', '#82ca9d', '#ffc658', '#ff7c7c', '#a4de6c', '#d084d0', '#8dd1e1', '#ffb347'];

  return (
    <div>
      <div style={{ marginBottom: '1rem' }}>
        <label htmlFor="area-select" style={{ marginRight: '0.5rem', fontWeight: 500 }}>
          Filter by Therapeutic Area:
        </label>
        <select 
          id="area-select"
          value={selectedArea} 
          onChange={(e) => setSelectedArea(e.target.value)}
          style={{ padding: '0.5rem', borderRadius: '6px', border: '1px solid #e2e8f0' }}
        >
          <option value="all">All Areas</option>
          {therapeuticAreas.map(area => (
            <option key={area} value={area}>{area}</option>
          ))}
        </select>
      </div>

      <ResponsiveContainer width="100%" height={400}>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis 
            dataKey="month" 
            angle={-45}
            textAnchor="end"
            height={80}
          />
          <YAxis />
          <Tooltip />
          <Legend />
          {therapeuticAreas.map((area, idx) => (
            <Line 
              key={area}
              type="monotone" 
              dataKey={area} 
              stroke={colors[idx % colors.length]} 
              strokeWidth={2}
              dot={false}
            />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

export default SalesByTherapeuticArea;
