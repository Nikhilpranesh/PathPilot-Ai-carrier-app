#!/usr/bin/env python3
"""
Test script to check career recommendations.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from core.ml_recommender import ml_recommender
from core.simple_recommender import SimpleCareerRecommender

def test_ml_recommender():
    """Test the ML recommender."""
    print("Testing ML Recommender...")

    # Sample user data
    user_data = {
        'skills': ['python', 'machine learning', 'data analysis'],
        'interests': ['data science', 'artificial intelligence'],
        'academic_background': 'Computer Science',
        'experience_level': 'intermediate'
    }

    try:
        # Ensure model is trained
        if not ml_recommender.is_trained:
            print("Training model...")
            ml_recommender.train_model()

        # Get recommendations
        recommendations = ml_recommender.get_recommendations(user_data)

        print(f"Found {len(recommendations)} recommendations:")
        for i, rec in enumerate(recommendations, 1):
            print(f"{i}. {rec.career_title} (Score: {rec.match_score:.2f})")

        return recommendations
    except Exception as e:
        print(f"Error with ML recommender: {e}")
        return []

def test_simple_recommender():
    """Test the simple recommender."""
    print("\nTesting Simple Recommender...")

    # Sample user data
    user_data = {
        'skills': ['python', 'machine learning', 'data analysis'],
        'interests': ['data science', 'artificial intelligence'],
        'academic_background': 'Computer Science',
        'experience_level': 'intermediate'
    }

    try:
        recommender = SimpleCareerRecommender()
        recommendations = recommender.get_recommendations(user_data)

        print(f"Found {len(recommendations)} recommendations:")
        for i, rec in enumerate(recommendations, 1):
            print(f"{i}. {rec.career_title} (Score: {rec.match_score:.2f})")

        return recommendations
    except Exception as e:
        print(f"Error with simple recommender: {e}")
        return []

if __name__ == "__main__":
    print("Career Recommendation Test")
    print("=" * 30)

    # Test both recommenders
    ml_recs = test_ml_recommender()
    simple_recs = test_simple_recommender()

    if not ml_recs and not simple_recs:
        print("\nNo recommendations found from either recommender!")
    else:
        print(f"\nML Recommender: {len(ml_recs)} recommendations")
        print(f"Simple Recommender: {len(simple_recs)} recommendations")
