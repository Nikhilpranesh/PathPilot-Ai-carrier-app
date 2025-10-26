"""
Tests for core functionality modules.
"""

import pytest
import numpy as np
from unittest.mock import Mock, patch

from src.core.text_cleaning import TextCleaner, text_cleaner
from src.core.skill_extraction import SkillExtractor, skill_extractor
from src.core.vectorizers import CareerVectorizer, career_vectorizer
from src.core.recommender import CareerRecommender, CareerRecommendation
from src.core.resources import ResourceManager, LearningResource, resource_manager


class TestTextCleaner:
    """Test TextCleaner class."""

    def test_clean_text(self):
        """Test text cleaning functionality."""
        text = "Hello World! This is a test. <html>tags</html> http://example.com"
        cleaned = text_cleaner.clean_text(text)
        assert "Hello World" in cleaned
        assert "<html>" not in cleaned
        assert "http://example.com" not in cleaned

    def test_tokenize_text(self):
        """Test text tokenization."""
        text = "Hello world, this is a test!"
        tokens = text_cleaner.tokenize_text(text)
        assert "Hello" in tokens
        assert "world" in tokens
        assert len(tokens) > 0

    def test_remove_stopwords(self):
        """Test stopword removal."""
        tokens = ["hello", "world", "the", "is", "test"]
        filtered = text_cleaner.remove_stopwords(tokens)
        assert "the" not in filtered
        assert "is" not in filtered
        assert "hello" in filtered
        assert "world" in filtered

    def test_process_text_pipeline(self):
        """Test complete text processing pipeline."""
        text = "Hello world! This is a test document."
        processed = text_cleaner.process_text(text)
        assert isinstance(processed, list)
        assert len(processed) > 0


class TestSkillExtractor:
    """Test SkillExtractor class."""

    def test_extract_skills_from_text(self):
        """Test skill extraction from text."""
        text = "I know Python and machine learning. I also have good communication skills."
        skills = skill_extractor.extract_skills_from_text(text)

        assert "technical" in skills
        assert "soft" in skills
        assert "python" in skills["technical"]
        assert "machine learning" in skills["technical"]
        assert "communication" in skills["soft"]

    def test_categorize_skills(self):
        """Test skill categorization."""
        skills = ["python", "leadership", "sql", "teamwork"]
        categorized = skill_extractor.categorize_skills(skills)

        assert "technical" in categorized
        assert "soft" in categorized
        assert "python" in categorized["technical"]
        assert "leadership" in categorized["soft"]

    def test_calculate_skill_match_score(self):
        """Test skill match score calculation."""
        user_skills = ["python", "sql", "machine learning"]
        required_skills = ["python", "sql", "statistics"]

        score = skill_extractor.calculate_skill_match_score(user_skills, required_skills)
        assert score == 2/3  # 2 out of 3 skills match


class TestCareerVectorizer:
    """Test CareerVectorizer class."""

    def test_fit_vectorizer(self):
        """Test vectorizer fitting."""
        descriptions = [
            "Data scientist role with Python and ML",
            "Software engineer with Java and algorithms",
            "Product manager with business skills"
        ]

        vectorizer = CareerVectorizer()
        vectorizer.fit_vectorizer(descriptions)

        assert vectorizer.vectorizer is not None
        assert vectorizer.feature_names is not None
        assert vectorizer.career_vectors is not None

    def test_vectorize_text(self):
        """Test text vectorization."""
        vectorizer = CareerVectorizer()
        descriptions = ["Python machine learning data science"]
        vectorizer.fit_vectorizer(descriptions)

        text = "Python programming"
        vector = vectorizer.vectorize_text(text)

        assert isinstance(vector, np.ndarray)
        assert vector.shape[0] > 0

    def test_calculate_similarity(self):
        """Test similarity calculation."""
        vectorizer = CareerVectorizer()
        vector1 = np.array([1, 0, 1, 0])
        vector2 = np.array([1, 0, 1, 0])

        similarity = vectorizer.calculate_similarity(vector1, vector2)
        assert similarity == 1.0

        vector3 = np.array([0, 1, 0, 1])
        similarity = vectorizer.calculate_similarity(vector1, vector3)
        assert similarity == 0.0


