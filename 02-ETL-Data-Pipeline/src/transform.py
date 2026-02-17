"""
Data Transformation Module
Cleans, validates, and transforms raw data
"""

import pandas as pd
import numpy as np
import logging
from datetime import datetime
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DataTransformer:
    """Transform and clean data"""

    def __init__(self, output_dir='data/staging'):
        """
        Initialize transformer

        Parameters:
        -----------
        output_dir : str
            Directory to save transformed data
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.transformation_stats = {
            'start_time': datetime.now(),
            'initial_records': 0,
            'final_records': 0,
            'removed_records': 0,
            'validation_errors': {}
        }

    def clean_data(self, df):
        """
        Clean raw data

        Parameters:
        -----------
        df : pd.DataFrame
            Raw data

        Returns:
        --------
        pd.DataFrame
            Cleaned data
        """
        logger.info("Starting data cleaning...")
        initial_count = len(df)
        self.transformation_stats['initial_records'] = initial_count

        # Remove exact duplicates
        df = df.drop_duplicates()
        duplicates_removed = initial_count - len(df)
        if duplicates_removed > 0:
            logger.info(f"Removed {duplicates_removed} duplicate records")

        # Strip whitespace from string columns
        string_cols = df.select_dtypes(include=['object']).columns
        for col in string_cols:
            df[col] = df[col].str.strip() if df[col].dtype == 'object' else df[col]

        logger.info(f"Cleaned {len(df):,} records")
        return df

    def validate_data(self, df):
        """
        Validate data against business rules

        Parameters:
        -----------
        df : pd.DataFrame
            Data to validate

        Returns:
        --------
        tuple: (pd.DataFrame, pd.DataFrame)
            Valid records, Invalid records
        """
        logger.info("Validating data...")

        valid_mask = pd.Series([True] * len(df), index=df.index)
        errors = []

        # Required fields check
        required_fields = ['order_id', 'order_date', 'customer_id', 'product_sku', 'quantity', 'unit_price']
        for field in required_fields:
            if field in df.columns:
                missing = df[field].isna()
                if missing.any():
                    count = missing.sum()
                    logger.warning(f"{count} records missing required field: {field}")
                    valid_mask &= ~missing
                    errors.extend([f"Missing {field}"] * count)

        # Quantity validation
        if 'quantity' in df.columns:
            invalid_qty = df['quantity'] <= 0
            if invalid_qty.any():
                count = invalid_qty.sum()
                logger.warning(f"{count} records with invalid quantity")
                valid_mask &= ~invalid_qty
                errors.extend([f"Invalid quantity"] * count)

        # Price validation
        if 'unit_price' in df.columns:
            invalid_price = df['unit_price'] <= 0
            if invalid_price.any():
                count = invalid_price.sum()
                logger.warning(f"{count} records with invalid price")
                valid_mask &= ~invalid_price
                errors.extend([f"Invalid price"] * count)

        # Email validation (basic)
        if 'customer_email' in df.columns:
            invalid_email = ~df['customer_email'].str.contains('@', na=False)
            if invalid_email.any():
                count = invalid_email.sum()
                logger.warning(f"{count} records with invalid email")
                # Don't invalidate record, just log
                # valid_mask &= ~invalid_email

        # Date validation
        if 'order_date' in df.columns:
            try:
                order_dates = pd.to_datetime(df['order_date'], errors='coerce')
                invalid_dates = order_dates.isna()
                future_dates = order_dates > datetime.now()

                if invalid_dates.any():
                    count = invalid_dates.sum()
                    logger.warning(f"{count} records with invalid dates")
                    valid_mask &= ~invalid_dates

                if future_dates.any():
                    count = future_dates.sum()
                    logger.warning(f"{count} records with future dates")
                    valid_mask &= ~future_dates

            except Exception as e:
                logger.error(f"Error validating dates: {str(e)}")

        valid_df = df[valid_mask].copy()
        invalid_df = df[~valid_mask].copy()

        logger.info(f"Validation complete: {len(valid_df):,} valid, {len(invalid_df):,} invalid")

        self.transformation_stats['removed_records'] = len(invalid_df)
        self.transformation_stats['final_records'] = len(valid_df)

        return valid_df, invalid_df

    def standardize_data(self, df):
        """
        Standardize data formats

        Parameters:
        -----------
        df : pd.DataFrame
            Data to standardize

        Returns:
        --------
        pd.DataFrame
            Standardized data
        """
        logger.info("Standardizing data formats...")

        df = df.copy()

        # Standardize dates
        if 'order_date' in df.columns:
            df['order_date'] = pd.to_datetime(df['order_date'], errors='coerce')

        # Standardize status
        if 'status' in df.columns:
            df['status'] = df['status'].str.lower().str.strip()

        # Standardize email
        if 'customer_email' in df.columns:
            df['customer_email'] = df['customer_email'].str.lower().str.strip()

        # Ensure numeric types
        numeric_cols = ['quantity', 'unit_price', 'total_amount']
        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')

        logger.info("Data standardization complete")
        return df

    def enrich_data(self, df):
        """
        Add calculated fields and enrichments

        Parameters:
        -----------
        df : pd.DataFrame
            Data to enrich

        Returns:
        --------
        pd.DataFrame
            Enriched data
        """
        logger.info("Enriching data...")

        df = df.copy()

        # Calculate total amount if not present
        if 'total_amount' not in df.columns and 'quantity' in df.columns and 'unit_price' in df.columns:
            df['total_amount'] = df['quantity'] * df['unit_price']

        # Extract date components
        if 'order_date' in df.columns:
            df['order_year'] = df['order_date'].dt.year
            df['order_month'] = df['order_date'].dt.month
            df['order_day'] = df['order_date'].dt.day
            df['order_quarter'] = df['order_date'].dt.quarter
            df['order_day_of_week'] = df['order_date'].dt.dayofweek

        # Add processing timestamp
        df['processed_at'] = datetime.now()

        # Categorize order value
        if 'total_amount' in df.columns:
            df['order_category'] = pd.cut(
                df['total_amount'],
                bins=[0, 50, 200, 500, float('inf')],
                labels=['Small', 'Medium', 'Large', 'Premium']
            )

        logger.info(f"Added {len(df.columns) - len(df.columns)} enrichment fields")
        return df

    def transform(self, df):
        """
        Execute complete transformation pipeline

        Parameters:
        -----------
        df : pd.DataFrame
            Raw data

        Returns:
        --------
        tuple: (pd.DataFrame, pd.DataFrame)
            Transformed data, Invalid records
        """
        logger.info("Starting data transformation pipeline...")

        # Clean
        df = self.clean_data(df)

        # Standardize
        df = self.standardize_data(df)

        # Validate
        valid_df, invalid_df = self.validate_data(df)

        # Enrich
        transformed_df = self.enrich_data(valid_df)

        logger.info("Transformation pipeline complete")

        return transformed_df, invalid_df

    def save_transformed_data(self, df, filename):
        """
        Save transformed data to file

        Parameters:
        -----------
        df : pd.DataFrame
            Data to save
        filename : str
            Output filename
        """
        output_path = self.output_dir / filename
        df.to_csv(output_path, index=False)
        logger.info(f"Saved transformed data to: {output_path}")

    def print_summary(self):
        """Print transformation summary"""
        stats = self.transformation_stats
        stats['end_time'] = datetime.now()
        stats['duration'] = (stats['end_time'] - stats['start_time']).total_seconds()

        print("\n" + "=" * 60)
        print("DATA TRANSFORMATION SUMMARY")
        print("=" * 60)
        print(f"\nStart Time: {stats['start_time'].strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"End Time: {stats['end_time'].strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Duration: {stats['duration']:.2f} seconds")
        print(f"\nInitial Records: {stats['initial_records']:,}")
        print(f"Final Records: {stats['final_records']:,}")
        print(f"Removed Records: {stats['removed_records']:,}")
        print(f"Success Rate: {(stats['final_records'] / stats['initial_records'] * 100):.2f}%")
        print("=" * 60 + "\n")


if __name__ == "__main__":
    # Example usage
    transformer = DataTransformer()

    # Load raw data
    df = pd.read_csv('data/raw/orders_raw.csv')

    # Transform
    transformed_df, invalid_df = transformer.transform(df)

    # Save results
    transformer.save_transformed_data(transformed_df, 'orders_cleaned.csv')
    if len(invalid_df) > 0:
        transformer.save_transformed_data(invalid_df, 'orders_invalid.csv')

    # Print summary
    transformer.print_summary()
