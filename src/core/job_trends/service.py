"""
Job trends service for the Career Path Advisor.

This service manages different job market trends providers and provides
a unified interface for accessing job market data.
"""

import os
from typing import Dict, Any, List, Optional
from datetime import datetime

from .providers.base import JobTrendsProvider
from .providers.mock_provider import MockJobTrendsProvider
from .providers.adzuna_provider import AdzunaJobTrendsProvider


class JobTrendsService:
    """Service for managing job market trends data."""

    def __init__(self, provider_name: Optional[str] = None):
        """
        Initialize the job trends service.

        Args:
            provider_name: Name of the provider to use (mock, adzuna, auto)
        """
        self.provider_name = provider_name or os.environ.get('JOB_TRENDS_PROVIDER', 'auto')
        self.provider = None
        self.available_providers = {}

        # Initialize available providers
        self._initialize_providers()

        # Select and initialize the active provider
        self._select_provider()

    def _initialize_providers(self) -> None:
        """Initialize all available providers."""
        # Mock provider (always available)
        self.available_providers['mock'] = MockJobTrendsProvider()

        # Adzuna provider (requires API credentials)
        try:
            adzuna_provider = AdzunaJobTrendsProvider()
            if adzuna_provider.is_available():
                self.available_providers['adzuna'] = adzuna_provider
        except Exception as e:
            print(f"Failed to initialize Adzuna provider: {e}")

    def _select_provider(self) -> None:
        """Select and initialize the active provider."""
        if self.provider_name == 'auto':
            # Auto-select: prefer real provider, fallback to mock
            if 'adzuna' in self.available_providers and self.available_providers['adzuna'].is_available():
                self.provider = self.available_providers['adzuna']
                self.provider_name = 'adzuna'
                print("Using Adzuna provider for real job market data")
            else:
                self.provider = self.available_providers['mock']
                self.provider_name = 'mock'
                print("Using Mock provider (Adzuna not available)")

        elif self.provider_name in self.available_providers:
            self.provider = self.available_providers[self.provider_name]
            print(f"Using {self.provider_name} provider")

        else:
            # Fallback to mock provider
            self.provider = self.available_providers['mock']
            self.provider_name = 'mock'
            print(f"Provider '{self.provider_name}' not available, using Mock provider")

    def get_career_trends(self, career_title: str, country: str = None) -> Dict[str, Any]:
        """
        Get market trends for a specific career.

        Args:
            career_title: Career title to get trends for
            country: Country code (for providers that support it)

        Returns:
            Dictionary containing trend data
        """
        if not self.provider:
            raise RuntimeError("No job trends provider available")

        try:
            return self.provider.get_career_trends(career_title, country)
        except Exception as e:
            print(f"Error getting career trends for {career_title}: {e}")
            # Return fallback data
            return self._get_fallback_trends(career_title)

    def get_popular_careers(self, limit: int = 10, country: str = None) -> List[Dict[str, Any]]:
        """
        Get list of currently popular careers.

        Args:
            limit: Maximum number of careers to return
            country: Country code

        Returns:
            List of popular career dictionaries
        """
        if not self.provider:
            raise RuntimeError("No job trends provider available")

        try:
            return self.provider.get_popular_careers(limit, country)
        except Exception as e:
            print(f"Error getting popular careers: {e}")
            # Return fallback data
            return self._get_fallback_popular_careers(limit)

    def get_salary_data(self, career_title: str, country: str = None) -> Dict[str, Any]:
        """
        Get salary information for a career.

        Args:
            career_title: Career title
            country: Country code

        Returns:
            Dictionary containing salary data
        """
        if not self.provider:
            raise RuntimeError("No job trends provider available")

        try:
            return self.provider.get_salary_data(career_title, country)
        except Exception as e:
            print(f"Error getting salary data for {career_title}: {e}")
            # Return fallback data
            return self._get_fallback_salary_data(career_title)

    def get_growth_forecast(self, career_title: str, country: str = None) -> Dict[str, Any]:
        """
        Get growth forecast for a career.

        Args:
            career_title: Career title
            country: Country code

        Returns:
            Dictionary containing growth forecast data
        """
        if not self.provider:
            raise RuntimeError("No job trends provider available")

        try:
            return self.provider.get_growth_forecast(career_title, country)
        except Exception as e:
            print(f"Error getting growth forecast for {career_title}: {e}")
            # Return fallback data
            return self._get_fallback_growth_forecast(career_title)

    def switch_provider(self, provider_name: str) -> bool:
        """
        Switch to a different provider.

        Args:
            provider_name: Name of the provider to switch to

        Returns:
            True if switch successful, False otherwise
        """
        if provider_name not in self.available_providers:
            print(f"Provider '{provider_name}' not available")
            return False

        if not self.available_providers[provider_name].is_available():
            print(f"Provider '{provider_name}' is not available")
            return False

        self.provider = self.available_providers[provider_name]
        self.provider_name = provider_name
        print(f"Switched to {provider_name} provider")
        return True

    def get_available_providers(self) -> List[Dict[str, str]]:
        """
        Get list of available providers with their status.

        Returns:
            List of provider information dictionaries
        """
        providers_info = []

        for name, provider in self.available_providers.items():
            info = provider.get_provider_info()
            info['name'] = name
            info['is_active'] = (provider == self.provider)
            info['is_available'] = provider.is_available()
            providers_info.append(info)

        return providers_info

    def get_provider_status(self) -> Dict[str, Any]:
        """
        Get current provider status and information.

        Returns:
            Dictionary containing provider status information
        """
        if not self.provider:
            return {
                'active_provider': None,
                'status': 'no_provider',
                'message': 'No job trends provider available'
            }

        provider_info = self.provider.get_provider_info()

        return {
            'active_provider': self.provider_name,
            'status': 'active' if self.provider.is_available() else 'inactive',
            'provider_info': provider_info,
            'last_updated': datetime.now().isoformat()
        }

    def _get_fallback_trends(self, career_title: str) -> Dict[str, Any]:
        """Get fallback trends data when provider fails."""
        return {
            'demand_score': 0.5,
            'growth_rate': 0.1,
            'job_postings': 1000,
            'recent_postings': 100,
            'average_salary': None,
            'salary_range': {'min': None, 'max': None, 'average': None},
            'salary_trend': 'stable',
            'market_status': 'stable',
            'timestamp': datetime.now().isoformat(),
            'provider': 'fallback',
            'career_title': career_title,
            'data_freshness': 'fallback',
            'error': 'Provider failed, using fallback data'
        }

    def _get_fallback_popular_careers(self, limit: int) -> List[Dict[str, Any]]:
        """Get fallback popular careers data."""
        fallback_careers = [
            'software engineer', 'data scientist', 'product manager',
            'devops engineer', 'machine learning engineer'
        ]

        return [
            {
                'title': career.title(),
                'demand_score': 0.5,
                'growth_rate': 0.1,
                'job_postings': 1000,
                'market_status': 'stable'
            }
            for career in fallback_careers[:limit]
        ]

    def _get_fallback_salary_data(self, career_title: str) -> Dict[str, Any]:
        """Get fallback salary data."""
        return {
            'career_title': career_title,
            'salary_data': {'min': None, 'max': None, 'average': None},
            'demand_score': 0.5,
            'salary_trend': 'stable',
            'timestamp': datetime.now().isoformat(),
            'provider': 'fallback'
        }

    def _get_fallback_growth_forecast(self, career_title: str) -> Dict[str, Any]:
        """Get fallback growth forecast data."""
        current_year = datetime.now().year
        projections = []

        for year in range(1, 6):
            projections.append({
                'year': current_year + year,
                'growth_rate': 0.1,
                'market_size': 'Stable'
            })

        return {
            'career_title': career_title,
            'current_growth_rate': 0.1,
            'forecast_category': 'moderate',
            'forecast_description': 'Growth rate: 10% (fallback data)',
            'projections': projections,
            'confidence_level': 'low',
            'timestamp': datetime.now().isoformat(),
            'provider': 'fallback'
        }

    def refresh_provider(self) -> bool:
        """
        Refresh the current provider (reinitialize if needed).

        Returns:
            True if refresh successful, False otherwise
        """
        try:
            if self.provider_name in self.available_providers:
                # Reinitialize the provider
                if self.provider_name == 'adzuna':
                    self.available_providers['adzuna'] = AdzunaJobTrendsProvider()
                elif self.provider_name == 'mock':
                    self.available_providers['mock'] = MockJobTrendsProvider()

                # Check if still available
                if self.available_providers[self.provider_name].is_available():
                    self.provider = self.available_providers[self.provider_name]
                    print(f"Refreshed {self.provider_name} provider")
                    return True
                else:
                    print(f"Provider {self.provider_name} no longer available")
                    return False

            return False

        except Exception as e:
            print(f"Error refreshing provider: {e}")
            return False


# Global instance
job_trends_service = JobTrendsService()
