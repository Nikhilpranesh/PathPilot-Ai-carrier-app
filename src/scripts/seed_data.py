#!/usr/bin/env python3
"""
Data seeding script for the Career Path Advisor.

This script populates the database with initial career data, skills, and learning resources.
It can be run multiple times safely (idempotent).
"""

import os
import sys
import argparse
import logging
from pathlib import Path
from datetime import datetime
import json
import csv

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from models.db import db, init_db, seed_db
from models.models import Career, Skill, LearningResource, User, JobTrend
from config import Config

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/seeding.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class DataSeeder:
    """Handles seeding the database with initial data."""

    def __init__(self, config: Config):
        self.config = config
        self.data_dir = Path("data")

        # Ensure data directory exists
        self.data_dir.mkdir(exist_ok=True)

    def seed_careers(self):
        """Seed careers data."""
        logger.info("Seeding careers...")

        careers_data = [
            {
                'title': 'Data Scientist',
                'description': 'Analyze complex data to help organizations make better decisions. Use statistical analysis, machine learning, and data visualization to extract insights from large datasets.',
                'required_skills': ['python', 'machine learning', 'statistics', 'sql', 'data visualization'],
                'salary_range': '$80,000 - $150,000',
                'growth_potential': 'High',
                'job_outlook': 'Excellent'
            },
            {
                'title': 'Software Engineer',
                'description': 'Design, develop, and maintain software applications. Write clean, efficient code and collaborate with cross-functional teams to deliver high-quality software solutions.',
                'required_skills': ['programming', 'problem solving', 'algorithms', 'data structures', 'version control'],
                'salary_range': '$70,000 - $140,000',
                'growth_potential': 'High',
                'job_outlook': 'Excellent'
            },
            {
                'title': 'Product Manager',
                'description': 'Lead product development and strategy. Define product vision, gather requirements, and work with engineering teams to deliver successful products.',
                'required_skills': ['leadership', 'communication', 'strategy', 'market research', 'project management'],
                'salary_range': '$90,000 - $160,000',
                'growth_potential': 'High',
                'job_outlook': 'Good'
            },
            {
                'title': 'UX Designer',
                'description': 'Create user-centered design solutions. Conduct user research, design interfaces, and ensure optimal user experience across digital products.',
                'required_skills': ['user research', 'wireframing', 'prototyping', 'design thinking', 'usability testing'],
                'salary_range': '$65,000 - $130,000',
                'growth_potential': 'High',
                'job_outlook': 'Good'
            },
            {
                'title': 'Data Analyst',
                'description': 'Collect, process, and analyze data to support business decisions. Create reports, dashboards, and insights to help organizations understand trends and patterns.',
                'required_skills': ['excel', 'sql', 'data analysis', 'statistics', 'reporting'],
                'salary_range': '$55,000 - $100,000',
                'growth_potential': 'Medium',
                'job_outlook': 'Good'
            },
            {
                'title': 'DevOps Engineer',
                'description': 'Automate and optimize software development and deployment processes. Manage infrastructure, implement CI/CD pipelines, and ensure system reliability.',
                'required_skills': ['linux', 'docker', 'kubernetes', 'aws', 'ci/cd'],
                'salary_range': '$75,000 - $140,000',
                'growth_potential': 'High',
                'job_outlook': 'Excellent'
            },
            {
                'title': 'Business Analyst',
                'description': 'Bridge the gap between business needs and technical solutions. Analyze business processes, gather requirements, and recommend improvements.',
                'required_skills': ['business analysis', 'requirements gathering', 'process modeling', 'stakeholder management'],
                'salary_range': '$60,000 - $110,000',
                'growth_potential': 'Medium',
                'job_outlook': 'Good'
            },
            {
                'title': 'Cybersecurity Analyst',
                'description': 'Protect organizations from cyber threats. Monitor security systems, investigate incidents, and implement security measures.',
                'required_skills': ['network security', 'incident response', 'penetration testing', 'security tools'],
                'salary_range': '$70,000 - $130,000',
                'growth_potential': 'High',
                'job_outlook': 'Excellent'
            },
            {
                'title': 'Marketing Manager',
                'description': 'Develop and execute marketing strategies. Manage campaigns, analyze performance, and drive brand awareness and customer engagement.',
                'required_skills': ['digital marketing', 'campaign management', 'analytics', 'content strategy'],
                'salary_range': '$65,000 - $120,000',
                'growth_potential': 'Medium',
                'job_outlook': 'Good'
            },
            {
                'title': 'AI/ML Engineer',
                'description': 'Build and deploy machine learning models. Develop AI solutions, optimize algorithms, and integrate ML systems into production.',
                'required_skills': ['machine learning', 'deep learning', 'python', 'tensorflow', 'mlops'],
                'salary_range': '$85,000 - $160,000',
                'growth_potential': 'Very High',
                'job_outlook': 'Excellent'
            }
        ]

        try:
            for career_data in careers_data:
                # Check if career already exists
                existing_career = Career.query.filter_by(title=career_data['title']).first()
                if existing_career:
                    logger.info(f"Career '{career_data['title']}' already exists, skipping...")
                    continue

                career = Career(**career_data)
                db.session.add(career)
                logger.info(f"Added career: {career_data['title']}")

            db.session.commit()
            logger.info(f"Successfully seeded {len(careers_data)} careers")
            return True

        except Exception as e:
            logger.error(f"Error seeding careers: {e}")
            db.session.rollback()
            return False

    def seed_skills(self):
        """Seed skills data."""
        logger.info("Seeding skills...")

        skills_data = [
            # Technical Skills
            {'name': 'python', 'category': 'programming', 'description': 'Python programming language'},
            {'name': 'java', 'category': 'programming', 'description': 'Java programming language'},
            {'name': 'javascript', 'category': 'programming', 'description': 'JavaScript programming language'},
            {'name': 'sql', 'category': 'database', 'description': 'Structured Query Language'},
            {'name': 'machine learning', 'category': 'ai', 'description': 'Machine learning algorithms and techniques'},
            {'name': 'data analysis', 'category': 'analytics', 'description': 'Data analysis and interpretation'},
            {'name': 'statistics', 'category': 'analytics', 'description': 'Statistical analysis and methods'},
            {'name': 'excel', 'category': 'tools', 'description': 'Microsoft Excel for data manipulation'},
            {'name': 'aws', 'category': 'cloud', 'description': 'Amazon Web Services cloud platform'},
            {'name': 'docker', 'category': 'devops', 'description': 'Containerization technology'},
            {'name': 'kubernetes', 'category': 'devops', 'description': 'Container orchestration platform'},
            {'name': 'git', 'category': 'tools', 'description': 'Version control system'},
            {'name': 'linux', 'category': 'operating_system', 'description': 'Linux operating system'},
            {'name': 'network security', 'category': 'security', 'description': 'Network security principles'},
            {'name': 'penetration testing', 'category': 'security', 'description': 'Security testing methodology'},

            # Soft Skills
            {'name': 'leadership', 'category': 'soft_skills', 'description': 'Leadership and team management'},
            {'name': 'communication', 'category': 'soft_skills', 'description': 'Effective communication skills'},
            {'name': 'problem solving', 'category': 'soft_skills', 'description': 'Analytical problem solving'},
            {'name': 'project management', 'category': 'soft_skills', 'description': 'Project planning and execution'},
            {'name': 'teamwork', 'category': 'soft_skills', 'description': 'Collaboration and team cooperation'},
            {'name': 'time management', 'category': 'soft_skills', 'description': 'Efficient time utilization'},
            {'name': 'critical thinking', 'category': 'soft_skills', 'description': 'Logical reasoning and analysis'},
            {'name': 'adaptability', 'category': 'soft_skills', 'description': 'Flexibility and change management'},
            {'name': 'creativity', 'category': 'soft_skills', 'description': 'Innovative thinking and design'},
            {'name': 'emotional intelligence', 'category': 'soft_skills', 'description': 'Understanding and managing emotions'}
        ]

        try:
            for skill_data in skills_data:
                # Check if skill already exists
                existing_skill = Skill.query.filter_by(name=skill_data['name']).first()
                if existing_skill:
                    logger.info(f"Skill '{skill_data['name']}' already exists, skipping...")
                    continue

                skill = Skill(**skill_data)
                db.session.add(skill)
                logger.info(f"Added skill: {skill_data['name']}")

            db.session.commit()
            logger.info(f"Successfully seeded {len(skills_data)} skills")
            return True

        except Exception as e:
            logger.error(f"Error seeding skills: {e}")
            db.session.rollback()
            return False

    def seed_learning_resources(self):
        """Seed learning resources data."""
        logger.info("Seeding learning resources...")

        resources_data = [
            {
                'title': 'Python for Beginners',
                'description': 'Learn Python programming fundamentals with hands-on exercises',
                'url': 'https://www.python.org/doc/tutorial/',
                'resource_type': 'tutorial',
                'difficulty_level': 'beginner',
                'duration': '2-4 weeks',
                'cost': 'free',
                'tags': ['python', 'programming', 'beginner'],
                'provider': 'Python.org'
            },
            {
                'title': 'Machine Learning Course',
                'description': 'Comprehensive introduction to machine learning concepts and algorithms',
                'url': 'https://www.coursera.org/learn/machine-learning',
                'resource_type': 'course',
                'difficulty_level': 'intermediate',
                'duration': '8-12 weeks',
                'cost': 'freemium',
                'tags': ['machine learning', 'ai', 'data science'],
                'provider': 'Coursera'
            },
            {
                'title': 'Data Analysis with Python',
                'description': 'Learn pandas, numpy, and matplotlib for data analysis',
                'url': 'https://www.datacamp.com/courses/intro-to-python-for-data-science',
                'resource_type': 'course',
                'difficulty_level': 'beginner',
                'duration': '4-6 weeks',
                'cost': 'freemium',
                'tags': ['python', 'pandas', 'data analysis'],
                'provider': 'DataCamp'
            },
            {
                'title': 'SQL Fundamentals',
                'description': 'Master SQL for database querying and management',
                'url': 'https://www.w3schools.com/sql/',
                'resource_type': 'tutorial',
                'difficulty_level': 'beginner',
                'duration': '1-2 weeks',
                'cost': 'free',
                'tags': ['sql', 'database', 'beginner'],
                'provider': 'W3Schools'
            },
            {
                'title': 'Statistics for Data Science',
                'description': 'Essential statistical concepts for data analysis and machine learning',
                'url': 'https://www.khanacademy.org/math/statistics-probability',
                'resource_type': 'course',
                'difficulty_level': 'intermediate',
                'duration': '6-8 weeks',
                'cost': 'free',
                'tags': ['statistics', 'data science', 'mathematics'],
                'provider': 'Khan Academy'
            },
            {
                'title': 'AWS Cloud Practitioner',
                'description': 'Learn AWS fundamentals and cloud computing concepts',
                'url': 'https://aws.amazon.com/training/',
                'resource_type': 'course',
                'difficulty_level': 'beginner',
                'duration': '4-6 weeks',
                'cost': 'paid',
                'tags': ['aws', 'cloud computing', 'beginner'],
                'provider': 'Amazon Web Services'
            },
            {
                'title': 'Docker Tutorial',
                'description': 'Containerization fundamentals with Docker',
                'url': 'https://docs.docker.com/get-started/',
                'resource_type': 'tutorial',
                'difficulty_level': 'intermediate',
                'duration': '2-3 weeks',
                'cost': 'free',
                'tags': ['docker', 'containerization', 'devops'],
                'provider': 'Docker Inc.'
            },
            {
                'title': 'Git and GitHub',
                'description': 'Version control with Git and collaboration on GitHub',
                'url': 'https://guides.github.com/',
                'resource_type': 'tutorial',
                'difficulty_level': 'beginner',
                'duration': '1-2 weeks',
                'cost': 'free',
                'tags': ['git', 'github', 'version control'],
                'provider': 'GitHub'
            },
            {
                'title': 'UX Design Principles',
                'description': 'User experience design fundamentals and best practices',
                'url': 'https://www.interaction-design.org/literature',
                'resource_type': 'course',
                'difficulty_level': 'beginner',
                'duration': '6-8 weeks',
                'cost': 'freemium',
                'tags': ['ux design', 'user experience', 'design thinking'],
                'provider': 'Interaction Design Foundation'
            },
            {
                'title': 'Cybersecurity Basics',
                'description': 'Introduction to cybersecurity concepts and practices',
                'url': 'https://www.cybrary.it/',
                'resource_type': 'course',
                'difficulty_level': 'beginner',
                'duration': '4-6 weeks',
                'cost': 'freemium',
                'tags': ['cybersecurity', 'security', 'beginner'],
                'provider': 'Cybrary'
            }
        ]

        try:
            for resource_data in resources_data:
                # Check if resource already exists
                existing_resource = LearningResource.query.filter_by(title=resource_data['title']).first()
                if existing_resource:
                    logger.info(f"Resource '{resource_data['title']}' already exists, skipping...")
                    continue

                resource = LearningResource(**resource_data)
                db.session.add(resource)
                logger.info(f"Added resource: {resource_data['title']}")

            db.session.commit()
            logger.info(f"Successfully seeded {len(resources_data)} learning resources")
            return True

        except Exception as e:
            logger.error(f"Error seeding learning resources: {e}")
            db.session.rollback()
            return False

    def seed_job_trends(self):
        """Seed job market trends data."""
        logger.info("Seeding job market trends...")

        try:
            # Get all careers
            careers = Career.query.all()

            for career in careers:
                # Check if trends already exist for this career
                existing_trends = JobTrend.query.filter_by(career_id=career.id).first()
                if existing_trends:
                    logger.info(f"Job trends for '{career.title}' already exist, skipping...")
                    continue

                # Generate mock trend data
                trend_data = {
                    'career_id': career.id,
                    'demand_score': 0.8,  # Mock demand score
                    'growth_rate': 0.12,  # Mock growth rate
                    'job_postings': 5000,  # Mock job posting count
                    'salary_trend': 'increasing',
                    'market_status': 'stable'
                }

                trend = JobTrend(**trend_data)
                db.session.add(trend)
                logger.info(f"Added job trends for: {career.title}")

            db.session.commit()
            logger.info(f"Successfully seeded job trends for {len(careers)} careers")
            return True

        except Exception as e:
            logger.error(f"Error seeding job trends: {e}")
            db.session.rollback()
            return False

    def export_to_csv(self):
        """Export seeded data to CSV files for backup/reference."""
        logger.info("Exporting data to CSV files...")

        try:
            # Export careers
            careers = Career.query.all()
            careers_file = self.data_dir / "careers.csv"
            with open(careers_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['id', 'title', 'description', 'required_skills', 'salary_range', 'growth_potential', 'job_outlook'])
                for career in careers:
                    writer.writerow([
                        career.id,
                        career.title,
                        career.description,
                        ', '.join(career.required_skills) if career.required_skills else '',
                        career.salary_range,
                        career.growth_potential,
                        career.job_outlook
                    ])

            # Export skills
            skills = Skill.query.all()
            skills_file = self.data_dir / "skills.csv"
            with open(skills_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['id', 'name', 'category', 'description'])
                for skill in skills:
                    writer.writerow([skill.id, skill.name, skill.category, skill.description])

            # Export learning resources
            resources = LearningResource.query.all()
            resources_file = self.data_dir / "resources.csv"
            with open(resources_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['id', 'title', 'description', 'url', 'resource_type', 'difficulty_level', 'cost', 'provider'])
                for resource in resources:
                    writer.writerow([
                        resource.id,
                        resource.title,
                        resource.description,
                        resource.url,
                        resource.resource_type,
                        resource.difficulty_level,
                        resource.cost,
                        resource.provider
                    ])

            logger.info("Data exported to CSV files successfully")
            return True

        except Exception as e:
            logger.error(f"Error exporting data to CSV: {e}")
            return False

    def run_seeding(self):
        """Run the complete data seeding pipeline."""
        logger.info("Starting data seeding pipeline...")

        try:
            # Seed all data types
            if not self.seed_careers():
                return False

            if not self.seed_skills():
                return False

            if not self.seed_learning_resources():
                return False

            if not self.seed_job_trends():
                return False

            # Export to CSV
            self.export_to_csv()

            logger.info("Data seeding pipeline completed successfully!")
            return True

        except Exception as e:
            logger.error(f"Seeding pipeline failed: {e}")
            return False

