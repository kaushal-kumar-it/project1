/**
 * PharmaFlow API Server
 * 
 * Express.js REST API that exposes data from PostgreSQL marts layer.
 * Provides endpoints for dashboard visualization and data access.
 */

const express = require('express');
const cors = require('cors');
const { Pool } = require('pg');
require('dotenv').config();

const app = express();
const PORT = process.env.API_PORT || 5000;

// Middleware
app.use(cors());
app.use(express.json());

// PostgreSQL connection pool
const pool = new Pool({
  host: process.env.POSTGRES_HOST || 'localhost',
  port: process.env.POSTGRES_PORT || 5432,
  database: process.env.POSTGRES_DB || 'pharmaflow',
  user: process.env.POSTGRES_USER || 'pharmaflow_user',
  password: process.env.POSTGRES_PASSWORD || 'pharmaflow_pass',
});

// Test database connection
pool.query('SELECT NOW()', (err, res) => {
  if (err) {
    console.error('[ERROR] Database connection failed:', err.message);
  } else {
    console.log('[OK] Database connected:', res.rows[0].now);
  }
});

// ===== HEALTH CHECK =====
app.get('/health', (req, res) => {
  res.json({ status: 'healthy', timestamp: new Date().toISOString() });
});

// ===== SALES SUMMARY =====
app.get('/api/marts/sales_summary', async (req, res) => {
  try {
    const query = `
      SELECT 
        COUNT(DISTINCT therapeutic_area) as therapeutic_areas_count,
        SUM(total_quantity) as total_quantity_sold,
        COUNT(DISTINCT year_month) as months_of_data,
        MIN(month_start_date) as earliest_date,
        MAX(month_start_date) as latest_date
      FROM marts.mart_sales_by_therapeutic_area;
    `;
    
    const result = await pool.query(query);
    res.json(result.rows[0]);
  } catch (error) {
    console.error('Error fetching sales summary:', error);
    res.status(500).json({ error: 'Internal server error' });
  }
});

// ===== SALES BY THERAPEUTIC AREA =====
app.get('/api/marts/sales_by_therapeutic_area', async (req, res) => {
  try {
    const { limit = 100, therapeutic_area } = req.query;
    
    let query = `
      SELECT 
        therapeutic_area,
        year_month,
        month_start_date,
        total_quantity,
        transaction_count,
        avg_daily_quantity,
        cumulative_quantity,
        mom_growth_pct
      FROM marts.mart_sales_by_therapeutic_area
    `;
    
    const params = [];
    if (therapeutic_area) {
      query += ' WHERE therapeutic_area = $1';
      params.push(therapeutic_area);
    }
    
    query += ' ORDER BY year_month DESC';
    
    if (limit) {
      query += ` LIMIT $${params.length + 1}`;
      params.push(parseInt(limit));
    }
    
    const result = await pool.query(query, params);
    res.json(result.rows);
  } catch (error) {
    console.error('Error fetching sales by therapeutic area:', error);
    res.status(500).json({ error: 'Internal server error' });
  }
});

// ===== TOP DRUGS =====
app.get('/api/marts/top_drugs', async (req, res) => {
  try {
    const { limit = 10 } = req.query;
    
    const query = `
      SELECT 
        atc_code,
        therapeutic_area,
        manufacturer,
        total_quantity_sold,
        avg_daily_quantity,
        days_sold,
        overall_rank,
        rank_in_therapeutic_area
      FROM marts.mart_top_drugs_by_revenue
      ORDER BY overall_rank
      LIMIT $1;
    `;
    
    const result = await pool.query(query, [parseInt(limit)]);
    res.json(result.rows);
  } catch (error) {
    console.error('Error fetching top drugs:', error);
    res.status(500).json({ error: 'Internal server error' });
  }
});

