import pandas as pd
import json
import os
import sys
from datetime import datetime

# Fix Windows console encoding
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# Add parent directory to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class PandasBronzeLayer:
    """Pandas-based bronze layer for reliability and simplicity"""
    
    def __init__(self):
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.bronze_path = os.path.join(base, "data", "bronze")
        self.raw_path = os.path.join(base, "data", "raw")
        self.logger = self._setup_simple_logger()
    
    def _setup_simple_logger(self):
        """Simple logging setup"""
        import logging
        logging.basicConfig(level=logging.INFO)
        return logging.getLogger(__name__)
    
    def ingest_json_to_bronze(self, source_file: str, table_name: str) -> pd.DataFrame:
        """
        Ingest JSON file to bronze layer using pandas
        
        Args:
            source_file: Path to source JSON file
            table_name: Name of the bronze table
        
        Returns:
            Bronze DataFrame
        """
        self.logger.info(f"Ingesting {source_file} to bronze layer...")
        
        try:
            # Read JSON data
            file_path = os.path.join(self.raw_path, source_file)
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Convert to DataFrame
            raw_df = pd.DataFrame(data)
            
            if raw_df.empty:
                self.logger.warning(f"No data found in {source_file}")
                return raw_df
            
            # Add bronze layer metadata
            raw_df['ingestion_timestamp'] = datetime.now()
            raw_df['source_file'] = source_file
            raw_df['bronze_table'] = table_name
            
            # Ensure bronze directory exists
            os.makedirs(self.bronze_path, exist_ok=True)
            
            # Save as Parquet for efficiency
            output_path = os.path.join(self.bronze_path, f"{table_name}.parquet")
            raw_df.to_parquet(output_path, index=False)
            
            record_count = len(raw_df)
            self.logger.info(f"Successfully ingested {record_count:,} records to {table_name}")
            
            return raw_df
            
        except Exception as e:
            self.logger.error(f"Error ingesting {source_file}: {str(e)}")
            raise
    
    def create_bronze_customers(self) -> pd.DataFrame:
        """Create bronze customers table"""
        return self.ingest_json_to_bronze("customers.json", "bronze_customers")
    
    def create_bronze_policies(self) -> pd.DataFrame:
        """Create bronze policies table"""
        return self.ingest_json_to_bronze("policies.json", "bronze_policies")
    
    def create_bronze_claims(self) -> pd.DataFrame:
        """Create bronze claims table"""
        return self.ingest_json_to_bronze("claims.json", "bronze_claims")
    
    def create_bronze_payments(self) -> pd.DataFrame:
        """Create bronze payments table"""
        return self.ingest_json_to_bronze("payments.json", "bronze_payments")
    
    def read_bronze_table(self, table_name: str) -> pd.DataFrame:
        """Read bronze table from Parquet"""
        table_path = os.path.join(self.bronze_path, f"{table_name}.parquet")
        
        if not os.path.exists(table_path):
            self.logger.error(f"Bronze table {table_name} does not exist at {table_path}")
            raise FileNotFoundError(f"Bronze table {table_name} not found")
        
        return pd.read_parquet(table_path)
    
    def run_bronze_pipeline(self) -> dict:
        """
        Run complete bronze layer pipeline
        
        Returns:
            Dictionary with bronze table statistics
        """
        self.logger.info("Starting Pandas Bronze Layer Pipeline...")
        start_time = datetime.now()
        
        results = {}
        
        try:
            # Create all bronze tables
            bronze_customers = self.create_bronze_customers()
            bronze_policies = self.create_bronze_policies()
            bronze_claims = self.create_bronze_claims()
            bronze_payments = self.create_bronze_payments()
            
            # Collect statistics
            results = {
                'bronze_customers': len(bronze_customers),
                'bronze_policies': len(bronze_policies),
                'bronze_claims': len(bronze_claims),
                'bronze_payments': len(bronze_payments),
                'status': 'SUCCESS'
            }
            
            duration = (datetime.now() - start_time).total_seconds()
            self.logger.info(f"Bronze layer pipeline completed in {duration:.2f} seconds")
            self.logger.info(f"Bronze layer statistics: {results}")
            
        except Exception as e:
            self.logger.error(f"Bronze layer pipeline failed: {str(e)}")
            results = {'status': 'FAILED', 'error': str(e)}
            raise
        
        return results
    
    def validate_bronze_data(self) -> dict:
        """Validate bronze layer data quality"""
        self.logger.info("Validating bronze layer data...")
        
        validation_results = {}
        
        try:
            tables = ['bronze_customers', 'bronze_policies', 'bronze_claims', 'bronze_payments']
            
            for table in tables:
                df = self.read_bronze_table(table)
                
                validation_results[table] = {
                    'record_count': len(df),
                    'column_count': len(df.columns),
                    'has_ingestion_timestamp': 'ingestion_timestamp' in df.columns,
                    'has_source_file': 'source_file' in df.columns,
                    'data_types': df.dtypes.to_dict()
                }
            
            self.logger.info("Bronze layer validation completed")
            
        except Exception as e:
            self.logger.error(f"Bronze layer validation failed: {str(e)}")
            validation_results = {'status': 'FAILED', 'error': str(e)}
        
        return validation_results

def main():
    """Run the pandas-based bronze layer pipeline"""
    print("Running Pandas Bronze Layer Pipeline")
    print("=" * 50)
    
    # Initialize bronze layer
    bronze_layer = PandasBronzeLayer()
    
    # Run pipeline
    try:
        results = bronze_layer.run_bronze_pipeline()
        print(f"\n[OK] Pipeline completed successfully!")
        print(f"     Results: {results}")
        
        # Validate data
        validation_results = bronze_layer.validate_bronze_data()
        print(f"[OK] Validation completed!")
        
    except Exception as e:
        print(f"[ERROR] Pipeline failed: {str(e)}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
