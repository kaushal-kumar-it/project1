import React from 'react';

function KPICards({ summary }) {
  const formatNumber = (num) => {
    if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M';
    if (num >= 1000) return (num / 1000).toFixed(1) + 'K';
    return num;
  };

  const formatDate = (dateString) => {
    if (!dateString) return 'N/A';
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { year: 'numeric', month: 'short' });
  };

  return (
    <div className="kpi-cards">
      <div className="kpi-card">
        <div className="kpi-label">Total Quantity Sold</div>
        <div className="kpi-value">{formatNumber(summary.total_quantity_sold || 0)}</div>
        <div className="kpi-subtitle">Across all therapeutic areas</div>
      </div>
      
      <div className="kpi-card">
        <div className="kpi-label">Therapeutic Areas</div>
        <div className="kpi-value">{summary.therapeutic_areas_count || 0}</div>
        <div className="kpi-subtitle">ATC categories tracked</div>
      </div>
      
      <div className="kpi-card">
        <div className="kpi-label">Data Coverage</div>
        <div className="kpi-value">{summary.months_of_data || 0}</div>
        <div className="kpi-subtitle">Months of historical data</div>
      </div>
      
      <div className="kpi-card">
        <div className="kpi-label">Date Range</div>
        <div className="kpi-value" style={{fontSize: '1.3rem'}}>
          {formatDate(summary.earliest_date)} - {formatDate(summary.latest_date)}
        </div>
        <div className="kpi-subtitle">Period covered</div>
      </div>
    </div>
  );
}

export default KPICards;