// ===== RX VS SALES CORRELATION =====
app.get('/api/marts/rx_vs_sales_correlation', async (req, res) => {
  try {
    const { atc_code, limit = 100 } = req.query;
    
    let query = `
      SELECT 
        atc_code,
        therapeutic_area,
        year_month,
        total_rx,
        total_sales,
        avg_rx_sales_ratio,
        ratio_3month_ma,
        trend
      FROM marts.mart_rx_vs_sales_correlation
    `;
    
    const params = [];
    if (atc_code) {
      query += ' WHERE atc_code = $1';
      params.push(atc_code);
    }
    
    query += ' ORDER BY year_month DESC';
    
    if (limit) {
      query += ` LIMIT $${params.length + 1}`;
      params.push(parseInt(limit));
    }
    
    const result = await pool.query(query, params);
    res.json(result.rows);
  } catch (error) {
    console.error('Error fetching Rx vs sales correlation:', error);
    res.status(500).json({ error: 'Internal server error' });
  }
});

// ===== QUALITY SCORE HISTORY =====
app.get('/api/quality/score_history', async (req, res) => {
  try {
    const fs = require('fs');
    const path = require('path');
    
    const qualityLogPath = path.join(__dirname, '..', 'data', 'quality_scores.json');
    
    if (!fs.existsSync(qualityLogPath)) {
      return res.json([]);
    }
    
    const data = fs.readFileSync(qualityLogPath, 'utf8');
    const qualityLog = JSON.parse(data);
    
    // Return last 50 entries
    res.json(qualityLog.slice(-50));
  } catch (error) {
    console.error('Error fetching quality score history:', error);
    res.status(500).json({ error: 'Internal server error' });
  }
});

// ===== QUARANTINED ROWS =====
app.get('/api/quality/quarantined_rows', async (req, res) => {
  try {
    const fs = require('fs');
    const path = require('path');
    
    const quarantineDir = path.join(__dirname, '..', 'data', 'quarantine');
    
    if (!fs.existsSync(quarantineDir)) {
      return res.json([]);
    }
    
    const files = fs.readdirSync(quarantineDir)
      .filter(f => f.endsWith('.csv'))
      .sort()
      .reverse()
      .slice(0, 5); // Latest 5 files
    
    const quarantinedData = [];
    
    for (const file of files) {
      const filePath = path.join(quarantineDir, file);
      const tableName = file.split('_')[0];
      const timestamp = file.replace(`${tableName}_`, '').replace('.csv', '');
      
      quarantinedData.push({
        table: tableName,
        timestamp,
        filename: file,
        size: fs.statSync(filePath).size
      });
    }
    
    res.json(quarantinedData);
  } catch (error) {
    console.error('Error fetching quarantined rows:', error);
    res.status(500).json({ error: 'Internal server error' });
  }
});

// ===== THERAPEUTIC AREAS LIST =====
app.get('/api/reference/therapeutic_areas', async (req, res) => {
  try {
    const query = `
      SELECT DISTINCT therapeutic_area
      FROM marts.mart_sales_by_therapeutic_area
      ORDER BY therapeutic_area;
    `;
    
    const result = await pool.query(query);
    res.json(result.rows.map(r => r.therapeutic_area));
  } catch (error) {
    console.error('Error fetching therapeutic areas:', error);
    res.status(500).json({ error: 'Internal server error' });
  }
});

// Start server
app.listen(PORT, '0.0.0.0', () => {
  console.log(`\n${'='.repeat(60)}`);
  console.log('  PharmaFlow API Server');
  console.log(`${'='.repeat(60)}`);
  console.log(`  Server running on: http://localhost:${PORT}`);
  console.log(`  Health check: http://localhost:${PORT}/health`);
  console.log(`  Sales summary: http://localhost:${PORT}/api/marts/sales_summary`);
  console.log(`${'='.repeat(60)}\n`);
});

// Graceful shutdown
process.on('SIGTERM', () => {
  console.log('SIGTERM received, closing server...');
  pool.end();
  process.exit(0);
});
