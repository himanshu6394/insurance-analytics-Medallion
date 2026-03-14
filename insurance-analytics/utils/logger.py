import logging
import os
from datetime import datetime

def setup_logger(name: str, log_file: str | None = None, level: str = "INFO") -> logging.Logger:
    """
    Setup logger with file and console handlers
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))
    
    # Clear existing handlers
    logger.handlers.clear()
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler
    if log_file:
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger

def log_pipeline_start(logger: logging.Logger, pipeline_name: str):
    """Log pipeline start with timestamp"""
    logger.info(f"=== Starting {pipeline_name} Pipeline ===")
    logger.info(f"Timestamp: {datetime.now()}")

def log_pipeline_end(logger: logging.Logger, pipeline_name: str, duration: float):
    """Log pipeline completion with duration"""
    logger.info(f"=== Completed {pipeline_name} Pipeline ===")
    logger.info(f"Duration: {duration:.2f} seconds")

def log_data_metrics(logger: logging.Logger, df_name: str, count: int, columns: list):
    """Log dataframe metrics"""
    logger.info(f"{df_name}: {count} records, {len(columns)} columns")
    logger.debug(f"{df_name} columns: {columns}")

def log_quality_check(logger: logging.Logger, check_name: str, passed: bool, details: str = ""):
    """Log data quality check results"""
    status = "PASSED" if passed else "FAILED"
    logger.info(f"Quality Check [{check_name}]: {status}")
    if details:
        logger.info(f"Details: {details}")
    if not passed:
        logger.error(f"Quality check failed: {check_name}")
