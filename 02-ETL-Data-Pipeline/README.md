# ETL Data Pipeline - Customer Order Processing

## Overview
Production-ready ETL (Extract, Transform, Load) pipeline for processing customer orders from multiple data sources. This project demonstrates data engineering best practices including data validation, error handling, logging, and automated scheduling.

## Business Problem
E-commerce companies receive order data from multiple sources (APIs, databases, CSV files) that need to be consolidated, cleaned, and loaded into a central data warehouse for analysis. This pipeline:
- **Extracts** data from multiple sources (APIs, databases, flat files)
- **Transforms** raw data with validation and business logic
- **Loads** clean data into a structured database
- **Monitors** pipeline health with logging and error tracking

## Features
- **Multi-Source Extraction**: API endpoints, CSV files, JSON data, SQL databases
- **Data Validation**: Schema validation, data quality checks, business rule enforcement
- **Error Handling**: Comprehensive error logging, retry logic, data quality reports
- **Incremental Loading**: Process only new/changed records for efficiency
- **Automated Scheduling**: Configurable schedule for pipeline execution
- **Monitoring**: Detailed logging, execution metrics, data quality dashboards

## Tech Stack
- **Python 3.8+**: Core programming language
- **Pandas**: Data transformation and manipulation
- **SQLAlchemy**: Database ORM and connectivity
- **SQLite**: Target database (easily swappable with PostgreSQL/MySQL)
- **Requests**: API data extraction
- **JSON/CSV**: File format handling
- **Logging**: Python logging module for monitoring

## Project Structure
```
02-ETL-Data-Pipeline/
├── data/
│   ├── raw/              # Raw extracted data
│   ├── staging/          # Intermediate transformed data
│   └── archive/          # Historical data backups
├── src/
│   ├── extract.py        # Data extraction from sources
│   ├── transform.py      # Data transformation logic
│   ├── load.py          # Loading data to database
│   ├── pipeline.py       # Main pipeline orchestrator
│   └── validators.py     # Data validation rules
├── config/
│   ├── config.yaml       # Pipeline configuration
│   └── schema.json       # Data schema definitions
├── logs/                 # Execution logs
├── outputs/              # Data quality reports
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Steps
1. Clone the repository
```bash
git clone https://github.com/VennelaCodes/Projects.git
cd Projects/02-ETL-Data-Pipeline
```

2. Install dependencies
```bash
pip install -r requirements.txt
```

3. Configure pipeline settings
```bash
# Edit config/config.yaml with your data sources
```

4. Run the pipeline
```bash
python src/pipeline.py
```

## Usage

### Running the Full Pipeline
```bash
python src/pipeline.py
```

### Running Individual Stages
```bash
# Extract only
python src/extract.py

# Transform only
python src/transform.py --input data/raw/orders.csv

# Load only
python src/load.py --input data/staging/orders_cleaned.csv
```

### Scheduling Automated Runs
```bash
# Using cron (Linux/Mac)
# Add to crontab: 0 2 * * * cd /path/to/project && python src/pipeline.py

# Or use the built-in scheduler
python src/scheduler.py --interval daily --time "02:00"
```

## Pipeline Stages

### 1. Extract
Pulls data from multiple sources:
- **REST APIs**: Customer order endpoints
- **CSV Files**: Bulk order uploads
- **JSON Files**: Third-party integrations
- **Databases**: Legacy system data

**Example:**
```python
from extract import DataExtractor

extractor = DataExtractor()
# Extract from API
api_data = extractor.extract_from_api("https://api.example.com/orders")
# Extract from CSV
csv_data = extractor.extract_from_csv("data/raw/orders.csv")
```

### 2. Transform
Cleans and transforms raw data:
- **Data Cleaning**: Handle nulls, duplicates, invalid formats
- **Standardization**: Normalize dates, currencies, addresses
- **Enrichment**: Add calculated fields, lookups, categorization
- **Validation**: Schema checks, business rule validation

**Example:**
```python
from transform import DataTransformer

transformer = DataTransformer()
clean_data = transformer.transform(raw_data)
```

### 3. Load
Loads transformed data to target database:
- **Incremental Loading**: Insert only new records
- **Upsert Operations**: Update existing, insert new
- **Data Warehousing**: Star schema, fact/dimension tables
- **Indexing**: Optimize for query performance

**Example:**
```python
from load import DataLoader

