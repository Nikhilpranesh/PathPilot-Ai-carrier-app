"""
Adzuna job market trends provider.

This provider fetches real job market data from the Adzuna API
to provide current job market trends and insights.
"""

import requests
import os
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import time

from .base import JobTrendsProvider


class AdzunaJobTrendsProvider(JobTrendsProvider):
    """Provider that fetches job market data from Adzuna API."""

    def __init__(self, api_key: Optional[str] = None, app_id: Optional[str] = None):
        """
        Initialize the Adzuna provider.

        Args:
            api_key: Adzuna API key
            app_id: Adzuna application ID
        """
        self.api_key = api_key or os.environ.get('ADZUNA_API_KEY')
        self.app_id = app_id or os.environ.get('ADZUNA_APP_ID')

        # Base URLs for different countries
        self.base_urls = {
            'us': 'https://api.adzuna.com/v1/api/jobs/us/search/1',
            'gb': 'https://api.adzuna.com/v1/api/jobs/gb/search/1',
            'au': 'https://api.adzuna.com/v1/api/jobs/au/search/1',
            'br': 'https://api.adzuna.com/v1/api/jobs/br/search/1',
            'ca': 'https://api.adzuna.com/v1/api/jobs/ca/search/1',
            'de': 'https://api.adzuna.com/v1/api/jobs/de/search/1',
            'fr': 'https://api.adzuna.com/v1/api/jobs/fr/search/1',
            'in': 'https://api.adzuna.com/v1/api/jobs/in/search/1',
            'it': 'https://api.adzuna.com/v1/api/jobs/it/search/1',
            'mx': 'https://api.adzuna.com/v1/api/jobs/mx/search/1',
            'nl': 'https://api.adzuna.com/v1/api/jobs/nl/search/1',
            'nz': 'https://api.adzuna.com/v1/api/jobs/nz/search/1',
            'pl': 'https://api.adzuna.com/v1/api/jobs/pl/search/1',
            'ru': 'https://api.adzuna.com/v1/api/jobs/ru/search/1',
            'sg': 'https://api.adzuna.com/v1/api/jobs/sg/search/1',
            'za': 'https://api.adzuna.com/v1/api/jobs/za/search/1',
            'es': 'https://api.adzuna.com/v1/api/jobs/es/search/1',
            'se': 'https://api.adzuna.com/v1/api/jobs/se/search/1',
            'ch': 'https://api.adzuna.com/v1/api/jobs/ch/search/1'
        }

        # Default country
        self.default_country = 'us'

        # Cache for API responses
        self.cache = {}
        self.cache_ttl = 3600  # 1 hour

        # Rate limiting
        self.last_request_time = 0
        self.min_request_interval = 0.1  # 100ms between requests

    def _make_request(self, url: str, params: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Make a rate-limited request to the Adzuna API.

        Args:
            url: API endpoint URL
            params: Query parameters

        Returns:
            API response or None if failed
        """
        # Rate limiting
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.min_request_interval:
            time.sleep(self.min_request_interval - time_since_last)

        try:
            response = requests.get(url, params=params, timeout=10)
            self.last_request_time = time.time()

            if response.status_code == 200:
                return response.json()
            else:
                print(f"API request failed with status {response.status_code}: {response.text}")
                return None

        except requests.RequestException as e:
            print(f"Request failed: {e}")
            return None

    def get_career_trends(self, career_title: str, country: str = None) -> Dict[str, Any]:
        """
        Get market trends for a specific career.

        Args:
            career_title: Career title to get trends for
            country: Country code (default: configured default)

        Returns:
            Dictionary containing trend data
        """
        country = country or self.default_country

        # Check cache first
        cache_key = f"{career_title}_{country}"
        if cache_key in self.cache:
            cached_data, timestamp = self.cache[cache_key]
            if time.time() - timestamp < self.cache_ttl:
                return cached_data

        # Make API request
        base_url = self.base_urls.get(country, self.base_urls[self.default_country])

        params = {
            'app_id': self.app_id,
            'app_key': self.api_key,
            'results_per_page': 100,
            'what': career_title,
            'content-type': 'application/json'
        }

        response_data = self._make_request(base_url, params)

        if not response_data:
            # Return fallback data
            return self._get_fallback_trends(career_title)

        # Process response
        trends = self._process_career_trends(response_data, career_title)

        # Cache the result
        self.cache[cache_key] = (trends, time.time())

        return trends

    def _process_career_trends(self, response_data: Dict[str, Any],
                              career_title: str) -> Dict[str, Any]:
        """
        Process API response into trends data.

        Args:
            response_data: Raw API response
            career_title: Career title

        Returns:
            Processed trends data
        """
        results = response_data.get('results', [])

        if not results:
            return self._get_fallback_trends(career_title)

        # Calculate demand metrics
        total_jobs = len(results)
        avg_salary = self._calculate_average_salary(results)
        salary_range = self._calculate_salary_range(results)

        # Analyze job postings
        recent_jobs = self._filter_recent_jobs(results, days=30)
        recent_count = len(recent_jobs)

        # Calculate demand score (0-1)
        demand_score = min(1.0, total_jobs / 1000)  # Normalize to 1000 jobs = 1.0

        # Calculate growth rate based on recent vs total
        if total_jobs > 0:
            growth_rate = recent_count / total_jobs
        else:
            growth_rate = 0.0

        # Determine market status
        if demand_score > 0.8:
            market_status = 'very_hot'
        elif demand_score > 0.6:
            market_status = 'hot'
        elif demand_score > 0.4:
            market_status = 'warm'
        elif demand_score > 0.2:
            market_status = 'stable'
        else:
            market_status = 'cool'

        return {
            'demand_score': demand_score,
            'growth_rate': growth_rate,
            'job_postings': total_jobs,
            'recent_postings': recent_count,
            'average_salary': avg_salary,
            'salary_range': salary_range,
            'salary_trend': 'stable',  # Would need historical data for trend
            'market_status': market_status,
            'timestamp': datetime.now().isoformat(),
            'provider': 'adzuna',
            'career_title': career_title,
            'data_freshness': 'real_time'
        }

    def _calculate_average_salary(self, results: List[Dict[str, Any]]) -> Optional[float]:
        """Calculate average salary from job results."""
        salaries = []

        for job in results:
            salary_min = job.get('salary_min')
            salary_max = job.get('salary_max')

            if salary_min and salary_max:
                avg = (salary_min + salary_max) / 2
                salaries.append(avg)
            elif salary_min:
                salaries.append(salary_min)
            elif salary_max:
                salaries.append(salary_max)

        if salaries:
            return sum(salaries) / len(salaries)
        return None

    def _calculate_salary_range(self, results: List[Dict[str, Any]]) -> Dict[str, Optional[float]]:
        """Calculate salary range from job results."""
        salaries = []

        for job in results:
            salary_min = job.get('salary_min')
            salary_max = job.get('salary_max')

            if salary_min and salary_max:
                avg = (salary_min + salary_max) / 2
                salaries.append(avg)
            elif salary_min:
                salaries.append(salary_min)
            elif salary_max:
                salaries.append(salary_max)

        if salaries:
            return {
                'min': min(salaries),
                'max': max(salaries),
                'average': sum(salaries) / len(salaries)
            }

        return {'min': None, 'max': None, 'average': None}

    def _filter_recent_jobs(self, results: List[Dict[str, Any]], days: int = 30) -> List[Dict[str, Any]]:
        """Filter jobs posted within specified days."""
        cutoff_date = datetime.now() - timedelta(days=days)
        recent_jobs = []

        for job in results:
            created = job.get('created')
            if created:
                try:
                    job_date = datetime.fromisoformat(created.replace('Z', '+00:00'))
                    if job_date > cutoff_date:
                        recent_jobs.append(job)
                except ValueError:
                    continue

        return recent_jobs

    def _get_fallback_trends(self, career_title: str) -> Dict[str, Any]:
        """Get fallback trends data when API fails."""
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
            'provider': 'adzuna',
            'career_title': career_title,
            'data_freshness': 'fallback',
            'error': 'API request failed, using fallback data'
        }

    def get_popular_careers(self, limit: int = 10, country: str = None) -> List[Dict[str, Any]]:
        """
        Get list of currently popular careers.

        Args:
            limit: Maximum number of careers to return
            country: Country code

        Returns:
            List of popular career dictionaries
        """
        # This would require multiple API calls to determine popularity
        # For now, return a subset of known popular careers
        popular_careers = [
            'software engineer', 'data scientist', 'product manager',
            'devops engineer', 'machine learning engineer', 'data analyst',
            'frontend developer', 'backend developer', 'cybersecurity analyst'
        ]

        careers_data = []
        for career in popular_careers[:limit]:
            trends = self.get_career_trends(career, country)
            careers_data.append({
                'title': career.title(),
                'demand_score': trends.get('demand_score', 0.5),
                'growth_rate': trends.get('growth_rate', 0.1),
                'job_postings': trends.get('job_postings', 1000),
                'market_status': trends.get('market_status', 'stable')
            })

        # Sort by demand score
        careers_data.sort(key=lambda x: x['demand_score'], reverse=True)

        return careers_data

    def get_salary_data(self, career_title: str, country: str = None) -> Dict[str, Any]:
        """
        Get salary information for a career.

        Args:
            career_title: Career title
            country: Country code

        Returns:
            Dictionary containing salary data
        """
        trends = self.get_career_trends(career_title, country)

        return {
            'career_title': career_title,
            'salary_data': trends.get('salary_range', {}),
            'demand_score': trends.get('demand_score', 0.5),
            'salary_trend': trends.get('salary_trend', 'stable'),
            'timestamp': datetime.now().isoformat(),
            'provider': 'adzuna'
        }

    def get_growth_forecast(self, career_title: str, country: str = None) -> Dict[str, Any]:
        """
        Get growth forecast for a career.

        Args:
            career_title: Career title
            country: Country code

        Returns:
            Dictionary containing growth forecast data
        """
        trends = self.get_career_trends(career_title, country)
        growth_rate = trends.get('growth_rate', 0.1)

        # Simple forecast based on current growth rate
        current_year = datetime.now().year
        projections = []

        for year in range(1, 6):
            projected_growth = growth_rate * (1 + 0.05 * year)  # Slight growth
            projections.append({
                'year': current_year + year,
                'growth_rate': max(0, projected_growth),
                'market_size': 'Expanding' if projected_growth > 0 else 'Stable'
            })

        return {
            'career_title': career_title,
            'current_growth_rate': growth_rate,
            'forecast_category': 'high' if growth_rate > 0.1 else 'moderate',
            'forecast_description': f'Growth rate: {growth_rate:.1%}',
            'projections': projections,
            'confidence_level': 'medium',
            'timestamp': datetime.now().isoformat(),
            'provider': 'adzuna'
        }

    def is_available(self) -> bool:
        """
        Check if the provider is available and accessible.

        Returns:
            True if provider is available, False otherwise
        """
        return bool(self.api_key and self.app_id)

    def get_provider_info(self) -> Dict[str, str]:
        """
        Get information about the provider.

        Returns:
            Dictionary containing provider information
        """
        return {
            'name': 'Adzuna Job Trends Provider',
            'description': 'Real-time job market data from Adzuna API',
            'version': '1.0.0',
            'data_source': 'adzuna_api',
            'update_frequency': 'real_time',
            'coverage': 'global',
            'api_status': 'available' if self.is_available() else 'unavailable'
        }
