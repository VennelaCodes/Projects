# Sales Analytics Dashboard

## Overview
Interactive sales analytics dashboard built with Python, Pandas, and Plotly Dash. This project demonstrates end-to-end data analysis capabilities including data processing, KPI calculation, trend analysis, and interactive visualization.

## Business Problem
Sales managers need real-time insights into sales performance, regional trends, product category analysis, and customer behavior to make data-driven decisions. This dashboard provides:
- **KPI Tracking**: Revenue, profit margins, average order value, customer acquisition
- **Trend Analysis**: Time-series analysis of sales patterns, seasonality detection
- **Regional Performance**: Geographic analysis of sales distribution
- **Product Analytics**: Category performance, top-selling products

## Features
- **Interactive Dashboard**: Real-time filtering by date range, region, product category
- **Automated Data Pipeline**: ETL process for data ingestion and transformation
- **Statistical Analysis**: Trend detection, anomaly identification, forecasting
- **Export Capabilities**: Generate reports in PDF and Excel formats

## Tech Stack
- **Python 3.8+**: Core programming language
- **Pandas & NumPy**: Data manipulation and analysis
- **Plotly Dash**: Interactive web-based dashboard
- **Plotly**: Advanced visualizations
- **SQLite**: Local data storage

## Project Structure
```
01-Sales-Analytics-Dashboard/
├── data/                  # Data files
│   ├── raw/              # Raw sales data
│   └── processed/        # Cleaned and transformed data
├── src/                   # Source code
│   ├── data_generator.py # Generate sample sales data
│   ├── data_processor.py # ETL and data cleaning
│   ├── analytics.py      # Statistical analysis and KPI calculations
│   └── dashboard.py      # Dash application
├── notebooks/             # Jupyter notebooks for exploration
│   └── exploratory_analysis.ipynb
├── outputs/               # Generated reports and visualizations
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Steps
1. Clone the repository
```bash
git clone https://github.com/VennelaCodes/Projects.git
cd Projects/01-Sales-Analytics-Dashboard
```

2. Install dependencies
```bash
pip install -r requirements.txt
```

3. Generate sample data (or use your own)
```bash
python src/data_generator.py
```

4. Process the data
```bash
python src/data_processor.py
```

5. Run the dashboard
```bash
python src/dashboard.py
```

6. Open your browser to `http://localhost:8050`

## Usage

### Running the Dashboard
```bash
python src/dashboard.py
```
The dashboard will be available at `http://localhost:8050`

### Generating New Data
```bash
python src/data_generator.py --records 10000 --start-date 2023-01-01
```

### Data Processing
```bash
python src/data_processor.py --input data/raw/sales_data.csv --output data/processed/
```

## Key Insights & Analytics

### KPIs Tracked
1. **Total Revenue**: Sum of all sales transactions
2. **Profit Margin**: (Revenue - Cost) / Revenue
3. **Average Order Value (AOV)**: Total Revenue / Number of Orders
4. **Customer Acquisition**: New customers by time period
5. **Sales Growth Rate**: Period-over-period revenue change

### Analysis Capabilities
- **Time Series Analysis**: Daily, weekly, monthly trends
- **Regional Breakdown**: Sales performance by geographic location
- **Product Performance**: Category and item-level analysis
- **Customer Segmentation**: RFM analysis (Recency, Frequency, Monetary)

## Screenshots
*(Dashboard screenshots showing KPI cards, trend charts, and regional heatmaps)*

## Data Schema

### Sales Table
| Column | Type | Description |
|--------|------|-------------|
| order_id | INT | Unique order identifier |
| date | DATE | Transaction date |
| customer_id | INT | Customer identifier |
| product_id | INT | Product identifier |
| product_name | VARCHAR | Product name |
| category | VARCHAR | Product category |
| region | VARCHAR | Sales region |
| quantity | INT | Units sold |
| unit_price | DECIMAL | Price per unit |
| total_amount | DECIMAL | Total transaction amount |
| cost | DECIMAL | Cost of goods sold |

## Future Enhancements
- [ ] Integration with real-time data sources (APIs, databases)
- [ ] Predictive analytics for sales forecasting
- [ ] Customer lifetime value (CLV) calculations
- [ ] A/B testing framework for marketing campaigns
- [ ] Email alerts for anomaly detection
- [ ] Mobile-responsive design

## Skills Demonstrated
- **Data Analysis**: Exploratory data analysis, statistical analysis, KPI development
- **Data Engineering**: ETL pipeline, data validation, schema design
- **Visualization**: Interactive dashboards, business intelligence reporting
- **Python Programming**: pandas, numpy, plotly, dash
- **Business Acumen**: Translating business requirements into technical solutions

## Contact
**Vennela Reddy Singireddy**
- Email: vsingireddy.work@gmail.com
- LinkedIn: [linkedin.com/in/vennela-singireddy](https://linkedin.com/in/vennela-singireddy)
- GitHub: [github.com/VennelaCodes](https://github.com/VennelaCodes)

## License
This project is open source and available for educational and portfolio purposes.
