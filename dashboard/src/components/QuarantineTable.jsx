import React, { useState, useEffect } from 'react';
import axios from 'axios';

function QuarantineTable({ apiUrl }) {
  const [data, setData] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const response = await axios.get(`${apiUrl}/api/quality/quarantined_rows`);
      setData(response.data);
      setLoading(false);
    } catch (err) {
      console.error('Error fetching quarantined rows:', err);
      setLoading(false);
    }
  };

  if (loading) return <div className="loading">Loading quarantine data...</div>;

  if (data.length === 0) {
    return (
      <div style={{ padding: '2rem', textAlign: 'center', color: '#64748b' }}>
        <p>✓ No quarantined data found.</p>
        <p style={{ fontSize: '0.9rem', marginTop: '0.5rem' }}>
          All rows passed quality validation!
        </p>
      </div>
    );
  }

  const formatTimestamp = (timestamp) => {
    const year = timestamp.substring(0, 4);
    const month = timestamp.substring(4, 6);
    const day = timestamp.substring(6, 8);
    const hour = timestamp.substring(9, 11);
    const minute = timestamp.substring(11, 13);
    const second = timestamp.substring(13, 15);
    return `${year}-${month}-${day} ${hour}:${minute}:${second}`;
  };

  const formatSize = (bytes) => {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
  };

  return (
    <div className="table-container">
      <p style={{ marginBottom: '1rem', color: '#64748b', fontSize: '0.9rem' }}>
        Showing the latest quarantined files. Rejected rows are saved with rejection reasons for audit purposes.
      </p>
      
      <table>
        <thead>
          <tr>
            <th>Table</th>
            <th>Timestamp</th>
            <th>Filename</th>
            <th>File Size</th>
          </tr>
        </thead>
        <tbody>
          {data.map((item, idx) => (
            <tr key={idx}>
              <td style={{ fontWeight: 600 }}>{item.table}</td>
              <td>{formatTimestamp(item.timestamp)}</td>
              <td style={{ fontFamily: 'monospace', fontSize: '0.85rem' }}>{item.filename}</td>
              <td>{formatSize(item.size)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default QuarantineTable;