class TestCareerRecommender:
    """Test CareerRecommender class."""

    def test_get_recommendations(self):
        """Test career recommendations."""
        recommender = CareerRecommender()

        user_data = {
            "skills": ["python", "machine learning"],
            "interests": ["data science"],
            "academic_background": "computer science",
            "experience_level": "beginner"
        }

        recommendations = recommender.get_recommendations(user_data)

        assert isinstance(recommendations, list)
        # In mock mode, should return some recommendations
        assert len(recommendations) > 0

        for rec in recommendations:
            assert isinstance(rec, CareerRecommendation)
            assert hasattr(rec, 'career_title')
            assert hasattr(rec, 'overall_score')
            assert 0 <= rec.overall_score <= 1


class TestResourceManager:
    """Test ResourceManager class."""

    def test_get_resources_for_skills(self):
        """Test getting resources for specific skills."""
        skills = ["python", "machine learning"]
        resources = resource_manager.get_resources_for_skills(skills)

        assert isinstance(resources, list)
        # Should find resources for Python and ML
        assert len(resources) > 0

        for resource in resources:
            assert isinstance(resource, LearningResource)
            assert resource.tags is not None

    def test_search_resources(self):
        """Test resource search functionality."""
        query = "python"
        resources = resource_manager.search_resources(query)

        assert isinstance(resources, list)
        # Should find Python-related resources
        assert len(resources) > 0

        for resource in resources:
            assert isinstance(resource, LearningResource)

    def test_get_resource_statistics(self):
        """Test resource statistics."""
        stats = resource_manager.get_resource_statistics()

        assert isinstance(stats, dict)
        assert "total_resources" in stats
        assert "resource_types" in stats
        assert "difficulty_levels" in stats
        assert "cost_distribution" in stats
        assert "skills_covered" in stats


# Fixtures for testing
@pytest.fixture
def sample_user_data():
    """Sample user data for testing."""
    return {
        "skills": ["python", "sql", "machine learning"],
        "interests": ["data science", "artificial intelligence"],
        "academic_background": "computer science",
        "experience_level": "intermediate"
    }


@pytest.fixture
def sample_career_descriptions():
    """Sample career descriptions for testing."""
    return [
        "Data scientist role requiring Python, machine learning, and statistics",
        "Software engineer position with Java, algorithms, and system design",
        "Product manager role focusing on business strategy and user research"
    ]


@pytest.fixture
def mock_job_trends_service():
    """Mock job trends service for testing."""
    mock_service = Mock()
    mock_service.get_career_trends.return_value = {
        "demand_score": 0.8,
        "growth_rate": 0.15,
        "market_status": "hot"
    }
    return mock_service


# Integration tests
class TestIntegration:
    """Integration tests for core functionality."""

    def test_end_to_end_recommendation(self, sample_user_data):
        """Test complete recommendation pipeline."""
        recommender = CareerRecommender()
        recommendations = recommender.get_recommendations(sample_user_data)

        assert len(recommendations) > 0

        # Check that recommendations have all required fields
        for rec in recommendations:
            assert hasattr(rec, 'career_title')
            assert hasattr(rec, 'overall_score')
            assert hasattr(rec, 'matching_skills')
            assert hasattr(rec, 'missing_skills')
            assert hasattr(rec, 'learning_resources')

    def test_skill_extraction_and_vectorization(self):
        """Test skill extraction followed by vectorization."""
        text = "I have experience with Python, machine learning, and SQL"

        # Extract skills
        skills = skill_extractor.extract_skills_from_text(text)

        # Create vectorizer and fit on some data
        vectorizer = CareerVectorizer()
        descriptions = ["Python programming", "Machine learning algorithms", "SQL databases"]
        vectorizer.fit_vectorizer(descriptions)

        # Vectorize the extracted skills
        skills_text = " ".join(skills["technical"])
        vector = vectorizer.vectorize_text(skills_text)

        assert isinstance(vector, np.ndarray)
        assert vector.shape[0] > 0


if __name__ == "__main__":
    pytest.main([__file__])
