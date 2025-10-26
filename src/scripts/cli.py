#!/usr/bin/env python3
"""
Command Line Interface for the Career Path Advisor.

This script provides a command-line interface for various operations
including database management, model training, and data updates.
"""

import os
import sys
import argparse
import logging
from pathlib import Path
from datetime import datetime
import click

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from models.db import db, init_db, seed_db
from config import Config

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@click.group()
@click.option('--config', default='development',
              type=click.Choice(['development', 'production', 'testing']),
              help='Configuration environment')
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose logging')
@click.pass_context
def cli(ctx, config, verbose):
    """Career Path Advisor CLI - Manage your career recommendation system."""
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    ctx.ensure_object(dict)
    ctx.obj['config'] = config
    ctx.obj['verbose'] = verbose

@cli.group()
def db_manage():
    """Database management commands."""
    pass

@db_manage.command()
@click.pass_context
def init(ctx):
    """Initialize the database."""
    config = _get_config(ctx.obj['config'])

    try:
        from app import create_app
        app = create_app(config)

        with app.app_context():
            init_db(app)
            click.echo("✅ Database initialized successfully!")

    except Exception as e:
        click.echo(f"❌ Error initializing database: {e}")
        sys.exit(1)

@db_manage.command()
@click.pass_context
def seed(ctx):
    """Seed the database with initial data."""
    config = _get_config(ctx.obj['config'])

    try:
        from app import create_app
        app = create_app(config)

        with app.app_context():
            init_db(app)
            seed_db(app)
            click.echo("✅ Database seeded successfully!")

    except Exception as e:
        click.echo(f"❌ Error seeding database: {e}")
        sys.exit(1)

@db_manage.command()
@click.option('--force', is_flag=True, help='Force reset without confirmation')
@click.pass_context
def reset(ctx, force):
    """Reset the database (WARNING: This will delete all data)."""
    if not force:
        if not click.confirm("Are you sure you want to reset the database? This will delete ALL data."):
            click.echo("Database reset cancelled.")
            return

    config = _get_config(ctx.obj['config'])

    try:
        from app import create_app
        app = create_app(config)

        with app.app_context():
            # Drop all tables
            db.drop_all()
            click.echo("🗑️  All tables dropped.")

            # Recreate tables
            db.create_all()
            click.echo("✅ Database reset successfully!")

    except Exception as e:
        click.echo(f"❌ Error resetting database: {e}")
        sys.exit(1)

@cli.group()
def models():
    """Machine learning model management commands."""
    pass

@models.command()
@click.option('--force', is_flag=True, help='Force retraining even if models exist')
@click.option('--config', default='development',
              type=click.Choice(['development', 'production', 'testing']),
              help='Configuration environment')
@click.pass_context
def train(ctx, force, config):
    """Train the ML models."""
    try:
        from scripts.train_model import main as train_main

        # Set up arguments for train_model.py
        sys.argv = ['train_model.py']
        if force:
            sys.argv.append('--force')
        sys.argv.extend(['--config', config])

        # Run training
        exit_code = train_main()
        if exit_code == 0:
            click.echo("✅ Model training completed successfully!")
        else:
            click.echo("❌ Model training failed!")
            sys.exit(1)

    except Exception as e:
        click.echo(f"❌ Error training models: {e}")
        sys.exit(1)

@models.command()
@click.option('--config', default='development',
              type=click.Choice(['development', 'production', 'testing']),
              help='Configuration environment')
@click.pass_context
def evaluate(ctx, config):
    """Evaluate existing ML models."""
    try:
        from scripts.train_model import main as train_main

        # Set up arguments for train_model.py
        sys.argv = ['train_model.py', '--evaluate-only', '--config', config]

        # Run evaluation
        exit_code = train_main()
        if exit_code == 0:
            click.echo("✅ Model evaluation completed successfully!")
        else:
            click.echo("❌ Model evaluation failed!")
            sys.exit(1)

    except Exception as e:
        click.echo(f"❌ Error evaluating models: {e}")
        sys.exit(1)

@cli.group()
def data():
    """Data management commands."""
    pass

@data.command()
@click.option('--force', is_flag=True, help='Force reseeding (clear existing data)')
@click.option('--export-only', is_flag=True, help='Only export existing data to CSV')
@click.option('--config', default='development',
              type=click.Choice(['development', 'production', 'testing']),
              help='Configuration environment')
@click.pass_context
def seed_data(ctx, force, export_only, config):
    """Seed the database with initial data."""
    try:
        from scripts.seed_data import main as seed_main

        # Set up arguments for seed_data.py
        sys.argv = ['seed_data.py', '--config', config]
        if force:
            sys.argv.append('--force')
        if export_only:
            sys.argv.append('--export-only')

        # Run seeding
        exit_code = seed_main()
        if exit_code == 0:
            if export_only:
                click.echo("✅ Data export completed successfully!")
            else:
                click.echo("✅ Data seeding completed successfully!")
        else:
            click.echo("❌ Data seeding failed!")
            sys.exit(1)

    except Exception as e:
        click.echo(f"❌ Error seeding data: {e}")
        sys.exit(1)

@data.command()
@click.option('--careers', nargs='+', help='Specific career titles to update')
@click.option('--no-cleanup', is_flag=True, help='Skip cleanup of old trends')
@click.option('--no-report', is_flag=True, help='Skip generation of trends report')
@click.option('--config', default='development',
              type=click.Choice(['development', 'production', 'testing']),
              help='Configuration environment')
