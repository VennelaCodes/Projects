"""
Data Loading Module
Loads transformed data into target database
"""

import pandas as pd
import logging
from datetime import datetime
from pathlib import Path
from sqlalchemy import create_engine, text
import sqlite3

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DataLoader:
    """Load data into target database"""

    def __init__(self, db_path='outputs/orders.db'):
        """
        Initialize loader

        Parameters:
        -----------
        db_path : str
            Path to SQLite database
        """
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)

        self.engine = create_engine(f'sqlite:///{db_path}')
        self.loading_stats = {
            'start_time': datetime.now(),
            'records_inserted': 0,
            'records_updated': 0,
            'records_failed': 0
        }

        logger.info(f"Connected to database: {db_path}")

    def create_tables(self):
        """Create database tables if they don't exist"""
        logger.info("Creating database tables...")

        create_orders_table = """
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT UNIQUE NOT NULL,
            order_date DATE,
            customer_id TEXT,
            customer_name TEXT,
            customer_email TEXT,
            product_sku TEXT,
            product_name TEXT,
            quantity INTEGER,
            unit_price REAL,
            total_amount REAL,
            status TEXT,
            order_year INTEGER,
            order_month INTEGER,
            order_quarter INTEGER,
            order_category TEXT,
            processed_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """

        create_customers_table = """
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT UNIQUE NOT NULL,
            customer_name TEXT,
            customer_email TEXT,
            first_order_date DATE,
            total_orders INTEGER DEFAULT 0,
            total_spent REAL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """

        create_products_table = """
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_sku TEXT UNIQUE NOT NULL,
            product_name TEXT,
            total_quantity_sold INTEGER DEFAULT 0,
            total_revenue REAL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """

        with self.engine.connect() as conn:
            conn.execute(text(create_orders_table))
            conn.execute(text(create_customers_table))
            conn.execute(text(create_products_table))
            conn.commit()

        logger.info("Database tables created successfully")

    def load_to_database(self, df, table_name='orders', if_exists='append'):
        """
        Load data to database

        Parameters:
        -----------
        df : pd.DataFrame
            Data to load
        table_name : str
            Target table name
        if_exists : str
            How to behave if table exists ('fail', 'replace', 'append')

        Returns:
        --------
        int
            Number of records loaded
        """
        logger.info(f"Loading {len(df):,} records to table '{table_name}'...")

        try:
            # Prepare data
            df_to_load = df.copy()

            # Ensure datetime columns are properly formatted
            datetime_cols = df_to_load.select_dtypes(include=['datetime64']).columns
            for col in datetime_cols:
                df_to_load[col] = df_to_load[col].astype(str)

            # Load to database
            rows_loaded = df_to_load.to_sql(
                table_name,
                self.engine,
                if_exists=if_exists,
                index=False,
                method='multi',
                chunksize=1000
            )

            if rows_loaded is None:
                rows_loaded = len(df_to_load)

            self.loading_stats['records_inserted'] += rows_loaded
            logger.info(f"Successfully loaded {rows_loaded:,} records")

            return rows_loaded

        except Exception as e:
            logger.error(f"Error loading data: {str(e)}")
            self.loading_stats['records_failed'] += len(df)
            raise

    def upsert_data(self, df, table_name='orders', unique_key='order_id'):
        """
        Upsert data (insert new, update existing)

        Parameters:
        -----------
        df : pd.DataFrame
            Data to upsert
        table_name : str
            Target table name
        unique_key : str
            Column to use for matching existing records

        Returns:
        --------
        dict
            Statistics: inserted, updated counts
        """
        logger.info(f"Upserting {len(df):,} records to table '{table_name}'...")

        inserted = 0
        updated = 0

        with self.engine.connect() as conn:
            for _, row in df.iterrows():
                # Check if record exists
                query = text(f"SELECT COUNT(*) FROM {table_name} WHERE {unique_key} = :{unique_key}")
                exists = conn.execute(query, {unique_key: row[unique_key]}).scalar()

                if exists:
                    # Update existing record
                    set_clause = ', '.join([f"{col} = :{col}" for col in row.index if col != unique_key])
                    update_query = text(
                        f"UPDATE {table_name} SET {set_clause}, updated_at = CURRENT_TIMESTAMP "
                        f"WHERE {unique_key} = :{unique_key}"
                    )
                    conn.execute(update_query, row.to_dict())
                    updated += 1
                else:
                    # Insert new record
                    columns = ', '.join(row.index)
                    placeholders = ', '.join([f":{col}" for col in row.index])
                    insert_query = text(f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})")
                    conn.execute(insert_query, row.to_dict())
                    inserted += 1

            conn.commit()

        self.loading_stats['records_inserted'] += inserted
        self.loading_stats['records_updated'] += updated

        logger.info(f"Upsert complete: {inserted} inserted, {updated} updated")

        return {'inserted': inserted, 'updated': updated}

    def create_indexes(self):
        """Create database indexes for better query performance"""
        logger.info("Creating database indexes...")

        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_orders_date ON orders(order_date)",
            "CREATE INDEX IF NOT EXISTS idx_orders_customer ON orders(customer_id)",
            "CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(status)",
            "CREATE INDEX IF NOT EXISTS idx_customers_email ON customers(customer_email)"
        ]

        with self.engine.connect() as conn:
            for index_sql in indexes:
                conn.execute(text(index_sql))
            conn.commit()

        logger.info("Indexes created successfully")

    def aggregate_customer_data(self):
        """Create aggregated customer data"""
        logger.info("Aggregating customer data...")

        query = """
        INSERT OR REPLACE INTO customers (customer_id, customer_name, customer_email,
                                          first_order_date, total_orders, total_spent)
        SELECT
            customer_id,
            MAX(customer_name) as customer_name,
            MAX(customer_email) as customer_email,
            MIN(order_date) as first_order_date,
            COUNT(*) as total_orders,
            SUM(total_amount) as total_spent
        FROM orders
        GROUP BY customer_id
        """

        with self.engine.connect() as conn:
            conn.execute(text(query))
            conn.commit()

        logger.info("Customer aggregation complete")

    def aggregate_product_data(self):
        """Create aggregated product data"""
        logger.info("Aggregating product data...")

        query = """
        INSERT OR REPLACE INTO products (product_sku, product_name,
                                        total_quantity_sold, total_revenue)
        SELECT
            product_sku,
            MAX(product_name) as product_name,
            SUM(quantity) as total_quantity_sold,
            SUM(total_amount) as total_revenue
        FROM orders
        GROUP BY product_sku
        """

        with self.engine.connect() as conn:
            conn.execute(text(query))
            conn.commit()

        logger.info("Product aggregation complete")

    def get_table_stats(self, table_name):
        """
        Get statistics for a table

        Parameters:
        -----------
        table_name : str
            Table name

        Returns:
        --------
        dict
            Table statistics
        """
        with self.engine.connect() as conn:
            count_query = text(f"SELECT COUNT(*) FROM {table_name}")
            count = conn.execute(count_query).scalar()

        return {'table': table_name, 'record_count': count}

    def print_summary(self):
        """Print loading summary"""
        stats = self.loading_stats
        stats['end_time'] = datetime.now()
        stats['duration'] = (stats['end_time'] - stats['start_time']).total_seconds()

        print("\n" + "=" * 60)
        print("DATA LOADING SUMMARY")
        print("=" * 60)
        print(f"\nStart Time: {stats['start_time'].strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"End Time: {stats['end_time'].strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Duration: {stats['duration']:.2f} seconds")
        print(f"\nRecords Inserted: {stats['records_inserted']:,}")
        print(f"Records Updated: {stats['records_updated']:,}")
        print(f"Records Failed: {stats['records_failed']:,}")

        # Get table counts
        print("\nDatabase Statistics:")
        for table in ['orders', 'customers', 'products']:
            try:
                table_stats = self.get_table_stats(table)
                print(f"  {table.title()}: {table_stats['record_count']:,} records")
            except:
                pass

        print("=" * 60 + "\n")


if __name__ == "__main__":
    # Example usage
    loader = DataLoader()

    # Create tables
    loader.create_tables()

    # Load data
    df = pd.read_csv('data/staging/orders_cleaned.csv')
    loader.load_to_database(df, table_name='orders', if_exists='replace')

    # Create indexes
    loader.create_indexes()

    # Aggregate data
    loader.aggregate_customer_data()
    loader.aggregate_product_data()

    # Print summary
    loader.print_summary()
