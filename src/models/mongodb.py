"""
MongoDB database configuration and connection management.
"""

import os
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from flask import current_app
import logging

logger = logging.getLogger(__name__)

class MongoDB:
    """MongoDB connection manager."""

    def __init__(self, app=None):
        self.app = app
        self.client = None
        self.db = None
        self.is_connected = False

        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        """Initialize MongoDB connection with Flask app."""
        self.app = app

        try:
            # Get MongoDB configuration
            mongodb_uri = app.config.get('MONGODB_URI')
            mongodb_db = app.config.get('MONGODB_DB')

            if not mongodb_uri:
                logger.warning("MONGODB_URI not configured. MongoDB features will be disabled.")
                self.is_connected = False
                return

            # Create MongoDB client
            self.client = MongoClient(
                mongodb_uri,
                serverSelectionTimeoutMS=5000,
                connectTimeoutMS=5000,
                socketTimeoutMS=5000
            )

            # Test connection
            self.client.admin.command('ping')
            logger.info("MongoDB connection established successfully")

            # Get database
            self.db = self.client[mongodb_db]

            # Create indexes for better performance
            self._create_indexes()
            
            self.is_connected = True

        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            logger.warning(f"Failed to connect to MongoDB: {e}")
            logger.warning("Application will continue without MongoDB. Some features may be limited.")
            self.is_connected = False
            self.client = None
            self.db = None
        except Exception as e:
            logger.warning(f"Unexpected error during MongoDB initialization: {e}")
            logger.warning("Application will continue without MongoDB. Some features may be limited.")
            self.is_connected = False
            self.client = None
            self.db = None

    def _create_indexes(self):
        """Create database indexes for better performance."""
        try:
            # Users collection indexes
            self.db.users.create_index("email", unique=True)
            self.db.users.create_index("username", unique=True)

            # Profiles collection indexes
            self.db.profiles.create_index("user_id")
            self.db.profiles.create_index("skills")
            self.db.profiles.create_index("interests")

            # Careers collection indexes
            self.db.careers.create_index("title")
            self.db.careers.create_index("required_skills")
            self.db.careers.create_index("category")

            # Assessments collection indexes
            self.db.assessments.create_index("user_id")
            self.db.assessments.create_index("created_at")

            # Job trends collection indexes
            self.db.job_trends.create_index("career_id")
            self.db.job_trends.create_index("date")

            logger.info("MongoDB indexes created successfully")

        except Exception as e:
            logger.warning(f"Failed to create some indexes: {e}")

    def get_db(self):
        """Get the database instance."""
        if not self.is_connected:
            raise ConnectionError("MongoDB is not connected. Please check your connection settings.")
        return self.db

    def get_collection(self, collection_name):
        """Get a specific collection."""
        if not self.is_connected:
            raise ConnectionError("MongoDB is not connected. Please check your connection settings.")
        return self.db[collection_name]

    def close(self):
        """Close the MongoDB connection."""
        if self.client:
            self.client.close()
            logger.info("MongoDB connection closed")

# Global MongoDB instance
mongodb = MongoDB()

def init_mongodb(app):
    """Initialize MongoDB with Flask app."""
    mongodb.init_app(app)
    return mongodb

def get_db():
    """Get the database instance."""
    return mongodb.get_db()

def get_collection(collection_name):
    """Get a specific collection."""
    return mongodb.get_collection(collection_name)
