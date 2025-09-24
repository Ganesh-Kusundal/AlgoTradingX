#!/usr/bin/python
# -*- coding: utf-8 -*-
# logging_config.py - Simple structured logging configuration with structlog

import logging
import sys
import structlog
from structlog.processors import TimeStamper, add_log_level
from structlog.dev import ConsoleRenderer

def setup_structured_logging():
    """
    Setup basic structured logging with structlog for console output.
    """
    # Basic processors
    processors = [
        TimeStamper(fmt="iso"),
        add_log_level,
        ConsoleRenderer(colors=True)
    ]
    
    # Configure structlog
    structlog.configure(
        processors=processors,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=False
    )
    
    # Setup root logger
    logging.basicConfig(
        format="%(message)s",
        level=logging.INFO,
        stream=sys.stdout
    )
    
    # Get configured logger
    logger = structlog.get_logger()
    logger.info("Basic structured logging initialized")
    
    return logger

# Global logger instance
logger = setup_structured_logging()

if __name__ == "__main__":
    logger.info("Test structured log entry", test_key="value", number=42)
    logger.error("Test error log", error_code=500, user_id="user123")