"""
Data Processor - ETL Pipeline
Cleans, validates, and transforms raw sales data
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime


class SalesDataProcessor:
    """ETL pipeline for sales data"""

    def __init__(self, input_path, output_dir='data/processed'):
        """
        Initialize processor

        Parameters:
        -----------
        input_path : str
            Path to raw CSV file
        output_dir : str
            Directory to save processed data
        """
        self.input_path = input_path
        self.output_dir = output_dir
        self.df = None
        self.validation_errors = []

    def load_data(self):
        """Load raw data from CSV"""
        print(f"Loading data from {self.input_path}...")
        self.df = pd.read_csv(self.input_path)
        print(f"Loaded {len(self.df):,} records")
        return self

    def validate_data(self):
        """Validate data quality and identify issues"""
        print("\nValidating data...")

        # Check for missing values
        missing = self.df.isnull().sum()
        if missing.any():
            print("Warning: Missing values detected")
            print(missing[missing > 0])
            self.validation_errors.append("Missing values found")

        # Check for negative values
        numeric_cols = ['quantity', 'unit_price', 'total_amount', 'cost']
        for col in numeric_cols:
            if (self.df[col] < 0).any():
                print(f"Warning: Negative values in {col}")
                self.validation_errors.append(f"Negative values in {col}")

        # Check for duplicates
        duplicates = self.df.duplicated(subset=['order_id']).sum()
        if duplicates > 0:
            print(f"Warning: {duplicates} duplicate order IDs found")
            self.validation_errors.append(f"{duplicates} duplicate orders")

        # Validate total_amount calculation
        calculated_total = self.df['quantity'] * self.df['unit_price']
        mismatch = ~np.isclose(self.df['total_amount'], calculated_total, rtol=0.01)
        if mismatch.any():
            print(f"Warning: {mismatch.sum()} records with total_amount mismatch")
            self.validation_errors.append("Total amount calculation errors")

        if not self.validation_errors:
            print("Data validation passed!")
        else:
            print(f"\nFound {len(self.validation_errors)} validation issues")

        return self

    def clean_data(self):
        """Clean and preprocess data"""
        print("\nCleaning data...")

        initial_count = len(self.df)

        # Remove duplicates
        self.df = self.df.drop_duplicates(subset=['order_id'], keep='first')

        # Handle missing values
        self.df = self.df.dropna(subset=['order_id', 'date', 'total_amount'])

        # Remove negative values
        self.df = self.df[
            (self.df['quantity'] > 0) &
            (self.df['unit_price'] > 0) &
            (self.df['total_amount'] > 0) &
            (self.df['cost'] >= 0)
        ]

        # Standardize text fields
        self.df['category'] = self.df['category'].str.strip().str.title()
        self.df['region'] = self.df['region'].str.strip().str.title()
        self.df['product_name'] = self.df['product_name'].str.strip()

        # Convert date to datetime
        self.df['date'] = pd.to_datetime(self.df['date'])

        # Recalculate total_amount to ensure consistency
        self.df['total_amount'] = (self.df['quantity'] * self.df['unit_price']).round(2)

        cleaned_count = len(self.df)
        removed = initial_count - cleaned_count

        print(f"Removed {removed} invalid records")
        print(f"Clean records: {cleaned_count:,}")

        return self

    def feature_engineering(self):
        """Create derived features for analysis"""
        print("\nCreating derived features...")

        # Calculate profit and margin
        self.df['profit'] = (self.df['total_amount'] - self.df['cost']).round(2)
        self.df['profit_margin'] = (
            (self.df['profit'] / self.df['total_amount']) * 100
        ).round(2)

        # Extract date components
        self.df['year'] = self.df['date'].dt.year
        self.df['month'] = self.df['date'].dt.month
        self.df['quarter'] = self.df['date'].dt.quarter
        self.df['day_of_week'] = self.df['date'].dt.dayofweek
        self.df['week_of_year'] = self.df['date'].dt.isocalendar().week
        self.df['month_name'] = self.df['date'].dt.strftime('%B')
        self.df['day_name'] = self.df['date'].dt.strftime('%A')

        # Create period labels
        self.df['year_month'] = self.df['date'].dt.to_period('M').astype(str)
        self.df['year_quarter'] = self.df['date'].dt.to_period('Q').astype(str)

        print(f"Created {len(self.df.columns) - 11} new features")

        return self

    def create_aggregations(self):
        """Create aggregated views for analysis"""
        print("\nCreating aggregated datasets...")

        # Daily aggregations
        daily_agg = self.df.groupby('date').agg({
            'order_id': 'count',
            'total_amount': 'sum',
            'profit': 'sum',
            'customer_id': 'nunique'
        }).reset_index()
        daily_agg.columns = ['date', 'num_orders', 'revenue', 'profit', 'unique_customers']
        daily_agg['avg_order_value'] = (daily_agg['revenue'] / daily_agg['num_orders']).round(2)

        # Monthly aggregations
        monthly_agg = self.df.groupby('year_month').agg({
            'order_id': 'count',
            'total_amount': 'sum',
            'profit': 'sum',
            'customer_id': 'nunique'
        }).reset_index()
        monthly_agg.columns = ['month', 'num_orders', 'revenue', 'profit', 'unique_customers']
        monthly_agg['avg_order_value'] = (monthly_agg['revenue'] / monthly_agg['num_orders']).round(2)

        # Category performance
        category_agg = self.df.groupby('category').agg({
            'order_id': 'count',
            'total_amount': 'sum',
            'profit': 'sum',
            'quantity': 'sum'
        }).reset_index()
        category_agg.columns = ['category', 'num_orders', 'revenue', 'profit', 'units_sold']
        category_agg = category_agg.sort_values('revenue', ascending=False)

        # Regional performance
        regional_agg = self.df.groupby('region').agg({
            'order_id': 'count',
            'total_amount': 'sum',
            'profit': 'sum',
            'customer_id': 'nunique'
        }).reset_index()
        regional_agg.columns = ['region', 'num_orders', 'revenue', 'profit', 'unique_customers']
        regional_agg = regional_agg.sort_values('revenue', ascending=False)

        # Product performance
        product_agg = self.df.groupby(['category', 'product_name']).agg({
            'order_id': 'count',
            'total_amount': 'sum',
            'profit': 'sum',
            'quantity': 'sum'
        }).reset_index()
        product_agg.columns = ['category', 'product', 'num_orders', 'revenue', 'profit', 'units_sold']
        product_agg = product_agg.sort_values('revenue', ascending=False)

        self.aggregations = {
            'daily': daily_agg,
            'monthly': monthly_agg,
            'category': category_agg,
            'regional': regional_agg,
            'product': product_agg
        }

        print("Created 5 aggregated datasets")

        return self

    def save_processed_data(self):
        """Save processed data to files"""
        os.makedirs(self.output_dir, exist_ok=True)

        # Save main processed dataset
        output_path = os.path.join(self.output_dir, 'sales_processed.csv')
        self.df.to_csv(output_path, index=False)
        print(f"\nProcessed data saved to: {output_path}")

        # Save aggregations
        for name, agg_df in self.aggregations.items():
            agg_path = os.path.join(self.output_dir, f'sales_{name}_agg.csv')
            agg_df.to_csv(agg_path, index=False)
            print(f"Saved {name} aggregation: {agg_path}")

        return self

    def generate_summary_report(self):
        """Generate summary statistics"""
        print("\n" + "=" * 60)
        print("DATA PROCESSING SUMMARY REPORT")
        print("=" * 60)

        print(f"\nProcessing Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Input File: {self.input_path}")
        print(f"Output Directory: {self.output_dir}")

        print(f"\n--- Dataset Overview ---")
        print(f"Total Records: {len(self.df):,}")
        print(f"Date Range: {self.df['date'].min().date()} to {self.df['date'].max().date()}")
        print(f"Unique Customers: {self.df['customer_id'].nunique():,}")
        print(f"Unique Products: {self.df['product_name'].nunique()}")
        print(f"Categories: {self.df['category'].nunique()}")
        print(f"Regions: {self.df['region'].nunique()}")

        print(f"\n--- Financial Metrics ---")
        print(f"Total Revenue: ${self.df['total_amount'].sum():,.2f}")
        print(f"Total Cost: ${self.df['cost'].sum():,.2f}")
        print(f"Total Profit: ${self.df['profit'].sum():,.2f}")
        print(f"Average Profit Margin: {self.df['profit_margin'].mean():.2f}%")
        print(f"Average Order Value: ${self.df['total_amount'].mean():.2f}")

        print(f"\n--- Top Performers ---")
        print("\nTop 3 Categories by Revenue:")
        top_categories = self.aggregations['category'].head(3)
        for idx, row in top_categories.iterrows():
            print(f"  {row['category']}: ${row['revenue']:,.2f}")

        print("\nTop 3 Regions by Revenue:")
        top_regions = self.aggregations['regional'].head(3)
        for idx, row in top_regions.iterrows():
            print(f"  {row['region']}: ${row['revenue']:,.2f}")

        print("\n" + "=" * 60)

        return self

    def run_pipeline(self):
        """Execute complete ETL pipeline"""
        print("=" * 60)
        print("STARTING ETL PIPELINE")
        print("=" * 60)

        self.load_data()
        self.validate_data()
        self.clean_data()
        self.feature_engineering()
        self.create_aggregations()
        self.save_processed_data()
        self.generate_summary_report()

        print("\nETL pipeline completed successfully!")

        return self


if __name__ == "__main__":
    # Define paths
    input_path = 'data/raw/sales_data.csv'
    output_dir = 'data/processed'

    # Run ETL pipeline
    processor = SalesDataProcessor(input_path, output_dir)
    processor.run_pipeline()