@click.pass_context
def update_trends(ctx, careers, no_cleanup, no_report, config):
    """Update job market trends data."""
    try:
        from scripts.update_trends import main as trends_main

        # Set up arguments for update_trends.py
        sys.argv = ['update_trends.py', '--config', config]
        if careers:
            sys.argv.extend(['--careers'] + careers)
        if no_cleanup:
            sys.argv.append('--no-cleanup')
        if no_report:
            sys.argv.append('--no-report')

        # Run trends update
        exit_code = trends_main()
        if exit_code == 0:
            click.echo("✅ Trends update completed successfully!")
        else:
            click.echo("❌ Trends update failed!")
            sys.exit(1)

    except Exception as e:
        click.echo(f"❌ Error updating trends: {e}")
        sys.exit(1)

@cli.group()
def server():
    """Server management commands."""
    pass

@server.command()
@click.option('--host', default='127.0.0.1', help='Host to bind to')
@click.option('--port', default=5000, help='Port to bind to')
@click.option('--debug', is_flag=True, help='Enable debug mode')
@click.option('--config', default='development',
              type=click.Choice(['development', 'production', 'testing']),
              help='Configuration environment')
@click.pass_context
def run(ctx, host, port, debug, config):
    """Run the Flask development server."""
    config_obj = _get_config(config)

    try:
        from app import create_app
        app = create_app(config_obj)

        if debug:
            app.config['DEBUG'] = True

        click.echo(f"🚀 Starting Career Path Advisor server on {host}:{port}")
        click.echo(f"📊 Environment: {config}")
        click.echo(f"🔧 Debug mode: {'enabled' if debug else 'disabled'}")
        click.echo("Press Ctrl+C to stop the server")

        app.run(host=host, port=port, debug=debug)

    except Exception as e:
        click.echo(f"❌ Error starting server: {e}")
        sys.exit(1)

@server.command()
@click.option('--workers', default=4, help='Number of worker processes')
@click.option('--bind', default='127.0.0.1:8000', help='Address to bind to')
@click.option('--config', default='production',
              type=click.Choice(['development', 'production', 'testing']),
              help='Configuration environment')
@click.pass_context
def gunicorn(ctx, workers, bind, config):
    """Run the production server with Gunicorn."""
    config_obj = _get_config(config)

    try:
        click.echo(f"🚀 Starting Career Path Advisor with Gunicorn")
        click.echo(f"📊 Environment: {config}")
        click.echo(f"👥 Workers: {workers}")
        click.echo(f"🔗 Binding to: {bind}")
        click.echo("Press Ctrl+C to stop the server")

        # Set environment variables
        os.environ['FLASK_ENV'] = config

        # Import and run gunicorn
        from gunicorn.app.wsgiapp import WSGIApplication

        class CareerAdvisorApplication(WSGIApplication):
            def init(self, parser, opts, args):
                self.cfg.set('bind', bind)
                self.cfg.set('workers', workers)
                self.cfg.set('worker_class', 'sync')
                self.cfg.set('timeout', 120)
                self.cfg.set('keepalive', 2)
                self.cfg.set('max_requests', 1000)
                self.cfg.set('max_requests_jitter', 100)
                self.cfg.set('preload_app', True)
                self.cfg.set('wsgi_app', 'src.wsgi:app')

        CareerAdvisorApplication().run()

    except Exception as e:
        click.echo(f"❌ Error starting Gunicorn server: {e}")
        sys.exit(1)

@cli.command()
@click.pass_context
def status(ctx):
    """Show system status and information."""
    config = _get_config(ctx.obj['config'])

    try:
        from app import create_app
        app = create_app(config)

        with app.app_context():
            click.echo("🔍 Career Path Advisor System Status")
            click.echo("=" * 50)

            # Database status
            try:
                db.engine.execute('SELECT 1')
                click.echo("✅ Database: Connected")
            except Exception:
                click.echo("❌ Database: Not connected")

            # Check models
            models_path = Path("models")
            if models_path.exists():
                model_files = list(models_path.glob("*.pkl"))
                click.echo(f"🤖 ML Models: {len(model_files)} found")
                for model_file in model_files:
                    click.echo(f"   - {model_file.name}")
            else:
                click.echo("🤖 ML Models: No models directory found")

            # Check data
            data_path = Path("data")
            if data_path.exists():
                data_files = list(data_path.rglob("*.csv")) + list(data_path.rglob("*.json"))
                click.echo(f"📊 Data Files: {len(data_files)} found")
            else:
                click.echo("📊 Data Files: No data directory found")

            # Configuration info
            click.echo(f"⚙️  Environment: {ctx.obj['config']}")
            click.echo(f"🔗 Database URL: {config.DATABASE_URL}")
            click.echo(f"📈 Job Trends Provider: {config.JOB_TRENDS_PROVIDER}")

    except Exception as e:
        click.echo(f"❌ Error checking status: {e}")
        sys.exit(1)

@cli.command()
@click.pass_context
def version(ctx):
    """Show version information."""
    click.echo("Career Path Advisor CLI")
    click.echo("Version: 0.1.0")
    click.echo("Python: " + sys.version)
    click.echo("Flask: " + _get_flask_version())

def _get_config(config_name):
    """Get configuration object by name."""
    if config_name == 'development':
        return Config()
    elif config_name == 'production':
        from config import ProductionConfig
        return ProductionConfig()
    elif config_name == 'testing':
        from config import TestingConfig
        return TestingConfig()
    else:
        return Config()

def _get_flask_version():
    """Get Flask version."""
    try:
        import flask
        return flask.__version__
    except ImportError:
        return "Not installed"

if __name__ == '__main__':
    cli()
