"""
WSGI entry point for the Career Path Advisor application.

This file is used by production servers like Gunicorn.
"""

from .app import create_app

app = create_app()

if __name__ == "__main__":
    app.run()
