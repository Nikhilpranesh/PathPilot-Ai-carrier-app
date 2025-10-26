"""
Mock job market trends provider for development and testing.

This provider returns realistic mock data to simulate real job market trends
without requiring external API access.
"""

import random
from typing import Dict, Any, List
from datetime import datetime, timedelta

from .base import JobTrendsProvider


class MockJobTrendsProvider(JobTrendsProvider):
    """Mock provider that returns realistic job market trends data."""

    def __init__(self):
        """Initialize the mock provider with sample data."""
        # Sample career trends data
        self.career_trends = {
            'data scientist': {
                'demand_score': 0.9,
                'growth_rate': 0.15,
                'job_postings': 12500,
                'salary_trend': 'increasing',
                'market_status': 'hot'
            },
            'software engineer': {
                'demand_score': 0.85,
                'growth_rate': 0.12,
                'job_postings': 18900,
                'salary_trend': 'increasing',
                'market_status': 'hot'
            },
            'machine learning engineer': {
                'demand_score': 0.92,
                'growth_rate': 0.18,
                'job_postings': 8200,
                'salary_trend': 'increasing',
                'market_status': 'very_hot'
            },
            'data analyst': {
                'demand_score': 0.78,
                'growth_rate': 0.10,
                'job_postings': 15600,
                'salary_trend': 'stable',
                'market_status': 'warm'
            },
            'product manager': {
                'demand_score': 0.82,
                'growth_rate': 0.11,
                'job_postings': 11200,
                'salary_trend': 'increasing',
                'market_status': 'hot'
            },
            'devops engineer': {
                'demand_score': 0.88,
                'growth_rate': 0.14,
                'job_postings': 9800,
                'salary_trend': 'increasing',
                'market_status': 'hot'
            },
            'frontend developer': {
                'demand_score': 0.75,
                'growth_rate': 0.08,
                'job_postings': 13400,
                'salary_trend': 'stable',
                'market_status': 'warm'
            },
            'backend developer': {
                'demand_score': 0.80,
                'growth_rate': 0.09,
                'job_postings': 11800,
                'salary_trend': 'stable',
                'market_status': 'warm'
            },
            'cybersecurity analyst': {
                'demand_score': 0.90,
                'growth_rate': 0.16,
                'job_postings': 7200,
                'salary_trend': 'increasing',
                'market_status': 'very_hot'
            },
            'cloud architect': {
                'demand_score': 0.87,
                'growth_rate': 0.13,
                'job_postings': 5600,
                'salary_trend': 'increasing',
                'market_status': 'hot'
            }
        }

        # Salary ranges for different experience levels
        self.salary_ranges = {
            'entry': {'min': 50000, 'max': 80000},
            'mid': {'min': 80000, 'max': 120000},
            'senior': {'min': 120000, 'max': 180000},
            'expert': {'min': 180000, 'max': 250000}
        }

        # Growth forecasts
        self.growth_forecasts = {
            'very_high': {'growth_rate': 0.20, 'description': 'Exceptional growth expected'},
            'high': {'growth_rate': 0.15, 'description': 'Strong growth expected'},
            'moderate': {'growth_rate': 0.10, 'description': 'Steady growth expected'},
            'low': {'growth_rate': 0.05, 'description': 'Slow growth expected'},
            'declining': {'growth_rate': -0.05, 'description': 'Declining market'}
        }

    def get_career_trends(self, career_title: str) -> Dict[str, Any]:
        """
        Get market trends for a specific career.

        Args:
            career_title: Career title to get trends for

        Returns:
            Dictionary containing trend data
        """
        # Normalize career title
        normalized_title = career_title.lower().strip()

        # Check if we have exact match
        if normalized_title in self.career_trends:
            trends = self.career_trends[normalized_title].copy()
        else:
            # Find partial match
            trends = self._find_partial_match(normalized_title)

        # Add timestamp and metadata
        trends.update({
            'timestamp': datetime.now().isoformat(),
            'provider': 'mock',
            'career_title': career_title,
            'data_freshness': 'mock_data'
        })

        return trends

    def _find_partial_match(self, career_title: str) -> Dict[str, Any]:
        """
        Find partial match for career title.

        Args:
            career_title: Career title to match

        Returns:
            Default trends data
        """
        # Check for partial matches
        for key in self.career_trends:
            if career_title in key or key in career_title:
                return self.career_trends[key].copy()

        # Return default trends for unknown careers
        return {
            'demand_score': random.uniform(0.3, 0.7),
            'growth_rate': random.uniform(0.05, 0.12),
            'job_postings': random.randint(1000, 8000),
            'salary_trend': random.choice(['stable', 'increasing', 'decreasing']),
            'market_status': random.choice(['warm', 'stable', 'cool'])
        }

    def get_popular_careers(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get list of currently popular careers.

        Args:
            limit: Maximum number of careers to return

        Returns:
            List of popular career dictionaries
        """
        # Sort careers by demand score
        sorted_careers = sorted(
            self.career_trends.items(),
            key=lambda x: x[1]['demand_score'],
            reverse=True
        )

        popular_careers = []
        for career_title, trends in sorted_careers[:limit]:
            career_data = {
                'title': career_title.title(),
                'demand_score': trends['demand_score'],
                'growth_rate': trends['growth_rate'],
                'job_postings': trends['job_postings'],
                'market_status': trends['market_status']
            }
            popular_careers.append(career_data)

        return popular_careers

    def get_salary_data(self, career_title: str) -> Dict[str, Any]:
        """
        Get salary information for a career.

        Args:
            career_title: Career title

        Returns:
            Dictionary containing salary data
        """
        # Get base trends
        trends = self.get_career_trends(career_title)

        # Generate salary data based on demand
        demand_score = trends.get('demand_score', 0.5)

        # Adjust salary ranges based on demand
        if demand_score > 0.8:
            multiplier = 1.2
        elif demand_score > 0.6:
            multiplier = 1.1
        else:
            multiplier = 1.0

        salary_data = {}
        for level, range_data in self.salary_ranges.items():
            min_salary = int(range_data['min'] * multiplier)
            max_salary = int(range_data['max'] * multiplier)
            salary_data[level] = {
                'min': min_salary,
                'max': max_salary,
                'average': (min_salary + max_salary) // 2
            }

        return {
            'career_title': career_title,
            'salary_ranges': salary_data,
            'demand_score': demand_score,
            'salary_trend': trends.get('salary_trend', 'stable'),
            'timestamp': datetime.now().isoformat()
        }

    def get_growth_forecast(self, career_title: str) -> Dict[str, Any]:
        """
        Get growth forecast for a career.

        Args:
            career_title: Career title

        Returns:
            Dictionary containing growth forecast data
        """
        # Get base trends
        trends = self.get_career_trends(career_title)
        growth_rate = trends.get('growth_rate', 0.1)

        # Determine forecast category
        if growth_rate > 0.15:
            forecast_category = 'very_high'
        elif growth_rate > 0.10:
            forecast_category = 'high'
        elif growth_rate > 0.05:
            forecast_category = 'moderate'
        elif growth_rate > 0:
            forecast_category = 'low'
        else:
            forecast_category = 'declining'

        forecast = self.growth_forecasts[forecast_category]

        # Generate future projections
        current_year = datetime.now().year
        projections = []
        for year in range(1, 6):
            projected_growth = growth_rate * (1 + 0.1 * year)  # Compound growth
            projections.append({
                'year': current_year + year,
                'growth_rate': max(0, projected_growth),
                'market_size': f"{'Expanding' if projected_growth > 0 else 'Stable'}"
            })

        return {
            'career_title': career_title,
            'current_growth_rate': growth_rate,
            'forecast_category': forecast_category,
            'forecast_description': forecast['description'],
            'projections': projections,
            'confidence_level': 'high' if growth_rate > 0.1 else 'medium',
            'timestamp': datetime.now().isoformat()
        }

    def is_available(self) -> bool:
        """
        Check if the provider is available and accessible.

        Returns:
            True if provider is available, False otherwise
        """
        return True  # Mock provider is always available

    def get_provider_info(self) -> Dict[str, str]:
        """
        Get information about the provider.

        Returns:
            Dictionary containing provider information
        """
        return {
            'name': 'Mock Job Trends Provider',
            'description': 'Development and testing provider with realistic mock data',
            'version': '1.0.0',
            'data_source': 'simulated',
            'update_frequency': 'real_time',
            'coverage': 'limited_careers'
        }
