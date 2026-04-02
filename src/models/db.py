"""
Database configuration and initialization for the Career Path Advisor.

This module handles database setup, connection, and initialization.
"""

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from typing import Optional
import os

# Initialize SQLAlchemy
db = SQLAlchemy()

# Initialize Flask-Migrate
migrate = Migrate()

def init_db(app):
    """Initialize the database with the Flask app."""
    db.init_app(app)
    migrate.init_app(app, db)

    # Create tables if they don't exist
    with app.app_context():
        db.create_all()
        app.logger.info('Database initialized successfully')

def get_db_url() -> str:
    """Get database URL from environment or use default."""
    return os.environ.get('DATABASE_URL', 'sqlite:///career_advisor.db')

def reset_db(app):
    """Reset the database (drop all tables and recreate)."""
    with app.app_context():
        db.drop_all()
        db.create_all()
        app.logger.info('Database reset successfully')

def seed_db(app):
    """Seed the database with initial data."""
    from .models import Career, Skill, LearningResource, User, JobTrend

    with app.app_context():
        # Check if data already exists
        if Career.query.first():
            app.logger.info('Database already seeded, skipping...')
            return

        # Create sample careers
        careers = [
            Career(
                title='Data Scientist',
                description='Analyze complex data to help organizations make better decisions.',
                required_skills=['python', 'machine learning', 'statistics', 'sql'],
                salary_range='$80,000 - $150,000',
                growth_potential='High',
                job_outlook='Excellent'
            ),
            Career(
                title='Software Engineer',
                description='Design, develop, and maintain software applications.',
                required_skills=['programming', 'problem solving', 'algorithms', 'data structures'],
                salary_range='$70,000 - $140,000',
                growth_potential='High',
                job_outlook='Excellent'
            ),
            Career(
                title='Product Manager',
                description='Lead product development and strategy.',
                required_skills=['leadership', 'communication', 'strategy', 'market research'],
                salary_range='$90,000 - $160,000',
                growth_potential='High',
                job_outlook='Good'
            )
        ]

        for career in careers:
            db.session.add(career)

        # Create sample skills
        skills = [
            Skill(name='python', category='programming', description='Python programming language'),
            Skill(name='machine learning', category='ai', description='Machine learning algorithms and techniques'),
            Skill(name='statistics', category='mathematics', description='Statistical analysis and methods'),
            Skill(name='sql', category='database', description='Structured Query Language'),
            Skill(name='leadership', category='soft_skills', description='Team leadership and management'),
            Skill(name='communication', category='soft_skills', description='Effective communication skills')
        ]

        for skill in skills:
            db.session.add(skill)

        # Create sample learning resources
        resources = [
            LearningResource(
                title='Python for Beginners',
                description='Learn Python programming fundamentals',
                url='https://www.python.org/doc/tutorial/',
                resource_type='tutorial',
                difficulty_level='beginner',
                duration='2-4 weeks',
                cost='free',
                tags=['python', 'programming', 'beginner'],
                provider='Python.org'
            ),
            LearningResource(
                title='Machine Learning Basics',
                description='Introduction to machine learning concepts',
                url='https://www.coursera.org/learn/machine-learning',
                resource_type='course',
                difficulty_level='intermediate',
                duration='8-12 weeks',
                cost='freemium',
                tags=['machine learning', 'ai', 'data science'],
                provider='Coursera'
            )
        ]

        for resource in resources:
            db.session.add(resource)

        # Commit all changes
        try:
            db.session.commit()
            app.logger.info('Database seeded successfully')
        except Exception as e:
            db.session.rollback()
            app.logger.error(f'Error seeding database: {e}')
            raise
