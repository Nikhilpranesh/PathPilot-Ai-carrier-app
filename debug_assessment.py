#!/usr/bin/env python3
"""
Debug script to check what's happening with the assessment form data.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from core.simple_recommender import SimpleCareerRecommender

def debug_assessment():
    """Debug the assessment process with various inputs."""
    recommender = SimpleCareerRecommender()

    # Test cases with different input combinations
    test_cases = [
        {
            'name': 'Minimal skills',
            'data': {
                'skills': ['python'],
                'interests': ['technology'],
                'academic_background': '',
                'experience_level': 'beginner'
            }
        },
        {
            'name': 'Medium skills',
            'data': {
                'skills': ['python', 'sql', 'data analysis'],
                'interests': ['data science', 'technology'],
                'academic_background': 'Computer Science',
                'experience_level': 'intermediate'
            }
        },
        {
            'name': 'Full skills',
            'data': {
                'skills': ['python', 'machine learning', 'statistics', 'sql', 'data analysis'],
                'interests': ['data science', 'artificial intelligence', 'problem solving', 'research'],
                'academic_background': 'Computer Science',
                'experience_level': 'intermediate'
            }
        },
        {
            'name': 'Web development focus',
            'data': {
                'skills': ['html', 'css', 'javascript', 'react'],
                'interests': ['web development', 'design'],
                'academic_background': 'Computer Science',
                'experience_level': 'beginner'
            }
        }
    ]

    print("Debugging Assessment Process")
    print("=" * 40)

    for i, test_case in enumerate(test_cases, 1):
        print(f"\nTest Case {i}: {test_case['name']}")
        print("-" * 30)
        print(f"Skills: {test_case['data']['skills']}")
        print(f"Interests: {test_case['data']['interests']}")

        try:
            recommendations = recommender.get_recommendations(test_case['data'])
            print(f"Recommendations found: {len(recommendations)}")

            for j, rec in enumerate(recommendations[:3], 1):  # Show top 3
                print(f"  {j}. {rec.career_title} (Score: {rec.match_score:.2f})")

        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    debug_assessment()
