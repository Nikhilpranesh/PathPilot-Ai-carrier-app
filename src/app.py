"""
PathPilot - Career Guidance Platform

This module contains the Flask application factory and configuration.
"""

import os
from flask import Flask
from dotenv import load_dotenv

from .config import Config
from .core.logging_config import setup_logging
from .models.mongodb import init_mongodb, get_collection
from .core.vectorizers import career_vectorizer
from .api.routes import api_bp
from .web.routes import web_bp
from .auth.oauth_handler import oauth_handler


def create_app(config_class=Config):
    """
    Application factory function.

    Args:
        config_class: Configuration class to use

    Returns:
        Flask application instance
    """
    # Load environment variables
    load_dotenv()

    # Create Flask app
    app = Flask(__name__,
                template_folder='templates',
                static_folder='static')

    # Configure app
    app.config.from_object(config_class)

    # Setup logging
    setup_logging(app)

    # Initialize database
    init_mongodb(app)

    # Initialize OAuth handler
    oauth_handler.init_app(app)

    # Initialize vectorizer with career data
    init_vectorizer_with_data(app)

    # Register blueprints
    app.register_blueprint(api_bp, url_prefix='/api/v1')
    app.register_blueprint(web_bp)

    # Register template filters
    register_template_filters(app)

    # Register context processors
    register_context_processors(app)

    # Register error handlers
    register_error_handlers(app)

    # Register CLI commands
    register_cli_commands(app)

    return app


def init_vectorizer_with_data(app):
    """Initialize the vectorizer with career data from MongoDB."""
    try:
        with app.app_context():
            careers_collection = get_collection('careers')
            careers = list(careers_collection.find({}))

            if careers:
                career_descriptions = []
                career_ids = []

                for career in careers:
                    text = f"{career.get('title', '')} {career.get('description', '')} "
                    text += ' '.join(career.get('required_skills', []))
                    text += ' '.join(career.get('preferred_skills', []))

                    career_descriptions.append(text)
                    career_ids.append(str(career.get('_id')))

                career_vectorizer.fit_vectorizer(
                    career_descriptions=career_descriptions,
                    career_ids=career_ids,
                    max_features=5000,
                    min_df=1,
                    max_df=0.95
                )

                app.logger.info(f"Vectorizer initialized with {len(careers)} careers")
            else:
                app.logger.warning("No careers found in database. Vectorizer not initialized.")
    except Exception as e:
        app.logger.error(f"Error initializing vectorizer: {e}")


def register_template_filters(app):
    """Register custom Jinja2 template filters."""
    from datetime import datetime
    
    def datetimeformat(value, format='%B %d, %Y'):
        """Format a datetime object or string to a formatted string."""
        if value is None:
            return ''
        
        # If it's already a datetime object, format it
        if isinstance(value, datetime):
            return value.strftime(format)
        
        # If it's a string, try to parse it first
        if isinstance(value, str):
            try:
                # Try ISO format first
                dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
                return dt.strftime(format)
            except (ValueError, AttributeError):
                try:
                    # Try common datetime string format
                    dt = datetime.strptime(value, '%Y-%m-%d %H:%M:%S')
                    return dt.strftime(format)
                except (ValueError, AttributeError):
                    # If parsing fails, return the original string
                    return value
        
        return str(value)
    
    # Register the filter
    app.jinja_env.filters['datetimeformat'] = datetimeformat


def register_context_processors(app):
    """Register context processors to make variables available to all templates."""
    from .auth.auth_manager import auth_manager
    
    @app.context_processor
    def inject_current_user():
        """Make current_user available to all templates."""
        user_data = auth_manager.get_current_user()
        
        # Create a user object with is_authenticated property
        class CurrentUser:
            def __init__(self, user_data):
                self._data = user_data or {}
                self.is_authenticated = user_data is not None
            
            def __getattr__(self, name):
                return self._data.get(name, '')
            
            def __bool__(self):
                return self.is_authenticated
        
        return {'current_user': CurrentUser(user_data)}


def register_error_handlers(app):
    """Register error handlers for the application."""

    @app.errorhandler(404)
    def not_found_error(error):
        return {'error': 'Not found'}, 404

    @app.errorhandler(500)
    def internal_error(error):
        app.logger.error(f'Internal server error: {error}')
        return {'error': 'Internal server error'}, 500


def register_cli_commands(app):
    """Register CLI commands for the application."""

    @app.cli.command()
    def init_db_command():
        """Initialize the database."""
        init_mongodb(app)
        print('Database initialized.')

    @app.cli.command()
    def seed_db():
        """Seed the database with initial data."""
        from .scripts.seed_db import seed_database
        seed_database()
        print('Database seeded.')


# Create app instance for development
app = create_app()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
