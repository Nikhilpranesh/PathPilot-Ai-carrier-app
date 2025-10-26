"""
Career recommendation engine for the Career Path Advisor.

This module combines text processing, skill extraction, vectorization,
and job market trends to provide personalized career recommendations.
"""

import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime

from .text_cleaning import process_text
from .skill_extraction import skill_extractor
from .vectorizers import career_vectorizer
from .utils import calculate_similarity_score, validate_input_data
from .job_trends.service import JobTrendsService


@dataclass
class CareerRecommendation:
    """Data class for career recommendations."""

    career_id: int
    career_title: str
    career_description: str
    similarity_score: float
    skill_match_score: float
    interest_match_score: float
    market_trend_score: float
    overall_score: float
    matching_skills: List[str]
    missing_skills: List[str]
    learning_resources: List[Dict[str, str]]
    market_demand: str
    salary_range: Optional[str] = None
    growth_potential: Optional[str] = None


class CareerRecommender:
    """Main career recommendation engine."""

    def __init__(self, vectorizer=None, job_trends_service=None):
        """
        Initialize the career recommender.

        Args:
            vectorizer: Vectorizer instance to use
            job_trends_service: Job trends service instance
        """
        self.vectorizer = vectorizer or career_vectorizer
        self.job_trends_service = job_trends_service or JobTrendsService()

        # Configuration
        self.skill_match_weight = 0.4
        self.interest_match_weight = 0.3
        self.market_trend_weight = 0.3
        self.min_similarity_threshold = 0.1
        self.max_recommendations = 10

    def get_recommendations(self, user_data: Dict[str, Any]) -> List[CareerRecommendation]:
        """
        Get career recommendations for a user.

        Args:
            user_data: Dictionary containing user information
                - skills: List of user skills
                - interests: List of user interests
                - academic_background: User's academic background
                - experience_level: User's experience level

        Returns:
            List of career recommendations
        """
        # Validate and clean input data
        validated_data = validate_input_data(user_data)

        # Extract skills from text if not provided
        if not validated_data.get('skills'):
            # Extract skills from academic background and interests
            text_for_skills = ' '.join([
                validated_data.get('academic_background', ''),
                ' '.join(validated_data.get('interests', []))
            ])
            extracted_skills = skill_extractor.extract_skills_from_text(text_for_skills)
            validated_data['skills'] = extracted_skills.get('technical', [])

        # Vectorize user inputs
        user_skills_vector = self.vectorizer.vectorize_skills(validated_data.get('skills', []))
        user_interests_vector = self.vectorizer.vectorize_interests(validated_data.get('interests', []))

        # Combine user vectors (weighted average)
        user_vector = self._combine_vectors(
            user_skills_vector,
            user_interests_vector,
            skills_weight=0.7,
            interests_weight=0.3
        )

        # Find similar careers
        similar_careers = self.vectorizer.find_most_similar_careers(
            user_vector,
            top_k=self.max_recommendations * 2,  # Get more for filtering
            threshold=self.min_similarity_threshold
        )

        # Get detailed recommendations
        recommendations = []
        for career_id, similarity_score in similar_careers:
            recommendation = self._create_recommendation(
                career_id=career_id,
                user_data=validated_data,
                user_vector=user_vector,
                similarity_score=similarity_score
            )

            if recommendation:
                recommendations.append(recommendation)

                # Stop if we have enough high-quality recommendations
                if len(recommendations) >= self.max_recommendations:
                    break

        # Sort by overall score
        recommendations.sort(key=lambda x: x.overall_score, reverse=True)

        return recommendations[:self.max_recommendations]

    def _combine_vectors(self, skills_vector: np.ndarray,
                         interests_vector: np.ndarray,
                         skills_weight: float = 0.7,
                         interests_weight: float = 0.3) -> np.ndarray:
        """
        Combine skills and interests vectors with weights.

        Args:
            skills_vector: Skills vector
            interests_vector: Interests vector
            skills_weight: Weight for skills vector
            interests_weight: Weight for interests vector

        Returns:
            Combined vector
        """
        # Ensure vectors have the same shape
        if skills_vector.shape != interests_vector.shape:
            # Pad or truncate to match
            min_length = min(len(skills_vector), len(interests_vector))
            skills_vector = skills_vector[:min_length]
            interests_vector = interests_vector[:min_length]

        # Weighted combination
        combined = (skills_weight * skills_vector +
                   interests_weight * interests_vector)

        # Normalize
        norm = np.linalg.norm(combined)
        if norm > 0:
            combined = combined / norm

        return combined

    def _create_recommendation(self, career_id: int,
                              user_data: Dict[str, Any],
                              user_vector: np.ndarray,
                              similarity_score: float) -> Optional[CareerRecommendation]:
        """
        Create a detailed career recommendation.

        Args:
            career_id: Career ID
            user_data: Validated user data
            user_vector: User's combined vector
            similarity_score: Similarity score

        Returns:
            Career recommendation or None if creation fails
        """
        try:
            # Get career information (this would come from database)
            career_info = self._get_career_info(career_id)
            if not career_info:
                return None

            # Calculate skill match score
            skill_match_score = self._calculate_skill_match(
                user_data.get('skills', []),
                career_info.get('required_skills', [])
            )

            # Calculate interest match score
            interest_match_score = self._calculate_interest_match(
                user_data.get('interests', []),
                career_info.get('description', '')
            )

            # Get market trend score
            market_trend_score = self._get_market_trend_score(career_info.get('title', ''))

            # Calculate overall score
            overall_score = self._calculate_overall_score(
                similarity_score,
                skill_match_score,
                interest_match_score,
                market_trend_score
            )

            # Get matching and missing skills
            matching_skills, missing_skills = self._analyze_skills(
                user_data.get('skills', []),
                career_info.get('required_skills', [])
            )

            # Get learning resources for missing skills
            learning_resources = self._get_learning_resources(missing_skills)

            # Create recommendation
            recommendation = CareerRecommendation(
                career_id=career_id,
                career_title=career_info.get('title', ''),
                career_description=career_info.get('description', ''),
                similarity_score=similarity_score,
                skill_match_score=skill_match_score,
                interest_match_score=interest_match_score,
                market_trend_score=market_trend_score,
                overall_score=overall_score,
                matching_skills=matching_skills,
                missing_skills=missing_skills,
                learning_resources=learning_resources,
                market_demand=self._get_market_demand(market_trend_score),
                salary_range=career_info.get('salary_range'),
                growth_potential=career_info.get('growth_potential')
            )

            return recommendation

        except Exception as e:
            print(f"Error creating recommendation for career {career_id}: {e}")
            return None

    def _calculate_skill_match(self, user_skills: List[str],
                              required_skills: List[str]) -> float:
        """
        Calculate skill match score.

        Args:
            user_skills: User's skills
            required_skills: Required skills for the career

        Returns:
            Skill match score between 0 and 1
        """
        return skill_extractor.calculate_skill_match_score(user_skills, required_skills)

    def _calculate_interest_match(self, user_interests: List[str],
                                 career_description: str) -> float:
        """
        Calculate interest match score.

        Args:
            user_interests: User's interests
            career_description: Career description

        Returns:
            Interest match score between 0 and 1
        """
        if not user_interests or not career_description:
            return 0.0

        # Vectorize interests and career description
        interests_vector = self.vectorizer.vectorize_interests(user_interests)
        career_vector = self.vectorizer.vectorize_text(career_description)

        # Calculate similarity
        similarity = self.vectorizer.calculate_similarity(interests_vector, career_vector)

        return similarity

    def _get_market_trend_score(self, career_title: str) -> float:
        """
        Get market trend score for a career.

        Args:
            career_title: Career title

        Returns:
            Market trend score between 0 and 1
        """
        try:
            trend_data = self.job_trends_service.get_career_trends(career_title)
            return trend_data.get('demand_score', 0.5)
        except Exception as e:
            print(f"Error getting market trends for {career_title}: {e}")
            return 0.5  # Default neutral score

    def _calculate_overall_score(self, similarity_score: float,
                                skill_match_score: float,
                                interest_match_score: float,
                                market_trend_score: float) -> float:
        """
        Calculate overall recommendation score.

        Args:
            similarity_score: Text similarity score
            skill_match_score: Skill match score
            interest_match_score: Interest match score
            market_trend_score: Market trend score

        Returns:
            Overall score between 0 and 1
        """
        # Weighted combination of all scores
        overall_score = (
            self.skill_match_weight * skill_match_score +
            self.interest_match_weight * interest_match_score +
            self.market_trend_weight * market_trend_score
        )

        # Boost score based on similarity (but don't let it dominate)
        similarity_boost = min(0.2, similarity_score * 0.1)
        overall_score += similarity_boost

        return min(1.0, overall_score)

    def _analyze_skills(self, user_skills: List[str],
                        required_skills: List[str]) -> Tuple[List[str], List[str]]:
        """
        Analyze skills to find matches and gaps.

        Args:
            user_skills: User's skills
            required_skills: Required skills for the career

        Returns:
            Tuple of (matching_skills, missing_skills)
        """
        user_skills_set = {skill.lower() for skill in user_skills}
        required_skills_set = {skill.lower() for skill in required_skills}

        matching_skills = list(user_skills_set.intersection(required_skills_set))
        missing_skills = list(required_skills_set - user_skills_set)

        return matching_skills, missing_skills

    def _get_learning_resources(self, missing_skills: List[str]) -> List[Dict[str, str]]:
        """
        Get learning resources for missing skills.

        Args:
            missing_skills: List of missing skills

        Returns:
            List of learning resource dictionaries
        """
        # This would typically query a database or external API
        # For now, return mock data
        resources = []

        for skill in missing_skills[:5]:  # Limit to 5 resources
            resources.append({
                'title': f'Learn {skill.title()}',
                'url': f'https://example.com/learn-{skill.lower().replace(" ", "-")}',
                'type': 'free_course',
                'description': f'Free online course to learn {skill}'
            })

        return resources

    def _get_market_demand(self, market_trend_score: float) -> str:
        """
        Convert market trend score to demand description.

        Args:
            market_trend_score: Market trend score

        Returns:
            Market demand description
        """
        if market_trend_score >= 0.8:
            return "High Demand"
        elif market_trend_score >= 0.6:
            return "Growing Demand"
        elif market_trend_score >= 0.4:
            return "Stable Demand"
        elif market_trend_score >= 0.2:
            return "Declining Demand"
        else:
            return "Low Demand"

    def _get_career_info(self, career_id: int) -> Optional[Dict[str, Any]]:
        """
        Get career information from database.

        Args:
            career_id: Career ID

        Returns:
            Career information dictionary or None
        """
        # This would typically query the database
        # For now, return mock data
        mock_careers = {
            1: {
                'title': 'Data Scientist',
                'description': 'Analyze complex data to help organizations make better decisions',
                'required_skills': ['python', 'machine learning', 'statistics', 'sql'],
                'salary_range': '$80,000 - $150,000',
                'growth_potential': 'High'
            },
            2: {
                'title': 'Software Engineer',
                'description': 'Design, develop, and maintain software applications',
                'required_skills': ['programming', 'problem solving', 'algorithms'],
                'salary_range': '$70,000 - $140,000',
                'growth_potential': 'High'
            }
        }

        return mock_careers.get(career_id)

    def update_weights(self, skill_weight: float = None,
                      interest_weight: float = None,
                      market_weight: float = None) -> None:
        """
        Update recommendation weights.

        Args:
            skill_weight: New skill match weight
            interest_weight: New interest match weight
            market_weight: New market trend weight
        """
        if skill_weight is not None:
            self.skill_match_weight = skill_weight
        if interest_weight is not None:
            self.interest_match_weight = interest_weight
        if market_weight is not None:
            self.market_trend_weight = market_weight

        # Ensure weights sum to 1
        total_weight = (self.skill_match_weight +
                       self.interest_match_weight +
                       self.market_trend_weight)

        if total_weight > 0:
            self.skill_match_weight /= total_weight
            self.interest_match_weight /= total_weight
            self.market_trend_weight /= total_weight


# Global instance
career_recommender = CareerRecommender()
