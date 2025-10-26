"""
Utility functions for the Career Path Advisor application.
"""

import re
import string
from typing import List, Dict, Any, Optional
from functools import wraps
import time


def clean_text(text: str) -> str:
    """
    Clean and normalize text input.

    Args:
        text: Raw text input

    Returns:
        Cleaned and normalized text
    """
    if not text:
        return ""

    # Convert to lowercase
    text = text.lower()

    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)

    # Remove punctuation except for important ones
    text = re.sub(r'[^\w\s\-&+]', ' ', text)

    # Strip leading/trailing whitespace
    text = text.strip()

    return text


def normalize_skills(skills: List[str]) -> List[str]:
    """
    Normalize skill names for consistent matching.

    Args:
        skills: List of skill names

    Returns:
        Normalized list of skills
    """
    normalized = []

    for skill in skills:
        if skill:
            # Clean the skill name
            clean_skill = clean_text(skill)

            # Remove common variations
            clean_skill = re.sub(r'\b(programming|coding|development)\b', 'programming', clean_skill)
            clean_skill = re.sub(r'\b(ml|machine learning|machine-learning)\b', 'machine learning', clean_skill)
            clean_skill = re.sub(r'\b(ai|artificial intelligence|artificial-intelligence)\b', 'artificial intelligence', clean_skill)

            if clean_skill and clean_skill not in normalized:
                normalized.append(clean_skill)

    return normalized


def calculate_similarity_score(score: float, weight: float = 1.0) -> float:
    """
    Calculate weighted similarity score.

    Args:
        score: Raw similarity score (0-1)
        weight: Weight multiplier

    Returns:
        Weighted score
    """
    return min(1.0, score * weight)


def timing_decorator(func):
    """
    Decorator to measure function execution time.

    Args:
        func: Function to decorate

    Returns:
        Decorated function
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()

        execution_time = end_time - start_time
        print(f"{func.__name__} executed in {execution_time:.4f} seconds")

        return result

    return wrapper


def validate_input_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate and sanitize input data.

    Args:
        data: Raw input data

    Returns:
        Validated and sanitized data
    """
    validated = {}

    # Validate skills
    if 'skills' in data and isinstance(data['skills'], list):
        validated['skills'] = [str(skill).strip() for skill in data['skills'] if skill]

    # Validate interests
    if 'interests' in data and isinstance(data['interests'], list):
        validated['interests'] = [str(interest).strip() for interest in data['interests'] if interest]

    # Validate academic background
    if 'academic_background' in data:
        validated['academic_background'] = str(data['academic_background']).strip()

    # Validate experience level
    if 'experience_level' in data:
        level = str(data['experience_level']).lower().strip()
        if level in ['beginner', 'intermediate', 'advanced', 'expert']:
            validated['experience_level'] = level
        else:
            validated['experience_level'] = 'beginner'

    return validated


def chunk_list(lst: List[Any], chunk_size: int) -> List[List[Any]]:
    """
    Split a list into chunks of specified size.

    Args:
        lst: List to split
        chunk_size: Size of each chunk

    Returns:
        List of chunks
    """
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]


def safe_get_nested(data: Dict[str, Any], keys: List[str], default: Any = None) -> Any:
    """
    Safely get nested dictionary values.

    Args:
        data: Dictionary to search
        keys: List of keys to traverse
        default: Default value if key not found

    Returns:
        Value at the nested key or default
    """
    current = data

    for key in keys:
        if isinstance(current, dict) and key in current:
            current = current[key]
        else:
            return default

    return current
