"""
Text vectorization for the Career Path Advisor.

This module handles text vectorization using TF-IDF and other techniques
for similarity calculations and recommendations.
"""

import pickle
import numpy as np
import pandas as pd
from typing import List, Dict, Any, Optional, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import normalize
import joblib
import os

from .text_cleaning import process_text


class CareerVectorizer:
    """Vectorization utility for career descriptions and user inputs."""

    def __init__(self, vectorizer_path: Optional[str] = None):
        """
        Initialize the career vectorizer.

        Args:
            vectorizer_path: Path to saved vectorizer model
        """
        self.vectorizer = None
        self.feature_names = []
        self.career_vectors = None
        self.career_ids = []

        if vectorizer_path and os.path.exists(vectorizer_path):
            self.load_vectorizer(vectorizer_path)

    def fit_vectorizer(self, career_descriptions: List[str],
                      career_ids: Optional[List[int]] = None,
                      max_features: int = 5000,
                      min_df: int = 2,
                      max_df: float = 0.95) -> None:
        """
        Fit the TF-IDF vectorizer on career descriptions.

        Args:
            career_descriptions: List of career description texts
            career_ids: List of career IDs corresponding to descriptions
            max_features: Maximum number of features
            min_df: Minimum document frequency
            max_df: Maximum document frequency
        """
        if not career_descriptions:
            raise ValueError("Career descriptions cannot be empty")

        # Clean and preprocess descriptions
        processed_descriptions = []
        for desc in career_descriptions:
            if desc:
                processed = ' '.join(process_text(desc, use_lemmatization=True))
                processed_descriptions.append(processed)
            else:
                processed_descriptions.append("")

        # Initialize and fit TF-IDF vectorizer
        self.vectorizer = TfidfVectorizer(
            max_features=max_features,
            min_df=min_df,
            max_df=max_df,
            ngram_range=(1, 3),  # Unigrams, bigrams, trigrams
            stop_words='english',
            lowercase=True,
            strip_accents='unicode'
        )

        # Fit and transform
        career_vectors = self.vectorizer.fit_transform(processed_descriptions)

        # Store feature names and vectors
        self.feature_names = self.vectorizer.get_feature_names_out()
        self.career_vectors = career_vectors

        # Store career IDs if provided
        if career_ids:
            self.career_ids = career_ids
        else:
            self.career_ids = list(range(len(career_descriptions)))

    def vectorize_text(self, text: str) -> np.ndarray:
        """
        Vectorize a single text input.

        Args:
            text: Input text to vectorize

        Returns:
            Vector representation of the text
        """
        if not self.vectorizer:
            raise ValueError("Vectorizer not fitted. Call fit_vectorizer first.")

        if not text:
            # Return zero vector
            return np.zeros(len(self.feature_names))

        # Process text
        processed_text = ' '.join(process_text(text, use_lemmatization=True))

        # Transform
        vector = self.vectorizer.transform([processed_text])

        return vector.toarray()[0]

    def vectorize_skills(self, skills: List[str]) -> np.ndarray:
        """
        Vectorize a list of skills.

        Args:
            skills: List of skills

        Returns:
            Vector representation of the skills
        """
        if not skills:
            return np.zeros(len(self.feature_names))

        # Join skills with spaces
        skills_text = ' '.join(skills)

        return self.vectorize_text(skills_text)

    def vectorize_interests(self, interests: List[str]) -> np.ndarray:
        """
        Vectorize a list of interests.

        Args:
            interests: List of interests

        Returns:
            Vector representation of the interests
        """
        if not interests:
            return np.zeros(len(self.feature_names))

        # Join interests with spaces
        interests_text = ' '.join(interests)

        return self.vectorize_text(interests_text)

    def calculate_similarity(self, vector1: np.ndarray, vector2: np.ndarray) -> float:
        """
        Calculate cosine similarity between two vectors.

        Args:
            vector1: First vector
            vector2: Second vector

        Returns:
            Similarity score between 0 and 1
        """
        if np.all(vector1 == 0) and np.all(vector2 == 0):
            return 0.0

        # Ensure vectors are 2D for sklearn
        if vector1.ndim == 1:
            vector1 = vector1.reshape(1, -1)
        if vector2.ndim == 1:
            vector2 = vector2.reshape(1, -1)

        # Calculate cosine similarity
        similarity = cosine_similarity(vector1, vector2)[0][0]

        return max(0.0, similarity)  # Ensure non-negative

    def find_most_similar_careers(self, user_vector: np.ndarray,
                                 top_k: int = 10,
                                 threshold: float = 0.1) -> List[Tuple[int, float]]:
        """
        Find most similar careers to user vector.

        Args:
            user_vector: User's vector representation
            top_k: Number of top matches to return
            threshold: Minimum similarity threshold

        Returns:
            List of (career_id, similarity_score) tuples
        """
        if not self.career_vectors is not None:
            raise ValueError("Career vectors not available. Fit vectorizer first.")

        similarities = []

        for i, career_vector in enumerate(self.career_vectors):
            career_id = self.career_ids[i] if i < len(self.career_ids) else i

            # Calculate similarity
            similarity = self.calculate_similarity(user_vector, career_vector.toarray())

            if similarity >= threshold:
                similarities.append((career_id, similarity))

        # Sort by similarity (descending)
        similarities.sort(key=lambda x: x[1], reverse=True)

        return similarities[:top_k]

    def get_feature_importance(self, vector: np.ndarray, top_k: int = 10) -> List[Tuple[str, float]]:
        """
        Get most important features for a vector.

        Args:
            vector: Input vector
            top_k: Number of top features to return

        Returns:
            List of (feature_name, importance_score) tuples
        """
        if not self.feature_names:
            return []

        # Get feature indices sorted by importance
        feature_indices = np.argsort(vector)[::-1]

        # Get top features
        top_features = []
        for idx in feature_indices[:top_k]:
            if vector[idx] > 0:
                feature_name = self.feature_names[idx]
                importance = vector[idx]
                top_features.append((feature_name, importance))

        return top_features

    def save_vectorizer(self, filepath: str) -> None:
        """
        Save the fitted vectorizer to disk.

        Args:
            filepath: Path to save the vectorizer
        """
        if not self.vectorizer:
            raise ValueError("No vectorizer to save. Fit vectorizer first.")

        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(filepath), exist_ok=True)

        # Save vectorizer and metadata
        data = {
            'vectorizer': self.vectorizer,
            'feature_names': self.feature_names,
            'career_vectors': self.career_vectors,
            'career_ids': self.career_ids
        }

        joblib.dump(data, filepath)

    def load_vectorizer(self, filepath: str) -> None:
        """
        Load a fitted vectorizer from disk.

        Args:
            filepath: Path to the saved vectorizer
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Vectorizer file not found: {filepath}")

        # Load data
        data = joblib.load(filepath)

        # Restore attributes
        self.vectorizer = data['vectorizer']
        self.feature_names = data['feature_names']
        self.career_vectors = data['career_vectors']
        self.career_ids = data['career_ids']


class AdvancedVectorizer(CareerVectorizer):
    """Advanced vectorizer with additional features like dimensionality reduction."""

    def __init__(self, vectorizer_path: Optional[str] = None, n_components: int = 100):
        """
        Initialize advanced vectorizer.

        Args:
            vectorizer_path: Path to saved vectorizer
            n_components: Number of components for dimensionality reduction
        """
        super().__init__(vectorizer_path)
        self.n_components = n_components
        self.svd = None
        self.reduced_vectors = None

    def fit_vectorizer(self, career_descriptions: List[str],
                      career_ids: Optional[List[int]] = None,
                      **kwargs) -> None:
        """
        Fit the vectorizer with dimensionality reduction.

        Args:
            career_descriptions: List of career descriptions
            career_ids: List of career IDs
            **kwargs: Additional arguments for parent method
        """
        # Call parent method
        super().fit_vectorizer(career_descriptions, career_ids, **kwargs)

        # Apply dimensionality reduction
        self._apply_dimensionality_reduction()

    def _apply_dimensionality_reduction(self) -> None:
        """Apply SVD for dimensionality reduction."""
        if self.career_vectors is None:
            return

        # Initialize SVD
        self.svd = TruncatedSVD(n_components=self.n_components, random_state=42)

        # Fit and transform
        self.reduced_vectors = self.svd.fit_transform(self.career_vectors)

        # Normalize vectors
        self.reduced_vectors = normalize(self.reduced_vectors)

    def vectorize_text(self, text: str) -> np.ndarray:
        """
        Vectorize text with dimensionality reduction.

        Args:
            text: Input text

        Returns:
            Reduced vector representation
        """
        # Get full vector from parent
        full_vector = super().vectorize_text(text)

        if self.svd is None:
            return full_vector

        # Apply dimensionality reduction
        reduced_vector = self.svd.transform(full_vector.reshape(1, -1))

        # Normalize
        reduced_vector = normalize(reduced_vector)

        return reduced_vector[0]

    def find_most_similar_careers(self, user_vector: np.ndarray,
                                 top_k: int = 10,
                                 threshold: float = 0.1) -> List[Tuple[int, float]]:
        """
        Find similar careers using reduced vectors.

        Args:
            user_vector: User's reduced vector
            top_k: Number of top matches
            threshold: Minimum similarity threshold

        Returns:
            List of (career_id, similarity_score) tuples
        """
        if self.reduced_vectors is None:
            return super().find_most_similar_careers(user_vector, top_k, threshold)

        similarities = []

        for i, career_vector in enumerate(self.reduced_vectors):
            career_id = self.career_ids[i] if i < len(self.career_ids) else i

            # Calculate similarity with reduced vectors
            similarity = self.calculate_similarity(user_vector, career_vector)

            if similarity >= threshold:
                similarities.append((career_id, similarity))

        # Sort by similarity (descending)
        similarities.sort(key=lambda x: x[1], reverse=True)

        return similarities[:top_k]


# Global instances
career_vectorizer = CareerVectorizer()
advanced_vectorizer = AdvancedVectorizer()
