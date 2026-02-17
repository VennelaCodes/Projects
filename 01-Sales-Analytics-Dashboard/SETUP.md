# Setup Instructions

## Quick Start

1. **Install Python Dependencies**
```bash
pip3 install pandas numpy plotly dash dash-bootstrap-components openpyxl python-dateutil
```

2. **Generate Sample Data**
```bash
python3 src/data_generator.py
```

3. **Process Data**
```bash
python3 src/data_processor.py
```

4. **Launch Dashboard**
```bash
python3 src/dashboard.py
```

5. **View Dashboard**
Open your browser to `http://localhost:8050`

## Troubleshooting

If you encounter import errors:
- Make sure Python 3.8+ is installed
- Try using a virtual environment:
  ```bash
  python3 -m venv venv
  source venv/bin/activate  # On Windows: venv\Scripts\activate
  pip install -r requirements.txt
  ```

## Using Your Own Data

Replace `data/raw/sales_data.csv` with your own CSV file containing these columns:
- order_id
- date (YYYY-MM-DD format)
- customer_id
- product_id
- product_name
- category
- region
- quantity
- unit_price
- total_amount
- cost

Then run the data processor and dashboard as normal.
