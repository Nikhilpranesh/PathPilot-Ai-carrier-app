"""
Train the Machine Learning model for career recommendations.
Run this script to train and save the ML model.
"""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.core.ml_recommender import ml_recommender
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def main():
    """Train the ML model."""
    print("=" * 60)
    print("🤖 Training Machine Learning Career Recommendation Model")
    print("=" * 60)
    print()
    
    # Train the model
    logger.info("Starting model training...")
    ml_recommender.train_model()
    
    print()
    print("=" * 60)
    print("✅ Model Training Complete!")
    print("=" * 60)
    print()
    print(f"📊 Model Statistics:")
    print(f"   - Careers in dataset: {len(ml_recommender.career_data)}")
    print(f"   - Feature dimensions: {ml_recommender.career_vectors.shape}")
    print(f"   - Model saved to: {ml_recommender.model_path}")
    print()
    
    # Test the model
    print("🧪 Testing the model with sample data...")
    print()
    
    test_user = {
        'skills': ['python', 'machine learning', 'statistics'],
        'interests': ['data science', 'artificial intelligence'],
        'academic_background': 'computer science',
        'experience_level': 'intermediate'
    }
    
    recommendations = ml_recommender.get_recommendations(test_user)
    
    print(f"Test User Profile:")
    print(f"   Skills: {', '.join(test_user['skills'])}")
    print(f"   Interests: {', '.join(test_user['interests'])}")
    print(f"   Background: {test_user['academic_background']}")
    print(f"   Experience: {test_user['experience_level']}")
    print()
    
    print(f"Top 5 Recommendations:")
    for i, rec in enumerate(recommendations[:5], 1):
        print(f"\n{i}. {rec.career_title}")
        print(f"   Match Score: {rec.match_score:.1%}")
        print(f"   Skill Match: {rec.skill_match_score:.1%}")
        print(f"   Interest Match: {rec.interest_match_score:.1%}")
        print(f"   Matching Skills: {', '.join(rec.matching_skills)}")
    
    print()
    print("=" * 60)
    print("🎉 Model is ready to use!")
    print("=" * 60)
    print()
    print("Next steps:")
    print("1. Restart your Flask application: python run.py")
    print("2. The ML model will be automatically loaded")
    print("3. Test career recommendations at: http://127.0.0.1:5000")
    print()


if __name__ == '__main__':
    main()
