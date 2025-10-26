"""
Logging configuration for the Career Path Advisor application.
"""

import os
import logging
from logging.handlers import RotatingFileHandler
from flask import Flask


def setup_logging(app: Flask) -> None:
    """
    Setup logging configuration for the Flask application.

    Args:
        app: Flask application instance
    """
    if not app.debug and not app.testing:
        # Create logs directory if it doesn't exist
        log_dir = os.path.dirname(app.config['LOG_FILE'])
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)

        # File handler for rotating logs
        file_handler = RotatingFileHandler(
            app.config['LOG_FILE'],
            maxBytes=10240000,  # 10MB
            backupCount=10
        )

        # Set formatter
        formatter = logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        )
        file_handler.setFormatter(formatter)

        # Set log level
        file_handler.setLevel(getattr(logging, app.config['LOG_LEVEL']))

        # Add handler to app logger
        app.logger.addHandler(file_handler)

        # Set app logger level
        app.logger.setLevel(getattr(logging, app.config['LOG_LEVEL']))

        app.logger.info('Career Path Advisor startup')

    # Console handler for development
    if app.debug:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.DEBUG)
        formatter = logging.Formatter('%(levelname)s: %(message)s')
        console_handler.setFormatter(formatter)
        app.logger.addHandler(console_handler)
        app.logger.setLevel(logging.DEBUG)