def main():
    """Main function for command-line execution."""
    parser = argparse.ArgumentParser(description='Seed database with initial data for Career Path Advisor')
    parser.add_argument('--config', default='development', choices=['development', 'production', 'testing'],
                       help='Configuration environment (default: development)')
    parser.add_argument('--export-only', action='store_true', help='Only export existing data to CSV')
    parser.add_argument('--force', action='store_true', help='Force reseeding (clear existing data)')

    args = parser.parse_args()

    try:
        # Load configuration
        if args.config == 'development':
            config = Config()
        elif args.config == 'production':
            from config import ProductionConfig
            config = ProductionConfig()
        elif args.config == 'testing':
            from config import TestingConfig
            config = TestingConfig()

        # Initialize database
        from app import create_app
        app = create_app(config)

        with app.app_context():
            init_db(app)

            if args.export_only:
                logger.info("Exporting existing data to CSV...")
                seeder = DataSeeder(config)
                success = seeder.export_to_csv()
                return 0 if success else 1

            if args.force:
                logger.warning("Force flag set - clearing existing data...")
                # Clear existing data
                JobTrend.query.delete()
                LearningResource.query.delete()
                Skill.query.delete()
                Career.query.delete()
                db.session.commit()
                logger.info("Existing data cleared")

            # Run seeding
            seeder = DataSeeder(config)
            success = seeder.run_seeding()

            return 0 if success else 1

    except Exception as e:
        logger.error(f"Seeding failed: {e}")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
