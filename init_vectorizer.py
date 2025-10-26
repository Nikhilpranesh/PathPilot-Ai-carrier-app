"""
Initialize the career vectorizer with data from MongoDB.
"""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
load_dotenv()

from src.app import create_app
from src.models.mongodb import get_collection
from src.core.vectorizers import career_vectorizer
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def init_vectorizer():
    """Initialize the vectorizer with career data from MongoDB."""
    try:
        # Initialize Flask app to set up MongoDB connection
        app = create_app()
        
        with app.app_context():
            # Get careers collection
            careers_collection = get_collection('careers')
            
            # Fetch all careers
            careers = list(careers_collection.find({}))
        
        if not careers:
            logger.error("No careers found in database. Please run seed_mongodb.py first.")
            return False
        
        logger.info(f"Found {len(careers)} careers in database")
        
        # Extract descriptions and IDs
        career_descriptions = []
        career_ids = []
        
        for career in careers:
            # Combine title, description, and skills for better vectorization
            text = f"{career.get('title', '')} {career.get('description', '')} "
            text += ' '.join(career.get('required_skills', []))
            text += ' '.join(career.get('preferred_skills', []))
            
            career_descriptions.append(text)
            career_ids.append(str(career.get('_id')))
        
        # Fit the vectorizer
        logger.info("Training vectorizer...")
        career_vectorizer.fit_vectorizer(
            career_descriptions=career_descriptions,
            career_ids=career_ids,
            max_features=5000,
            min_df=1,  # Lower threshold since we have limited data
            max_df=0.95
        )
        
        logger.info("✅ Vectorizer initialized successfully!")
        logger.info(f"   - Careers indexed: {len(career_ids)}")
        logger.info(f"   - Features extracted: {len(career_vectorizer.feature_names)}")
        
        return True
        
    except Exception as e:
        logger.error(f"Error initializing vectorizer: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = init_vectorizer()
    sys.exit(0 if success else 1)
