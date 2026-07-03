import os
import sys
import logging

def setup_logger(name: str, level: int = logging.INFO) -> logging.Logger:
    """
    Sets up and returns a configured logger instance for the trading bot.
    Logs to both a file (logs/trading_bot.log) and the console (stdout).
    Guards against adding duplicate handlers if called multiple times.
    
    Args:
        name (str): The name of the logger (e.g., 'client', 'orders').
        level (int): The logging level. Defaults to logging.INFO.
        
    Returns:
        logging.Logger: The configured logger instance.
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)

    # Check if handlers are already attached to avoid duplication
    if logger.hasHandlers():
        return logger
        
    # Determine the absolute path to the logs directory, assuming the project 
    # root is one level up from this file's 'bot/' directory.
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    log_dir = os.path.join(project_root, "logs")
    log_file = os.path.join(log_dir, "trading_bot.log")
    
    # Ensure the logs directory exists
    os.makedirs(log_dir, exist_ok=True)

    # Define log format exactly as requested:
    # 2026-07-03 15:20:07 | INFO | orders | Placing MARKET order for BTCUSDT.
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # File Handler
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)

    # Stream Handler (Console / stdout)
    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setLevel(level)
    stream_handler.setFormatter(formatter)

    # Attach handlers
    logger.addHandler(file_handler)
    logger.addHandler(stream_handler)
    
    # Prevent propagation to avoid duplicate logs if root logger is also configured
    logger.propagate = False

    return logger
