"""
Logger Utility
Sets up consistent logging for the MCP server.
"""

import logging
import os
from datetime import datetime


def setup_logger(log_level: str = "INFO") -> logging.Logger:
    """
    Configure and return the root logger.

    Args:
        log_level (str): Logging level (DEBUG, INFO, WARNING, ERROR)

    Returns:
        logging.Logger
    """
    os.makedirs("logs", exist_ok=True)

    level = getattr(logging, log_level.upper(), logging.INFO)

    log_format = "[%(asctime)s] [%(levelname)s] %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"

    logging.basicConfig(
        level=level,
        format=log_format,
        datefmt=date_format,
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(f"logs/server.log", encoding="utf-8"),
        ],
    )

    logger = logging.getLogger("mcp_server")
    logger.info("Logger initialized")
    return logger
