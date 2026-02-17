"""
Sales Data Generator
Generates realistic sales data for analytics dashboard demo
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

# Configuration
PRODUCTS = {
    'Electronics': ['Laptop', 'Smartphone', 'Tablet', 'Headphones', 'Smart Watch', 'Camera'],
    'Clothing': ['T-Shirt', 'Jeans', 'Jacket', 'Sneakers', 'Dress', 'Sweater'],
    'Home & Garden': ['Coffee Maker', 'Blender', 'Vacuum Cleaner', 'Lamp', 'Cookware Set', 'Plant Pot'],
    'Books': ['Fiction Novel', 'Cookbook', 'Self-Help Book', 'Textbook', 'Comic Book', 'Magazine'],
    'Sports': ['Yoga Mat', 'Dumbbells', 'Running Shoes', 'Bicycle', 'Tennis Racket', 'Basketball']
}

REGIONS = ['North', 'South', 'East', 'West', 'Central']

# Price ranges by category (min, max)
PRICE_RANGES = {
    'Electronics': (50, 1500),
    'Clothing': (15, 200),
    'Home & Garden': (20, 300),
    'Books': (10, 60),
    'Sports': (25, 500)
}

# Cost margin (percentage of price)
COST_MARGIN = 0.6  # Products cost 60% of retail price


def generate_sales_data(num_records=5000, start_date='2023-01-01', end_date='2025-12-31'):
    """
    Generate synthetic sales data

    Parameters:
    -----------
    num_records : int
        Number of sales records to generate
    start_date : str
        Start date for sales data (YYYY-MM-DD)
    end_date : str
        End date for sales data (YYYY-MM-DD)

    Returns:
    --------
    pd.DataFrame
        Generated sales data
    """

    print(f"Generating {num_records} sales records...")

    # Date range
    start = datetime.strptime(start_date, '%Y-%m-%d')
    end = datetime.strptime(end_date, '%Y-%m-%d')
    date_range = (end - start).days

    records = []

    for i in range(num_records):
        # Generate random date with higher probability for recent dates
        days_ago = int(np.random.exponential(scale=date_range/3))
        days_ago = min(days_ago, date_range)
        order_date = end - timedelta(days=days_ago)

        # Select category and product
        category = random.choice(list(PRODUCTS.keys()))
        product_name = random.choice(PRODUCTS[category])

        # Generate price based on category
        min_price, max_price = PRICE_RANGES[category]
        unit_price = round(random.uniform(min_price, max_price), 2)

        # Generate quantity (most orders are 1-3 items, some bulk orders)
        if random.random() < 0.9:
            quantity = random.randint(1, 3)
        else:
            quantity = random.randint(4, 10)

        # Calculate amounts
        total_amount = round(unit_price * quantity, 2)
        cost = round(unit_price * COST_MARGIN * quantity, 2)

        # Region with some geographic bias
        region = random.choice(REGIONS)

        # Customer ID (returning customers more likely)
        if random.random() < 0.3:  # 30% new customers
            customer_id = 10000 + i
        else:
            customer_id = random.randint(1, 5000)

        record = {
            'order_id': 100000 + i,
            'date': order_date.strftime('%Y-%m-%d'),
            'customer_id': customer_id,
            'product_id': hash(product_name) % 10000,
            'product_name': product_name,
            'category': category,
            'region': region,
            'quantity': quantity,
            'unit_price': unit_price,
            'total_amount': total_amount,
            'cost': cost
        }

        records.append(record)

    df = pd.DataFrame(records)

    # Add some seasonality patterns
    df['month'] = pd.to_datetime(df['date']).dt.month

    # Increase sales in November-December (holiday season)
    holiday_multiplier = df['month'].map(lambda x: 1.3 if x in [11, 12] else 1.0)
    df['total_amount'] = df['total_amount'] * holiday_multiplier
    df['cost'] = df['cost'] * holiday_multiplier

    # Round amounts
    df['total_amount'] = df['total_amount'].round(2)
    df['cost'] = df['cost'].round(2)

    # Sort by date
    df = df.sort_values('date').reset_index(drop=True)

    # Drop temporary month column
    df = df.drop('month', axis=1)

    print(f"Generated {len(df)} records")
    print(f"Date range: {df['date'].min()} to {df['date'].max()}")
    print(f"Total revenue: ${df['total_amount'].sum():,.2f}")

    return df


def save_data(df, output_dir='data/raw'):
    """Save generated data to CSV"""
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, 'sales_data.csv')
    df.to_csv(output_path, index=False)
    print(f"\nData saved to: {output_path}")

    # Print summary statistics
    print("\n=== Data Summary ===")
    print(f"Total Records: {len(df):,}")
    print(f"Date Range: {df['date'].min()} to {df['date'].max()}")
    print(f"Unique Customers: {df['customer_id'].nunique():,}")
    print(f"Unique Products: {df['product_name'].nunique()}")
    print(f"Categories: {', '.join(df['category'].unique())}")
    print(f"Regions: {', '.join(df['region'].unique())}")
    print(f"\nRevenue Metrics:")
    print(f"Total Revenue: ${df['total_amount'].sum():,.2f}")
    print(f"Total Cost: ${df['cost'].sum():,.2f}")
    print(f"Total Profit: ${(df['total_amount'] - df['cost']).sum():,.2f}")
    print(f"Profit Margin: {((df['total_amount'] - df['cost']).sum() / df['total_amount'].sum() * 100):.2f}%")


if __name__ == "__main__":
    # Generate data
    df = generate_sales_data(
        num_records=10000,
        start_date='2023-01-01',
        end_date='2025-12-31'
    )

    # Save to CSV
    save_data(df)

    print("\nSample records:")
    print(df.head(10))
