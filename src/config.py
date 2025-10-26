"""
Configuration management for the Career Path Advisor application.
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Base configuration class."""

    # Flask Configuration
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    FLASK_ENV = os.environ.get('FLASK_ENV', 'development')
    FLASK_DEBUG = os.environ.get('FLASK_DEBUG', '1') == '1'

    # MongoDB Configuration
    MONGODB_URI = os.environ.get('MONGODB_URI') or 'mongodb://localhost:27017/career_advisor'
    MONGODB_DB = os.environ.get('MONGODB_DB') or 'career_advisor'

    # Job Market Trends Configuration
    JOB_TRENDS_API_KEY = os.environ.get('JOB_TRENDS_API_KEY')
    JOB_TRENDS_PROVIDER = os.environ.get('JOB_TRENDS_PROVIDER', 'mock')

    # Logging Configuration
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    LOG_FILE = os.environ.get('LOG_FILE', 'logs/app.log')

    # Application Settings
    MAX_RECOMMENDATIONS = int(os.environ.get('MAX_RECOMMENDATIONS', '10'))
    SIMILARITY_THRESHOLD = float(os.environ.get('SIMILARITY_THRESHOLD', '0.3'))
    SKILL_MATCH_WEIGHT = float(os.environ.get('SKILL_MATCH_WEIGHT', '0.4'))
    INTEREST_MATCH_WEIGHT = float(os.environ.get('INTEREST_MATCH_WEIGHT', '0.3'))
    MARKET_TREND_WEIGHT = float(os.environ.get('MARKET_TREND_WEIGHT', '0.3'))

    # Development Settings
    RELOAD_ON_CHANGE = os.environ.get('RELOAD_ON_CHANGE', 'true').lower() == 'true'
    ENABLE_DEBUG_TOOLBAR = os.environ.get('ENABLE_DEBUG_TOOLBAR', 'false').lower() == 'true'


class DevelopmentConfig(Config):
    """Development configuration."""

    DEBUG = True
    TESTING = False


class TestingConfig(Config):
    """Testing configuration."""

    DEBUG = False
    TESTING = True
    MONGODB_URI = 'mongodb://localhost:27017/career_advisor_test'
    WTF_CSRF_ENABLED = False


class ProductionConfig(Config):
    """Production configuration."""

    DEBUG = False
    TESTING = False

    # Ensure HTTPS in production
    @classmethod
    def init_app(cls, app):
        # Handle proxy server headers
        from werkzeug.middleware.proxy_fix import ProxyFix
        app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
