import logging
import sys
from logging.handlers import RotatingFileHandler

# Log format (aligned and clean)
LOG_FORMAT = (
    "%(asctime)s | %(levelname)-8s | %(name)s | "
    "%(filename)s:%(lineno)d | %(funcName)s() | %(message)s"
)

def setup_logger(name: str = None, log_file: str = None) -> logging.Logger:
    """
    Setup and return a clean, production-ready logger.
    
    Args:
        name (str): Logger name (defaults to root if None).
        log_file (str): Optional log file path with rotation.
    
    Returns:
        logging.Logger: Configured logger instance.
    """
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)  # Capture everything, filter per-handler

    # Avoid duplicate handlers if logger is reused
    if logger.handlers:
        return logger

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(logging.Formatter(LOG_FORMAT, "%Y-%m-%d %H:%M:%S"))
    logger.addHandler(console_handler)

    # Optional file handler with rotation (5 MB per file, keep 5 backups)
    if log_file:
        file_handler = RotatingFileHandler(
            log_file, maxBytes=5*1024*1024, backupCount=5, encoding="utf-8"
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(logging.Formatter(LOG_FORMAT, "%Y-%m-%d %H:%M:%S"))
        logger.addHandler(file_handler)

    return logger