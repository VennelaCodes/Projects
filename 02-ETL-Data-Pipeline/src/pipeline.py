"""
ETL Pipeline Orchestrator
Coordinates extract, transform, and load stages
"""

import logging
from datetime import datetime
from pathlib import Path
import sys

# Import ETL modules
from extract import DataExtractor
from transform import DataTransformer
from load import DataLoader

# Setup logging
log_dir = Path('logs')
log_dir.mkdir(exist_ok=True)

log_file = log_dir / f"pipeline_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


class ETLPipeline:
    """Main ETL Pipeline orchestrator"""

    def __init__(self):
        """Initialize pipeline"""
        self.extractor = DataExtractor(output_dir='data/raw')
        self.transformer = DataTransformer(output_dir='data/staging')
        self.loader = DataLoader(db_path='outputs/orders.db')

        self.pipeline_stats = {
            'start_time': datetime.now(),
            'stages_completed': [],
            'total_records_processed': 0,
            'status': 'RUNNING'
        }

        logger.info("=" * 70)
        logger.info("ETL Pipeline Initialized")
        logger.info("=" * 70)

    def run(self):
        """Execute complete ETL pipeline"""
        try:
            logger.info("\nStarting ETL Pipeline execution...")

            # Stage 1: Extract
            logger.info("\n" + "-" * 70)
            logger.info("STAGE 1: DATA EXTRACTION")
            logger.info("-" * 70)

            df_extracted = self.extractor.extract_sample_orders()
            self.extractor.save_extracted_data(df_extracted, 'orders_raw.csv')
            extraction_summary = self.extractor.get_extraction_summary()

            self.pipeline_stats['stages_completed'].append('extract')
            self.pipeline_stats['extracted_records'] = extraction_summary['total_records']

            logger.info(f"Extraction complete: {extraction_summary['total_records']:,} records")

            # Stage 2: Transform
            logger.info("\n" + "-" * 70)
            logger.info("STAGE 2: DATA TRANSFORMATION")
            logger.info("-" * 70)

            df_transformed, df_invalid = self.transformer.transform(df_extracted)
            self.transformer.save_transformed_data(df_transformed, 'orders_cleaned.csv')

            if len(df_invalid) > 0:
                self.transformer.save_transformed_data(df_invalid, 'orders_invalid.csv')
                logger.warning(f"Found {len(df_invalid):,} invalid records")

            self.pipeline_stats['stages_completed'].append('transform')
            self.pipeline_stats['transformed_records'] = len(df_transformed)
            self.pipeline_stats['invalid_records'] = len(df_invalid)

            logger.info(f"Transformation complete: {len(df_transformed):,} valid records")

            # Stage 3: Load
            logger.info("\n" + "-" * 70)
            logger.info("STAGE 3: DATA LOADING")
            logger.info("-" * 70)

            self.loader.create_tables()
            self.loader.load_to_database(df_transformed, table_name='orders', if_exists='replace')
            self.loader.create_indexes()
            self.loader.aggregate_customer_data()
            self.loader.aggregate_product_data()

            self.pipeline_stats['stages_completed'].append('load')
            self.pipeline_stats['loaded_records'] = len(df_transformed)

            logger.info(f"Loading complete: {len(df_transformed):,} records loaded")

            # Mark as success
            self.pipeline_stats['status'] = 'SUCCESS'
            self.pipeline_stats['end_time'] = datetime.now()

            # Print final summary
            self.print_pipeline_summary()

            return True

        except Exception as e:
            logger.error(f"Pipeline failed with error: {str(e)}", exc_info=True)
            self.pipeline_stats['status'] = 'FAILED'
            self.pipeline_stats['error'] = str(e)
            self.pipeline_stats['end_time'] = datetime.now()

            self.print_pipeline_summary()

            return False

    def print_pipeline_summary(self):
        """Print comprehensive pipeline execution summary"""
        stats = self.pipeline_stats
        duration = (stats['end_time'] - stats['start_time']).total_seconds()
        duration_mins = duration / 60

        print("\n" + "=" * 70)
        print("ETL PIPELINE EXECUTION REPORT")
        print("=" * 70)

        print(f"\nStart Time: {stats['start_time'].strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"End Time: {stats['end_time'].strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Duration: {duration:.2f} seconds ({duration_mins:.2f} minutes)")

        print(f"\nStatus: {stats['status']}")

        if stats['status'] == 'FAILED':
            print(f"Error: {stats.get('error', 'Unknown error')}")

        print(f"\nStages Completed:")
        for stage in stats['stages_completed']:
            print(f"  ✓ {stage.upper()}")

        print(f"\nRecord Processing:")
        print(f"  Extracted: {stats.get('extracted_records', 0):,}")
        print(f"  Transformed: {stats.get('transformed_records', 0):,}")
        print(f"  Invalid: {stats.get('invalid_records', 0):,}")
        print(f"  Loaded: {stats.get('loaded_records', 0):,}")

        if stats.get('extracted_records', 0) > 0:
            success_rate = (stats.get('loaded_records', 0) / stats['extracted_records']) * 100
            print(f"\nSuccess Rate: {success_rate:.2f}%")

        print(f"\nLog File: {log_file}")
        print(f"Database: outputs/orders.db")

        print("\n" + "=" * 70)

        # Save summary to file
        summary_file = Path('outputs') / f"pipeline_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        summary_file.parent.mkdir(exist_ok=True)

        with open(summary_file, 'w') as f:
            f.write(f"ETL Pipeline Execution Summary\n")
            f.write(f"=" * 70 + "\n\n")
            f.write(f"Start Time: {stats['start_time']}\n")
            f.write(f"End Time: {stats['end_time']}\n")
            f.write(f"Duration: {duration:.2f} seconds\n")
            f.write(f"Status: {stats['status']}\n\n")
            f.write(f"Records Processed:\n")
            f.write(f"  Extracted: {stats.get('extracted_records', 0):,}\n")
            f.write(f"  Transformed: {stats.get('transformed_records', 0):,}\n")
            f.write(f"  Loaded: {stats.get('loaded_records', 0):,}\n")

        logger.info(f"Summary saved to: {summary_file}")


def main():
    """Main entry point"""
    print("\n" + "=" * 70)
    print(" " * 20 + "ETL PIPELINE")
    print(" " * 15 + "Customer Order Processing")
    print("=" * 70 + "\n")

    # Create and run pipeline
    pipeline = ETLPipeline()
    success = pipeline.run()

    # Exit with appropriate code
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
