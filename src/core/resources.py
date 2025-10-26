"""
Learning resources module for the Career Path Advisor.

This module manages learning resources, courses, and educational materials
to help users fill skill gaps and advance their careers.
"""

import json
import os
from typing import List, Dict, Any, Optional, Set
from dataclasses import dataclass
from datetime import datetime
import requests
from urllib.parse import urlparse

@dataclass
class LearningResource:
    id: str
    title: str
    description: str
    url: str
    resource_type: str  # course, tutorial, book, video, article
    difficulty_level: str  # beginner, intermediate, advanced
    duration: Optional[str] = None  # estimated time to complete
    cost: Optional[str] = None  # free, paid, freemium
    rating: Optional[float] = None
    tags: Optional[List[str]] = None
    last_updated: Optional[datetime] = None
    provider: Optional[str] = None

class ResourceManager:
    def __init__(self, resources_file: Optional[str] = None):
        self.resources_file = resources_file or "data/resources.json"
        self.resources: Dict[str, LearningResource] = {}
        self.skill_resource_mapping: Dict[str, Set[str]] = {}
        self._load_resources()

    def _load_resources(self) -> None:
        """Load resources from JSON file or create default ones."""
        if os.path.exists(self.resources_file):
            try:
                with open(self.resources_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self._parse_resources(data)
            except Exception as e:
                print(f"Error loading resources: {e}")
                self._create_default_resources()
        else:
            self._create_default_resources()

    def _create_default_resources(self) -> None:
        """Create default learning resources."""
        default_resources = [
            {
                "id": "python_basics",
                "title": "Python for Beginners",
                "description": "Learn Python programming fundamentals",
                "url": "https://www.python.org/doc/tutorial/",
                "resource_type": "tutorial",
                "difficulty_level": "beginner",
                "duration": "2-4 weeks",
                "cost": "free",
                "tags": ["python", "programming", "beginner"],
                "provider": "Python.org"
            },
            {
                "id": "ml_fundamentals",
                "title": "Machine Learning Basics",
                "description": "Introduction to machine learning concepts",
                "url": "https://www.coursera.org/learn/machine-learning",
                "resource_type": "course",
                "difficulty_level": "intermediate",
                "duration": "8-12 weeks",
                "cost": "freemium",
                "tags": ["machine learning", "ai", "data science"],
                "provider": "Coursera"
            },
            {
                "id": "data_analysis",
                "title": "Data Analysis with Python",
                "description": "Learn pandas, numpy, and matplotlib",
                "url": "https://www.datacamp.com/courses/intro-to-python-for-data-science",
                "resource_type": "course",
                "difficulty_level": "beginner",
                "duration": "4-6 weeks",
                "cost": "freemium",
                "tags": ["python", "pandas", "data analysis"],
                "provider": "DataCamp"
            }
        ]

        for resource_data in default_resources:
            resource = LearningResource(**resource_data)
            self.resources[resource.id] = resource
            self._update_skill_mapping(resource)

    def _parse_resources(self, data: Dict[str, Any]) -> None:
        """Parse resources from JSON data."""
        for resource_data in data.get('resources', []):
            try:
                resource = LearningResource(**resource_data)
                self.resources[resource.id] = resource
                self._update_skill_mapping(resource)
            except Exception as e:
                print(f"Error parsing resource {resource_data.get('id', 'unknown')}: {e}")

    def _update_skill_mapping(self, resource: LearningResource) -> None:
        """Update skill to resource mapping."""
        if resource.tags:
            for tag in resource.tags:
                tag_lower = tag.lower()
                if tag_lower not in self.skill_resource_mapping:
                    self.skill_resource_mapping[tag_lower] = set()
                self.skill_resource_mapping[tag_lower].add(resource.id)

    def get_resources_for_skills(self, skills: List[str], difficulty_level: Optional[str] = None,
                                resource_type: Optional[str] = None, max_results: int = 10) -> List[LearningResource]:
        """Get learning resources for specific skills."""
        matching_resources = set()

        for skill in skills:
            skill_lower = skill.lower()
            if skill_lower in self.skill_resource_mapping:
                matching_resources.update(self.skill_resource_mapping[skill_lower])

        # Filter by difficulty and type
        filtered_resources = []
        for resource_id in matching_resources:
            resource = self.resources.get(resource_id)
            if resource:
                if difficulty_level and resource.difficulty_level != difficulty_level:
                    continue
                if resource_type and resource.resource_type != resource_type:
                    continue
                filtered_resources.append(resource)

        # Sort by rating (if available) and return top results
        filtered_resources.sort(key=lambda x: x.rating or 0, reverse=True)
        return filtered_resources[:max_results]

    def get_resource_by_id(self, resource_id: str) -> Optional[LearningResource]:
        """Get a specific resource by ID."""
        return self.resources.get(resource_id)

    def search_resources(self, query: str, max_results: int = 20) -> List[LearningResource]:
        """Search resources by title, description, or tags."""
        query_lower = query.lower()
        matching_resources = []

        for resource in self.resources.values():
            score = 0
            if query_lower in resource.title.lower():
                score += 3
            if query_lower in resource.description.lower():
                score += 2
            if resource.tags:
                for tag in resource.tags:
                    if query_lower in tag.lower():
                        score += 1

            if score > 0:
                matching_resources.append((resource, score))

        # Sort by relevance score
        matching_resources.sort(key=lambda x: x[1], reverse=True)
        return [resource for resource, _ in matching_resources[:max_results]]

    def add_resource(self, resource: LearningResource) -> bool:
        """Add a new learning resource."""
        try:
            self.resources[resource.id] = resource
            self._update_skill_mapping(resource)
            return True
        except Exception as e:
            print(f"Error adding resource: {e}")
            return False

    def remove_resource(self, resource_id: str) -> bool:
        """Remove a learning resource."""
        if resource_id in self.resources:
            resource = self.resources[resource_id]
            # Remove from skill mapping
            if resource.tags:
                for tag in resource.tags:
                    tag_lower = tag.lower()
                    if tag_lower in self.skill_resource_mapping:
                        self.skill_resource_mapping[tag_lower].discard(resource_id)
                        if not self.skill_resource_mapping[tag_lower]:
                            del self.skill_resource_mapping[tag_lower]
            del self.resources[resource_id]
            return True
        return False

    def save_resources(self) -> bool:
        """Save resources to JSON file."""
        try:
            os.makedirs(os.path.dirname(self.resources_file), exist_ok=True)
            data = {
                'resources': [
                    {
                        'id': resource.id,
                        'title': resource.title,
                        'description': resource.description,
                        'url': resource.url,
                        'resource_type': resource.resource_type,
                        'difficulty_level': resource.difficulty_level,
                        'duration': resource.duration,
                        'cost': resource.cost,
                        'rating': resource.rating,
                        'tags': resource.tags,
                        'provider': resource.provider
                    }
                    for resource in self.resources.values()
                ]
            }

            with open(self.resources_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving resources: {e}")
            return False

    def get_resource_statistics(self) -> Dict[str, Any]:
        """Get statistics about available resources."""
        total_resources = len(self.resources)
        resource_types = {}
        difficulty_levels = {}
        cost_distribution = {}

        for resource in self.resources.values():
            resource_types[resource.resource_type] = resource_types.get(resource.resource_type, 0) + 1
            difficulty_levels[resource.difficulty_level] = difficulty_levels.get(resource.difficulty_level, 0) + 1
            cost_distribution[resource.cost or 'unknown'] = cost_distribution.get(resource.cost or 'unknown', 0) + 1

        return {
            'total_resources': total_resources,
            'resource_types': resource_types,
            'difficulty_levels': difficulty_levels,
            'cost_distribution': cost_distribution,
            'skills_covered': len(self.skill_resource_mapping)
        }

# Global instance
resource_manager = ResourceManager()