loader = DataLoader(db_connection="sqlite:///orders.db")
loader.load_to_database(clean_data, table="orders")
```

## Data Schema

### Source Data (Raw)
| Column | Type | Description |
|--------|------|-------------|
| order_id | STRING | Order identifier |
| order_date | STRING | Order date (various formats) |
| customer_name | STRING | Customer full name |
| customer_email | STRING | Email address |
| product_sku | STRING | Product SKU |
| quantity | STRING/INT | Quantity ordered |
| unit_price | STRING/FLOAT | Price per unit |
| shipping_address | STRING | Full address |
| status | STRING | Order status |

### Target Data (Cleaned)
| Column | Type | Description |
|--------|------|-------------|
| order_id | INTEGER | Unique order ID |
| order_date | DATE | Standardized date (YYYY-MM-DD) |
| customer_id | INTEGER | Customer FK |
| product_id | INTEGER | Product FK |
| quantity | INTEGER | Units ordered |
| unit_price | DECIMAL(10,2) | Price per unit |
| total_amount | DECIMAL(10,2) | Total order value |
| status | VARCHAR(20) | Standardized status |
| created_at | TIMESTAMP | Record creation time |
| updated_at | TIMESTAMP | Last update time |

## Validation Rules

1. **Schema Validation**
   - Required fields present
   - Data types correct
   - Valid value ranges

2. **Business Rules**
   - Order date not in future
   - Quantity > 0
   - Price > 0
   - Valid email format
   - Status in approved list

3. **Data Quality Checks**
   - Duplicate detection
   - Referential integrity
   - Completeness metrics
   - Consistency checks

## Logging & Monitoring

### Log Files
- `logs/pipeline_YYYYMMDD.log`: Daily pipeline execution logs
- `logs/errors_YYYYMMDD.log`: Error-only log for quick review
- `logs/data_quality_YYYYMMDD.json`: Data quality metrics

### Monitoring Metrics
- Records processed
- Success/failure rates
- Processing duration
- Data quality scores
- Error categories

## Error Handling

Pipeline includes comprehensive error handling:

1. **Connection Errors**: Retry with exponential backoff
2. **Data Errors**: Log and continue, report in quality summary
3. **Schema Errors**: Fail fast with detailed error message
4. **System Errors**: Graceful shutdown with state preservation

## Performance Optimization

- **Chunked Processing**: Process large files in batches
- **Parallel Processing**: Multi-threaded extraction
- **Incremental Loading**: Load only new/changed data
- **Database Indexing**: Optimize queries
- **Caching**: Cache reference data lookups

## Testing

```bash
# Run unit tests
python -m pytest tests/

# Run with coverage
pytest --cov=src tests/
```

## Future Enhancements
- [ ] Support for cloud data sources (S3, Azure Blob, BigQuery)
- [ ] Real-time streaming with Apache Kafka
- [ ] Data lineage tracking
- [ ] Advanced data quality profiling
- [ ] Integration with Airflow for orchestration
- [ ] Containerization with Docker
- [ ] CI/CD pipeline for automated deployments

## Skills Demonstrated
- **Data Engineering**: ETL pipelines, data warehousing, schema design
- **Data Quality**: Validation, cleansing, quality metrics
- **Database Management**: SQL, indexing, optimization
- **Error Handling**: Logging, monitoring, exception handling
- **Automation**: Scheduling, batch processing
- **Software Engineering**: Modular design, testing, documentation

## Sample Output

```
============================================
ETL Pipeline Execution Report
============================================
Start Time: 2025-01-15 02:00:00
End Time: 2025-01-15 02:05:23
Duration: 5 minutes 23 seconds

Extract Stage:
  - API records: 1,234
  - CSV records: 5,678
  - Total extracted: 6,912

Transform Stage:
  - Records processed: 6,912
  - Records cleaned: 6,845
  - Records rejected: 67 (0.97%)
  - Validation pass rate: 99.03%

Load Stage:
  - New records inserted: 6,500
  - Existing records updated: 345
  - Total loaded: 6,845

Status: SUCCESS
============================================
```

## Contact
**Vennela Reddy Singireddy**
- Email: vsingireddy.work@gmail.com
- LinkedIn: [linkedin.com/in/vennela-singireddy](https://linkedin.com/in/vennela-singireddy)
- GitHub: [github.com/VennelaCodes](https://github.com/VennelaCodes)

## License
This project is open source and available for educational and portfolio purposes.
