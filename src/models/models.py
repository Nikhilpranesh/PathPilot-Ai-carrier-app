"""
SQLAlchemy models for the Career Path Advisor database.

This module defines all database tables and their relationships.
"""

from datetime import datetime
from typing import List, Optional
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, Boolean, ForeignKey, Table
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.dialects.postgresql import JSON
from .db import db

# Association tables for many-to-many relationships
career_skill_association = Table(
    'career_skill_association',
    db.metadata,
    Column('career_id', Integer, ForeignKey('careers.id'), primary_key=True),
    Column('skill_id', Integer, ForeignKey('skills.id'), primary_key=True)
)

career_resource_association = Table(
    'career_resource_association',
    db.metadata,
    Column('career_id', Integer, ForeignKey('careers.id'), primary_key=True),
    Column('resource_id', Integer, ForeignKey('learning_resources.id'), primary_key=True)
)

user_skill_association = Table(
    'user_skill_association',
    db.metadata,
    Column('user_id', Integer, ForeignKey('users.id'), primary_key=True),
    Column('skill_id', Integer, ForeignKey('skills.id'), primary_key=True)
)

class Career(db.Model):
    """Career model representing different career paths."""
    __tablename__ = 'careers'

    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False, unique=True)
    description = Column(Text, nullable=False)
    required_skills = Column(JSON, nullable=True)  # List of skill names
    salary_range = Column(String(100), nullable=True)
    growth_potential = Column(String(50), nullable=True)  # Low, Medium, High
    job_outlook = Column(String(50), nullable=True)  # Poor, Fair, Good, Excellent
    industry = Column(String(100), nullable=True)
    education_requirements = Column(String(200), nullable=True)
    experience_level = Column(String(50), nullable=True)  # Entry, Mid, Senior, Executive
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    skills = relationship('Skill', secondary=career_skill_association, back_populates='careers')
    resources = relationship('LearningResource', secondary=career_resource_association, back_populates='careers')
    job_trends = relationship('JobTrend', back_populates='career')

    def __repr__(self):
        return f'<Career {self.title}>'

    def to_dict(self):
        """Convert career to dictionary."""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'required_skills': self.required_skills or [],
            'salary_range': self.salary_range,
            'growth_potential': self.growth_potential,
            'job_outlook': self.job_outlook,
            'industry': self.industry,
            'education_requirements': self.education_requirements,
            'experience_level': self.experience_level,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class Skill(db.Model):
    """Skill model representing technical and soft skills."""
    __tablename__ = 'skills'

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False, unique=True)
    category = Column(String(50), nullable=False)  # programming, ai, soft_skills, etc.
    description = Column(Text, nullable=True)
    difficulty_level = Column(String(20), nullable=True)  # beginner, intermediate, advanced
    demand_score = Column(Float, nullable=True)  # 0.0 to 1.0
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    careers = relationship('Career', secondary=career_skill_association, back_populates='skills')
    users = relationship('User', secondary=user_skill_association, back_populates='skills')

    def __repr__(self):
        return f'<Skill {self.name}>'

    def to_dict(self):
        """Convert skill to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'category': self.category,
            'description': self.description,
            'difficulty_level': self.difficulty_level,
            'demand_score': self.demand_score,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class LearningResource(db.Model):
    """Learning resource model for courses, tutorials, etc."""
    __tablename__ = 'learning_resources'

    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    url = Column(String(500), nullable=False)
    resource_type = Column(String(50), nullable=False)  # course, tutorial, book, video, article
    difficulty_level = Column(String(20), nullable=False)  # beginner, intermediate, advanced
    duration = Column(String(100), nullable=True)  # estimated time to complete
    cost = Column(String(50), nullable=True)  # free, paid, freemium
    rating = Column(Float, nullable=True)  # 0.0 to 5.0
    tags = Column(JSON, nullable=True)  # List of tags
    provider = Column(String(100), nullable=True)
    last_updated = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    careers = relationship('Career', secondary=career_resource_association, back_populates='resources')

    def __repr__(self):
        return f'<LearningResource {self.title}>'

    def to_dict(self):
        """Convert resource to dictionary."""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'url': self.url,
            'resource_type': self.resource_type,
            'difficulty_level': self.difficulty_level,
            'duration': self.duration,
            'cost': self.cost,
            'rating': self.rating,
            'tags': self.tags or [],
            'provider': self.provider,
            'last_updated': self.last_updated.isoformat() if self.last_updated else None,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class User(db.Model):
    """User model for storing user information and preferences."""
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    username = Column(String(80), nullable=False, unique=True)
    email = Column(String(120), nullable=False, unique=True)
    password_hash = Column(String(255), nullable=False)
    first_name = Column(String(50), nullable=True)
    last_name = Column(String(50), nullable=True)
    academic_background = Column(Text, nullable=True)
    experience_level = Column(String(20), nullable=True)  # beginner, intermediate, advanced, expert
    interests = Column(JSON, nullable=True)  # List of interests
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)

    # Relationships
    skills = relationship('Skill', secondary=user_skill_association, back_populates='users')
    assessments = relationship('Assessment', back_populates='user')

    def __repr__(self):
        return f'<User {self.username}>'

    def to_dict(self):
        """Convert user to dictionary (excluding sensitive data)."""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'academic_background': self.academic_background,
            'experience_level': self.experience_level,
            'interests': self.interests or [],
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }

class Assessment(db.Model):
    """Assessment model for storing user career assessments."""
    __tablename__ = 'assessments'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    skills = Column(JSON, nullable=False)  # List of skills
    interests = Column(JSON, nullable=True)  # List of interests
    academic_background = Column(Text, nullable=True)
    experience_level = Column(String(20), nullable=True)
    recommendations = Column(JSON, nullable=True)  # List of career recommendations
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship('User', back_populates='assessments')

    def __repr__(self):
        return f'<Assessment {self.id} for User {self.user_id}>'

    def to_dict(self):
        """Convert assessment to dictionary."""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'skills': self.skills,
            'interests': self.interests or [],
            'academic_background': self.academic_background,
            'experience_level': self.experience_level,
            'recommendations': self.recommendations or [],
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class JobTrend(db.Model):
    """Job market trends model for storing career market data."""
    __tablename__ = 'job_trends'

    id = Column(Integer, primary_key=True)
    career_id = Column(Integer, ForeignKey('careers.id'), nullable=False)
    demand_score = Column(Float, nullable=False)  # 0.0 to 1.0
    growth_rate = Column(Float, nullable=True)  # Annual growth rate
    job_postings = Column(Integer, nullable=True)  # Number of active job postings
    salary_trend = Column(String(20), nullable=True)  # increasing, decreasing, stable
    market_status = Column(String(20), nullable=True)  # hot, warm, cold
    country = Column(String(10), nullable=True)  # Country code
    source = Column(String(100), nullable=True)  # Data source
    timestamp = Column(DateTime, default=datetime.utcnow)

    # Relationships
    career = relationship('Career', back_populates='job_trends')

    def __repr__(self):
        return f'<JobTrend {self.id} for Career {self.career_id}>'

    def to_dict(self):
        """Convert job trend to dictionary."""
        return {
            'id': self.id,
            'career_id': self.career_id,
            'demand_score': self.demand_score,
            'growth_rate': self.growth_rate,
            'job_postings': self.job_postings,
            'salary_trend': self.salary_trend,
            'market_status': self.market_status,
            'country': self.country,
            'source': self.source,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }

# Import all models to ensure they are registered with SQLAlchemy
__all__ = ['Career', 'Skill', 'LearningResource', 'User', 'Assessment', 'JobTrend']
