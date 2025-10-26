"""
Base provider interface for job market trends data.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional


class JobTrendsProvider(ABC):
    """Abstract base class for job market trends providers."""

    @abstractmethod
    def get_career_trends(self, career_title: str) -> Dict[str, Any]:
        """
        Get market trends for a specific career.

        Args:
            career_title: Career title to get trends for

        Returns:
            Dictionary containing trend data
        """
        pass

    @abstractmethod
    def get_popular_careers(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get list of currently popular careers.

        Args:
            limit: Maximum number of careers to return

        Returns:
            List of popular career dictionaries
        """
        pass

    @abstractmethod
    def get_salary_data(self, career_title: str) -> Dict[str, Any]:
        """
        Get salary information for a career.

        Args:
            career_title: Career title

        Returns:
            Dictionary containing salary data
        """
        pass

    @abstractmethod
    def get_growth_forecast(self, career_title: str) -> Dict[str, Any]:
        """
        Get growth forecast for a career.

        Args:
            career_title: Career title

        Returns:
            Dictionary containing growth forecast data
        """
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """
        Check if the provider is available and accessible.

        Returns:
            True if provider is available, False otherwise
        """
        pass

    @abstractmethod
    def get_provider_info(self) -> Dict[str, str]:
        """
        Get information about the provider.

        Returns:
            Dictionary containing provider information
        """
        pass
