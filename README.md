# PharmaFlow

A pharmaceutical data analytics pipeline built following production data engineering patterns. Processes multi-source data through an ETL framework with automated quality validation, layered SQL transformations, and interactive visualization dashboards.

## Project Goal

Build an end-to-end data engineering solution that ingests pharmaceutical sales, prescription, and inventory data from multiple sources, validates data quality, transforms it through a layered SQL architecture, and delivers actionable insights through an interactive web dashboard.

## Key Features

- **Multi-Source Data Ingestion**: Handles CSV and JSON formats from various pharmaceutical data sources
- **Data Quality Framework**: Configurable validation rules with automated scoring and quarantine mechanisms
- **Layered SQL Architecture**: Staging → Intermediate → Marts pattern for clean data transformations
- **REST API**: FastAPI exposing analytical endpoints with automatic OpenAPI docs
- **Interactive Dashboard**: React-based visualization with dashboard metrics
- **Automated Testing**: Python unit tests and SQL assertion tests
- **CI/CD Pipeline**: GitHub Actions for automated testing and quality checks
- **Container-Ready**: Docker Compose setup for one-command deployment

## Architecture

```
Raw Data Sources (CSV/JSON)
        ↓
    Ingestion Layer
        ↓
    Quality Validation
        ↓
    PostgreSQL (Staging)
        ↓
    SQL Transformations (Intermediate)
        ↓
    Analytics Tables (Marts)
        ↓
    FastAPI REST API
        ↓
    React Dashboard
```

## Technology Stack

| Layer | Technology |
|-------|------------|
| **Data Processing** | Python 3.11, Pandas |
| **Database** | PostgreSQL 15 |
| **API** | Python, FastAPI, Uvicorn |
| **Frontend** | React 18, Vite, Recharts |
| **Testing** | pytest, SQL assertions |
| **Orchestration** | APScheduler |
| **Deployment** | Docker, Docker Compose |
| **CI/CD** | GitHub Actions |

## Quick Start

### Prerequisites
- Docker and Docker Compose
- Python 3.11+ (for data generation)

### Setup

1. **Clone the repository**
```bash
git clone https://github.com/kaushal-kumar-it/pharmaflow.git
cd pharmaflow
```

2. **Generate sample data**
```bash
python scripts/generate_pharma_data.py
```

3. **Start the stack**
```bash
docker-compose up --build
```

4. **Run the pipeline**
```bash
docker-compose exec pipeline python -m src.pipeline
```

5. **Access the dashboard**
Open http://localhost:3000 in your browser

6. **Explore the API documentation**
FastAPI provides interactive API docs at http://localhost:5000/docs

### API Endpoints

- `GET /api/marts/sales_summary` - Overall sales metrics
- `GET /api/marts/sales_by_therapeutic_area` - Sales by category
- `GET /api/marts/top_drugs` - Top performing drugs
- `GET /api/quality/score_history` - Data quality trends
- `GET /api/quality/quarantined_rows` - Rejected data records

## Data Quality Framework

The pipeline includes a comprehensive data quality validation system:

- **Configurable Rules**: YAML-based validation rules
- **Quality Scoring**: Percentage-based quality metrics (passing rows / total rows)
- **Quarantine System**: Failed records are saved with rejection reasons
- **Historical Tracking**: Quality scores logged over time

Validation rules include:
- Non-null checks
- Duplicate detection
- Range validations
- Date format verification
- Foreign key integrity

## Testing

Run the test suite:

```bash
# Python unit tests
docker-compose exec pipeline pytest tests/ -v

# SQL assertion tests
docker-compose exec pipeline python tests/test_sql_assertions.py
```

## Project Structure

```
pharmaflow/
├── data/
│   ├── raw/              # Source data files
│   └── quarantine/       # Invalid records with reasons
├── src/
│   ├── ingestion/        # Data readers
│   ├── quality/          # Validation framework
│   ├── load/             # Database loaders
│   ├── transform/        # SQL transformations
│   └── pipeline.py       # Main orchestrator
├── sql/
│   ├── staging/          # Stage layer SQL
│   ├── intermediate/     # Intermediate layer SQL
│   └── marts/            # Analytics layer SQL
├── api/                  # FastAPI REST API
├── dashboard/            # React frontend
├── tests/                # Test suite
└── docker-compose.yml    # Container orchestration
```

## Pipeline Stages

1. **Ingestion**: Read raw CSV/JSON files
2. **Quality Validation**: Apply configured rules, calculate quality scores
3. **Loading**: Insert validated data into PostgreSQL staging tables
4. **Transformation**: Execute layered SQL transformations (intermediate → marts)

## Dashboard Features

- **KPI Cards**: Key metrics at a glance
- **Sales Trends**: Line charts showing sales by therapeutic area
- **Drug Rankings**: Bar charts of top performing products
- **Quality Monitoring**: Data quality scores over time
- **Audit Trail**: View quarantined records and rejection reasons

## Configuration

Environment variables can be configured in `.env`:

```bash
# Database
DB_HOST=postgres
DB_PORT=5432
DB_NAME=pharmaflow
DB_USER=pharmaflow_user
DB_PASSWORD=pharmaflow_pass

# Scheduling
ENABLE_SCHEDULER=false
SCHEDULER_CRON=0 2 * * *
```

## Scalability Considerations

This project demonstrates core data engineering patterns suitable for small to medium datasets. Current implementation supports:
- Up to 10M rows per table
- Daily/hourly batch processing
- Single-node PostgreSQL deployment

For production deployment at scale, consider:
- PostgreSQL read replicas and connection pooling (PgBouncer)
- Cloud storage (S3, GCS) for data lakes
- Production orchestration (Airflow, Prefect)
- Caching layer (Redis)
- Authentication and authorization
- Monitoring and alerting systems
- Load balancing and horizontal scaling

## Contributing

This is a portfolio project demonstrating data engineering best practices. Feel free to fork and adapt for your own use cases.

## License

MIT License - See LICENSE file for details

## Author

Built as a demonstration of modern data engineering practices and technologies.

---

**Note**: Sample data includes synthetic pharmaceutical records for demonstration purposes. Real data sources require appropriate licensing and privacy compliance.
