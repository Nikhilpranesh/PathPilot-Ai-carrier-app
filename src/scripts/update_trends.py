#!/usr/bin/env python3
"""
Job market trends update script for the Career Path Advisor.

This script fetches and updates job market trends data from external APIs
and updates the local database with current market information.
"""

import os
import sys
import argparse
import logging
from pathlib import Path
from datetime import datetime, timedelta
import json
import time

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.job_trends.service import JobTrendsService
from models.db import db, init_db
from models.models import Career, JobTrend
from config import Config

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/trends_update.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class TrendsUpdater:
    """Handles updating job market trends data."""

    def __init__(self, config: Config):
        self.config = config
        self.job_trends_service = JobTrendsService()
        self.update_count = 0
        self.error_count = 0

        # Ensure logs directory exists
        Path("logs").mkdir(exist_ok=True)

    def update_career_trends(self, career):
        """Update trends for a specific career."""
        try:
            logger.info(f"Updating trends for: {career.title}")

            # Get current trends from service
            trends = self.job_trends_service.get_career_trends(career.title)

            if not trends:
                logger.warning(f"No trends data received for {career.title}")
                return False

            # Check if trends already exist for this career
            existing_trends = JobTrend.query.filter_by(career_id=career.id).first()

            if existing_trends:
                # Update existing trends
                existing_trends.demand_score = trends.get('demand_score', 0.5)
                existing_trends.growth_rate = trends.get('growth_rate', 0.0)
                existing_trends.job_postings = trends.get('job_postings', 0)
                existing_trends.salary_trend = trends.get('salary_trend', 'stable')
                existing_trends.market_status = trends.get('market_status', 'stable')
                existing_trends.timestamp = datetime.utcnow()
                logger.info(f"Updated existing trends for {career.title}")
            else:
                # Create new trends
                new_trends = JobTrend(
                    career_id=career.id,
                    demand_score=trends.get('demand_score', 0.5),
                    growth_rate=trends.get('growth_rate', 0.0),
                    job_postings=trends.get('job_postings', 0),
                    salary_trend=trends.get('salary_trend', 'stable'),
                    market_status=trends.get('market_status', 'stable')
                )
                db.session.add(new_trends)
                logger.info(f"Created new trends for {career.title}")

            self.update_count += 1
            return True

        except Exception as e:
            logger.error(f"Error updating trends for {career.title}: {e}")
            self.error_count += 1
            return False

    def update_all_careers(self):
        """Update trends for all careers in the database."""
        logger.info("Starting trends update for all careers...")

        try:
            careers = Career.query.all()
            logger.info(f"Found {len(careers)} careers to update")

            for career in careers:
                self.update_career_trends(career)

                # Rate limiting to avoid overwhelming APIs
                time.sleep(0.5)

            # Commit all changes
            db.session.commit()
            logger.info(f"Trends update completed. Updated: {self.update_count}, Errors: {self.error_count}")

            return True

        except Exception as e:
            logger.error(f"Error updating all careers: {e}")
            db.session.rollback()
            return False

    def update_specific_careers(self, career_titles):
        """Update trends for specific careers."""
        logger.info(f"Starting trends update for specific careers: {career_titles}")

        try:
            for title in career_titles:
                career = Career.query.filter_by(title=title).first()
                if career:
                    self.update_career_trends(career)
                else:
                    logger.warning(f"Career not found: {title}")
                    self.error_count += 1

                # Rate limiting
                time.sleep(0.5)

            # Commit all changes
            db.session.commit()
            logger.info(f"Specific careers update completed. Updated: {self.update_count}, Errors: {self.error_count}")

            return True

        except Exception as e:
            logger.error(f"Error updating specific careers: {e}")
            db.session.rollback()
            return False

    def cleanup_old_trends(self, days_old=30):
        """Remove trends data older than specified days."""
        logger.info(f"Cleaning up trends older than {days_old} days...")

        try:
            cutoff_date = datetime.utcnow() - timedelta(days=days_old)
            old_trends = JobTrend.query.filter(JobTrend.timestamp < cutoff_date).all()

            if old_trends:
                for trend in old_trends:
                    db.session.delete(trend)

                db.session.commit()
                logger.info(f"Removed {len(old_trends)} old trends records")
            else:
                logger.info("No old trends to clean up")

            return True

        except Exception as e:
            logger.error(f"Error cleaning up old trends: {e}")
            db.session.rollback()
            return False

    def generate_trends_report(self):
        """Generate a report of current trends."""
        logger.info("Generating trends report...")

        try:
            trends = JobTrend.query.all()

            report_data = {
                'timestamp': datetime.utcnow().isoformat(),
                'total_careers_with_trends': len(trends),
                'career_trends': []
            }

            for trend in trends:
                career = Career.query.get(trend.career_id)
                if career:
                    report_data['career_trends'].append({
                        'career_title': career.title,
                        'demand_score': trend.demand_score,
                        'growth_rate': trend.growth_rate,
                        'job_postings': trend.job_postings,
                        'salary_trend': trend.salary_trend,
                        'market_status': trend.market_status,
                        'last_updated': trend.timestamp.isoformat()
                    })

            # Save report to file
            report_path = f"data/processed/trends_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            Path(report_path).parent.mkdir(parents=True, exist_ok=True)

            with open(report_path, 'w') as f:
                json.dump(report_data, f, indent=2)

            logger.info(f"Trends report saved to {report_path}")
            return True

        except Exception as e:
            logger.error(f"Error generating trends report: {e}")
            return False

    def run_update(self, career_titles=None, cleanup_old=True, generate_report=True):
        """Run the complete trends update process."""
        logger.info("Starting trends update process...")

        try:
            start_time = time.time()

            # Update trends
            if career_titles:
                success = self.update_specific_careers(career_titles)
            else:
                success = self.update_all_careers()

            if not success:
                return False

            # Cleanup old trends
            if cleanup_old:
                self.cleanup_old_trends()

            # Generate report
            if generate_report:
                self.generate_trends_report()

            end_time = time.time()
            duration = end_time - start_time

            logger.info(f"Trends update process completed in {duration:.2f} seconds")
            logger.info(f"Summary: Updated {self.update_count} careers, {self.error_count} errors")

            return True

        except Exception as e:
            logger.error(f"Trends update process failed: {e}")
            return False

def main():
    """Main function for command-line execution."""
    parser = argparse.ArgumentParser(description='Update job market trends for Career Path Advisor')
    parser.add_argument('--config', default='development', choices=['development', 'production', 'testing'],
                       help='Configuration environment (default: development)')
    parser.add_argument('--careers', nargs='+', help='Specific career titles to update')
    parser.add_argument('--no-cleanup', action='store_true', help='Skip cleanup of old trends')
    parser.add_argument('--no-report', action='store_true', help='Skip generation of trends report')
    parser.add_argument('--force', action='store_true', help='Force update even if recent data exists')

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

            # Run trends update
            updater = TrendsUpdater(config)
            success = updater.run_update(
                career_titles=args.careers,
                cleanup_old=not args.no_cleanup,
                generate_report=not args.no_report
            )

            return 0 if success else 1

    except Exception as e:
        logger.error(f"Trends update failed: {e}")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
