"""
Logging configuration for the Antigravity To-Do List Application.
Uses Loguru to log to both stdout and a log file.
"""
import os
import sys
from loguru import logger
import config

# Initialize directories to make sure logs folder exists
config.initialize_directories()

# Remove default logger configuration
logger.remove()

# Add standard output handler
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    level="INFO"
)

# Add file handler
logger.add(
    config.LOG_FILE,
    format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <8} | {name}:{function}:{line} - {message}",
    level="DEBUG",
    rotation="10 MB",
    retention="30 days",
    compression="zip",
    encoding="utf-8"
)

logger.info("Logging initialized successfully.")
