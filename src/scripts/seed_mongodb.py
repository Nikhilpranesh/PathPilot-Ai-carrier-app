#!/usr/bin/env python3
"""
MongoDB data seeding script for the Career Path Advisor.
"""

import os
import sys
import logging
import json
from pathlib import Path
from datetime import datetime, UTC
from bson import ObjectId

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from models.mongodb import init_mongodb, get_collection
from config import Config

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MongoDBSeeder:
    """MongoDB data seeder for populating collections."""

    def __init__(self):
        self.db = None

    def seed_careers(self):
        """Seed careers collection with sample data."""
        try:
            careers_collection = get_collection('careers')
            
            # Clear existing careers to avoid duplicates
            careers_collection.delete_many({})

            careers_data = [
                {
                    'title': 'Data Scientist',
                    'description': 'Analyze complex data to help organizations make better decisions using machine learning and statistical analysis.',
                    'category': 'Technology',
                    'required_skills': ['python', 'machine learning', 'statistics', 'sql', 'data analysis'],
                    'preferred_skills': ['deep learning', 'big data', 'cloud computing', 'nlp'],
                    'soft_skills': ['problem solving', 'communication', 'critical thinking', 'teamwork'],
                    'salary_range': {'min': 80000, 'max': 150000, 'currency': 'USD'},
                    'growth_potential': 'high',
                    'job_outlook': 'excellent',
                    'future_scope': 'High demand expected to continue with AI/ML growth and increasing data generation.',
                    'market_demand_score': 85.5,
                    'created_at': datetime.now(UTC),
                    'updated_at': datetime.now(UTC)
                },
                {
                    'title': 'Software Engineer',
                    'description': 'Design, develop, and maintain software applications and systems.',
                    'category': 'Technology',
                    'required_skills': ['programming', 'algorithms', 'data structures', 'software design'],
                    'preferred_skills': ['python', 'java', 'javascript', 'cloud platforms'],
                    'soft_skills': ['problem solving', 'communication', 'collaboration', 'time management'],
                    'salary_range': {'min': 70000, 'max': 130000, 'currency': 'USD'},
                    'growth_potential': 'high',
                    'job_outlook': 'excellent',
                    'future_scope': 'Strong demand across all industries as software becomes more critical.',
                    'market_demand_score': 88.2,
                    'created_at': datetime.now(UTC),
                    'updated_at': datetime.now(UTC)
                },
                {
                    'title': 'Data Analyst',
                    'description': 'Collect, process, and analyze data to support business decisions and strategies.',
                    'category': 'Business',
                    'required_skills': ['data analysis', 'sql', 'excel', 'statistics', 'visualization'],
                    'preferred_skills': ['python', 'r', 'tableau', 'power bi'],
                    'soft_skills': ['analytical thinking', 'communication', 'attention to detail', 'business acumen'],
                    'salary_range': {'min': 55000, 'max': 95000, 'currency': 'USD'},
                    'growth_potential': 'medium',
                    'job_outlook': 'good',
                    'future_scope': 'Growing demand as organizations increasingly rely on data-driven decisions.',
                    'market_demand_score': 72.8,
                    'created_at': datetime.now(UTC),
                    'updated_at': datetime.now(UTC)
                },
                {
                    'title': 'UX/UI Designer',
                    'description': 'Create user-friendly and visually appealing digital interfaces and experiences.',
                    'category': 'Design',
                    'required_skills': ['user research', 'wireframing', 'prototyping', 'design tools'],
                    'preferred_skills': ['figma', 'sketch', 'adobe creative suite', 'user testing'],
                    'soft_skills': ['empathy', 'creativity', 'communication', 'user advocacy'],
                    'salary_range': {'min': 60000, 'max': 110000, 'currency': 'USD'},
                    'growth_potential': 'high',
                    'job_outlook': 'good',
                    'future_scope': 'Increasing importance as user experience becomes a key differentiator.',
                    'market_demand_score': 78.5,
                    'created_at': datetime.now(UTC),
                    'updated_at': datetime.now(UTC)
                },
                {
                    'title': 'Product Manager',
                    'description': 'Lead product development from conception to launch, ensuring market fit and user satisfaction.',
                    'category': 'Business',
                    'required_skills': ['product strategy', 'market research', 'agile methodologies', 'data analysis'],
                    'preferred_skills': ['user research', 'a/b testing', 'roadmapping', 'stakeholder management'],
                    'soft_skills': ['leadership', 'communication', 'strategic thinking', 'collaboration'],
                    'salary_range': {'min': 80000, 'max': 140000, 'currency': 'USD'},
                    'growth_potential': 'high',
                    'job_outlook': 'excellent',
                    'future_scope': 'High demand as companies focus on product-led growth strategies.',
                    'market_demand_score': 82.1,
                    'created_at': datetime.now(UTC),
                    'updated_at': datetime.now(UTC)
                }
            ]

            # Insert careers
            result = careers_collection.insert_many(careers_data)
            logger.info(f"Inserted {len(result.inserted_ids)} careers")

            return [str(id) for id in result.inserted_ids]

        except Exception as e:
            logger.error(f"Error seeding careers: {e}")
            raise

    def seed_learning_resources(self):
        """Seed learning resources collection with sample data."""
        try:
            resources_collection = get_collection('learning_resources')
            
            # Clear existing resources to avoid duplicates
            resources_collection.delete_many({})

            resources_data = [
                {
                    'title': 'Python for Data Science',
                    'description': 'Comprehensive course covering Python fundamentals for data analysis and machine learning.',
                    'url': 'https://www.coursera.org/learn/python-data-science',
                    'type': 'course',
                    'difficulty': 'beginner',
                    'cost': 'free',
                    'duration': '8 weeks',
                    'provider': 'Coursera',
                    'tags': ['python', 'data science', 'programming'],
                    'rating': 4.7,
                    'reviews_count': 15420,
                    'created_at': datetime.now(UTC),
                    'updated_at': datetime.now(UTC)
                },
                {
                    'title': 'Machine Learning Specialization',
                    'description': 'Learn machine learning algorithms and techniques from Stanford University.',
                    'url': 'https://www.coursera.org/specializations/machine-learning-introduction',
                    'type': 'course',
                    'difficulty': 'intermediate',
                    'cost': 'low',
                    'duration': '12 weeks',
                    'provider': 'Coursera',
                    'tags': ['machine learning', 'ai', 'statistics', 'python'],
                    'rating': 4.8,
                    'reviews_count': 8920,
                    'created_at': datetime.now(UTC),
                    'updated_at': datetime.now(UTC)
                },
                {
                    'title': 'SQL for Data Science',
                    'description': 'Master SQL for data analysis and database management.',
                    'url': 'https://www.datacamp.com/courses/intro-to-sql-for-data-science',
                    'type': 'course',
                    'difficulty': 'beginner',
                    'cost': 'medium',
                    'duration': '4 weeks',
                    'provider': 'DataCamp',
                    'tags': ['sql', 'database', 'data analysis'],
                    'rating': 4.6,
                    'reviews_count': 5670,
                    'created_at': datetime.now(UTC),
                    'updated_at': datetime.now(UTC)
                },
                {
                    'title': 'The Design of Everyday Things',
                    'description': 'Classic book on user experience design principles and human-centered design.',
                    'url': 'https://www.amazon.com/Design-Everyday-Things-Revised-Expanded/dp/0465050654',
                    'type': 'book',
                    'difficulty': 'intermediate',
                    'cost': 'low',
                    'provider': 'Basic Books',
                    'tags': ['ux design', 'design thinking', 'human factors'],
                    'rating': 4.5,
                    'reviews_count': 2340,
                    'created_at': datetime.now(UTC),
                    'updated_at': datetime.now(UTC)
                },
                {
                    'title': 'Agile Product Management',
                    'description': 'Learn agile methodologies and product management best practices.',
                    'url': 'https://www.udemy.com/course/agile-product-management/',
                    'type': 'course',
                    'difficulty': 'intermediate',
                    'cost': 'low',
                    'duration': '6 weeks',
                    'provider': 'Udemy',
                    'tags': ['product management', 'agile', 'scrum', 'leadership'],
                    'rating': 4.4,
                    'reviews_count': 3450,
                    'created_at': datetime.now(UTC),
                    'updated_at': datetime.now(UTC)
                }
            ]

            # Insert resources
            result = resources_collection.insert_many(resources_data)
            logger.info(f"Inserted {len(result.inserted_ids)} learning resources")

            return [str(id) for id in result.inserted_ids]

        except Exception as e:
            logger.error(f"Error seeding learning resources: {e}")
            raise

    def seed_job_trends(self, career_ids):
        """Seed job trends collection with sample data."""
        try:
            trends_collection = get_collection('job_trends')
            
            # Clear existing trends to avoid duplicates
            trends_collection.delete_many({})

            trends_data = []
            for career_id in career_ids:
                trends_data.append({
                    'career_id': ObjectId(career_id),
                    'date': datetime.now(UTC),
                    'demand_score': 75.0 + (hash(career_id) % 25),  # Random score between 75-100
                    'growth_rate': 5.0 + (hash(career_id) % 15),    # Random growth between 5-20%
                    'job_postings': 500 + (hash(career_id) % 1000), # Random postings between 500-1500
                    'salary_trend': 'increasing',
                    'market_status': 'growing',
                    'top_locations': ['San Francisco', 'New York', 'Seattle', 'Austin'],
                    'source': 'Mock Data',
                    'created_at': datetime.now(UTC)
                })

            # Insert trends
            result = trends_collection.insert_many(trends_data)
            logger.info(f"Inserted {len(result.inserted_ids)} job trends")

        except Exception as e:
            logger.error(f"Error seeding job trends: {e}")
            raise

    def seed_sample_users(self):
        """Seed users collection with sample data."""
        try:
            users_collection = get_collection('users')
            profiles_collection = get_collection('profiles')

            # Sample user data
            sample_users = [
                {
                    'username': 'john_doe',
                    'email': 'john.doe@example.com',
                    'password_hash': '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.s7m.',  # 'password123'
                    'first_name': 'John',
                    'last_name': 'Doe',
                    'is_active': True,
                    'is_verified': True,
                    'created_at': datetime.now(UTC),
                    'updated_at': datetime.now(UTC)
                },
                {
                    'username': 'jane_smith',
                    'email': 'jane.smith@example.com',
                    'password_hash': '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS.s7m.',  # 'password123'
                    'first_name': 'Jane',
                    'last_name': 'Smith',
                    'is_active': True,
                    'is_verified': True,
                    'created_at': datetime.now(UTC),
                    'updated_at': datetime.now(UTC)
                }
            ]

            # Check if users already exist and skip if they do
            user_ids = []
            for user_data in sample_users:
                existing_user = users_collection.find_one({'email': user_data['email']})
                if existing_user:
                    logger.info(f"User {user_data['email']} already exists, skipping...")
                    user_ids.append(existing_user['_id'])
                else:
                    result = users_collection.insert_one(user_data)
                    user_ids.append(result.inserted_id)
                    logger.info(f"Inserted user {user_data['email']}")
            
            logger.info(f"Processed {len(user_ids)} sample users")

            # Create profiles for users
            sample_profiles = [
                {
                    'user_id': user_ids[0],
                    'academic_background': 'Computer Science Bachelor\'s Degree',
                    'experience_level': 'intermediate',
                    'skills': ['python', 'machine learning', 'data analysis'],
                    'interests': ['artificial intelligence', 'data science', 'web development'],
                    'created_at': datetime.now(UTC),
                    'updated_at': datetime.now(UTC)
                },
                {
                    'user_id': user_ids[1],
                    'academic_background': 'Business Administration Master\'s Degree',
                    'experience_level': 'advanced',
                    'skills': ['product management', 'market research', 'data analysis'],
                    'interests': ['product strategy', 'user experience', 'business analytics'],
                    'created_at': datetime.now(UTC),
                    'updated_at': datetime.now(UTC)
                }
            ]

            # Check if profiles already exist
            profile_count = 0
            for profile_data in sample_profiles:
                existing_profile = profiles_collection.find_one({'user_id': profile_data['user_id']})
                if existing_profile:
                    logger.info(f"Profile for user {profile_data['user_id']} already exists, skipping...")
                else:
                    profiles_collection.insert_one(profile_data)
                    profile_count += 1
                    logger.info(f"Inserted profile for user {profile_data['user_id']}")
            
            logger.info(f"Processed {len(sample_profiles)} sample profiles")

        except Exception as e:
            logger.error(f"Error seeding sample users: {e}")
            raise

    def run_seeding(self):
        """Run the complete seeding process."""
        try:
            logger.info("Starting MongoDB seeding process...")

            # Seed careers first
            career_ids = self.seed_careers()

            # Seed learning resources
            self.seed_learning_resources()

            # Seed job trends (using career IDs)
            self.seed_job_trends(career_ids)

            # Seed sample users
            self.seed_sample_users()

            logger.info("MongoDB seeding completed successfully!")

        except Exception as e:
            logger.error(f"Seeding failed: {e}")
            raise

def main():
    """Main function to run the seeding process."""
    try:
        # Create Flask app context
        from flask import Flask
        app = Flask(__name__)
        app.config.from_object(Config)

        with app.app_context():
            # Initialize MongoDB
            init_mongodb(app)

            # Run seeding
            seeder = MongoDBSeeder()
            seeder.run_seeding()

        print("✅ MongoDB seeding completed successfully!")
        return 0

    except Exception as e:
        print(f"❌ MongoDB seeding failed: {e}")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
