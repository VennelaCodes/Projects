"""
Data Extraction Module
Extracts data from multiple sources: APIs, CSV, JSON, databases
"""

import pandas as pd
import requests
import json
import logging
from datetime import datetime
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DataExtractor:
    """Extract data from various sources"""

    def __init__(self, output_dir='data/raw'):
        """
        Initialize extractor

        Parameters:
        -----------
        output_dir : str
            Directory to save extracted data
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.extraction_stats = {
            'start_time': datetime.now(),
            'sources': {},
            'total_records': 0
        }

    def extract_from_csv(self, file_path):
        """
        Extract data from CSV file

        Parameters:
        -----------
        file_path : str
            Path to CSV file

        Returns:
        --------
        pd.DataFrame
            Extracted data
        """
        logger.info(f"Extracting data from CSV: {file_path}")

        try:
            df = pd.read_csv(file_path)
            record_count = len(df)
            logger.info(f"Extracted {record_count:,} records from CSV")

            self.extraction_stats['sources']['csv'] = record_count
            self.extraction_stats['total_records'] += record_count

            return df

        except Exception as e:
            logger.error(f"Error extracting from CSV: {str(e)}")
            raise

    def extract_from_json(self, file_path):
        """
        Extract data from JSON file

        Parameters:
        -----------
        file_path : str
            Path to JSON file

        Returns:
        --------
        pd.DataFrame
            Extracted data
        """
        logger.info(f"Extracting data from JSON: {file_path}")

        try:
            with open(file_path, 'r') as f:
                data = json.load(f)

            # Convert to DataFrame
            if isinstance(data, list):
                df = pd.DataFrame(data)
            elif isinstance(data, dict) and 'data' in data:
                df = pd.DataFrame(data['data'])
            else:
                df = pd.DataFrame([data])

            record_count = len(df)
            logger.info(f"Extracted {record_count:,} records from JSON")

            self.extraction_stats['sources']['json'] = record_count
            self.extraction_stats['total_records'] += record_count

            return df

        except Exception as e:
            logger.error(f"Error extracting from JSON: {str(e)}")
            raise

    def extract_from_api(self, url, params=None, headers=None, max_retries=3):
        """
        Extract data from REST API

        Parameters:
        -----------
        url : str
            API endpoint URL
        params : dict, optional
            Query parameters
        headers : dict, optional
            HTTP headers
        max_retries : int
            Maximum retry attempts

        Returns:
        --------
        pd.DataFrame
            Extracted data
        """
        logger.info(f"Extracting data from API: {url}")

        for attempt in range(max_retries):
            try:
                response = requests.get(url, params=params, headers=headers, timeout=30)
                response.raise_for_status()

                data = response.json()

                # Convert to DataFrame
                if isinstance(data, list):
                    df = pd.DataFrame(data)
                elif isinstance(data, dict):
                    if 'data' in data:
                        df = pd.DataFrame(data['data'])
                    elif 'results' in data:
                        df = pd.DataFrame(data['results'])
                    else:
                        df = pd.DataFrame([data])
                else:
                    raise ValueError(f"Unexpected API response format: {type(data)}")

                record_count = len(df)
                logger.info(f"Extracted {record_count:,} records from API")

                self.extraction_stats['sources']['api'] = record_count
                self.extraction_stats['total_records'] += record_count

                return df

            except requests.RequestException as e:
                if attempt < max_retries - 1:
                    logger.warning(f"API request failed (attempt {attempt + 1}/{max_retries}): {str(e)}")
                    continue
                else:
                    logger.error(f"API request failed after {max_retries} attempts: {str(e)}")
                    raise

    def extract_sample_orders(self):
        """
        Generate sample order data for demonstration

        Returns:
        --------
        pd.DataFrame
            Sample order data
        """
        logger.info("Generating sample order data...")

        import random
        from datetime import timedelta

        # Sample data
        statuses = ['pending', 'processing', 'shipped', 'delivered', 'cancelled']
        products = [
            ('PROD-001', 'Laptop', 899.99),
            ('PROD-002', 'Mouse', 29.99),
            ('PROD-003', 'Keyboard', 79.99),
            ('PROD-004', 'Monitor', 349.99),
            ('PROD-005', 'Headphones', 149.99)
        ]

        records = []
        base_date = datetime(2025, 1, 1)

        for i in range(1000):
            product = random.choice(products)
            order_date = base_date + timedelta(days=random.randint(0, 60))

            record = {
                'order_id': f'ORD-{1000 + i}',
                'order_date': order_date.strftime('%Y-%m-%d'),
                'customer_id': f'CUST-{random.randint(1, 200)}',
                'customer_name': f'Customer {random.randint(1, 200)}',
                'customer_email': f'customer{random.randint(1, 200)}@example.com',
                'product_sku': product[0],
                'product_name': product[1],
                'quantity': random.randint(1, 5),
                'unit_price': product[2],
                'shipping_address': f'{random.randint(1, 999)} Main St, City, State {random.randint(10000, 99999)}',
                'status': random.choice(statuses)
            }

            record['total_amount'] = record['quantity'] * record['unit_price']

            records.append(record)

        df = pd.DataFrame(records)

        # Add some data quality issues for demonstration
        # Missing values
        df.loc[random.sample(range(len(df)), 10), 'customer_email'] = None
        # Invalid quantities
        df.loc[random.sample(range(len(df)), 5), 'quantity'] = -1
        # Duplicates
        df = pd.concat([df, df.iloc[:5]], ignore_index=True)

        logger.info(f"Generated {len(df):,} sample order records")

        self.extraction_stats['sources']['sample'] = len(df)
        self.extraction_stats['total_records'] += len(df)

        return df

    def save_extracted_data(self, df, filename):
        """
        Save extracted data to file

        Parameters:
        -----------
        df : pd.DataFrame
            Data to save
        filename : str
            Output filename
        """
        output_path = self.output_dir / filename
        df.to_csv(output_path, index=False)
        logger.info(f"Saved extracted data to: {output_path}")

    def get_extraction_summary(self):
        """
        Get summary of extraction process

        Returns:
        --------
        dict
            Extraction statistics
        """
        self.extraction_stats['end_time'] = datetime.now()
        self.extraction_stats['duration'] = (
            self.extraction_stats['end_time'] - self.extraction_stats['start_time']
        ).total_seconds()

        return self.extraction_stats

    def print_summary(self):
        """Print extraction summary"""
        summary = self.get_extraction_summary()

        print("\n" + "=" * 60)
        print("DATA EXTRACTION SUMMARY")
        print("=" * 60)
        print(f"\nStart Time: {summary['start_time'].strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"End Time: {summary['end_time'].strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Duration: {summary['duration']:.2f} seconds")
        print(f"\nTotal Records Extracted: {summary['total_records']:,}")
        print("\nRecords by Source:")
        for source, count in summary['sources'].items():
            print(f"  {source.upper()}: {count:,}")
        print("=" * 60 + "\n")


if __name__ == "__main__":
    # Example usage
    extractor = DataExtractor()

    # Extract sample data
    df = extractor.extract_sample_orders()

    # Save to file
    extractor.save_extracted_data(df, 'orders_raw.csv')

    # Print summary
    extractor.print_summary()
