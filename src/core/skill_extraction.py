"""
Skill extraction and recognition for the Career Path Advisor.

This module identifies and extracts technical and soft skills from text input
using various NLP techniques and predefined skill lexicons.
"""

import re
from typing import List, Dict, Set, Tuple
from collections import defaultdict
from .text_cleaning import process_text


class SkillExtractor:
    """Skill extraction and recognition utility class."""

    def __init__(self):
        """Initialize the skill extractor with skill lexicons."""
        # Technical skills lexicon
        self.technical_skills = {
            # Programming Languages
            'programming_languages': {
                'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'php',
                'ruby', 'go', 'rust', 'swift', 'kotlin', 'scala', 'r', 'matlab',
                'sql', 'html', 'css', 'bash', 'powershell', 'perl', 'haskell'
            },

            # Web Technologies
            'web_technologies': {
                'html', 'css', 'javascript', 'react', 'angular', 'vue', 'node.js',
                'express', 'django', 'flask', 'spring', 'asp.net', 'laravel',
                'wordpress', 'drupal', 'jquery', 'bootstrap', 'sass', 'less'
            },

            # Data Science & ML
            'data_science': {
                'python', 'r', 'matlab', 'julia', 'scikit-learn', 'tensorflow',
                'pytorch', 'keras', 'pandas', 'numpy', 'matplotlib', 'seaborn',
                'plotly', 'jupyter', 'spark', 'hadoop', 'sql', 'nosql', 'mongodb',
                'postgresql', 'mysql', 'redis', 'elasticsearch', 'tableau', 'powerbi'
            },

            # Cloud & DevOps
            'cloud_devops': {
                'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'gitlab',
                'github', 'bitbucket', 'terraform', 'ansible', 'chef', 'puppet',
                'linux', 'ubuntu', 'centos', 'redhat', 'nginx', 'apache', 'vpn'
            },

            # Mobile Development
            'mobile_development': {
                'android', 'ios', 'react native', 'flutter', 'xamarin', 'swift',
                'kotlin', 'java', 'objective-c', 'xcode', 'android studio'
            },

            # Database & Storage
            'databases': {
                'sql', 'mysql', 'postgresql', 'oracle', 'sql server', 'sqlite',
                'mongodb', 'redis', 'cassandra', 'elasticsearch', 'dynamodb',
                'firebase', 'supabase', 'neo4j', 'influxdb'
            }
        }

        # Soft skills lexicon
        self.soft_skills = {
            'communication': {
                'communication', 'presentation', 'public speaking', 'writing',
                'verbal communication', 'written communication', 'interpersonal',
                'collaboration', 'teamwork', 'leadership', 'mentoring'
            },

            'problem_solving': {
                'problem solving', 'critical thinking', 'analytical thinking',
                'troubleshooting', 'debugging', 'optimization', 'efficiency',
                'innovation', 'creativity', 'adaptability', 'flexibility'
            },

            'project_management': {
                'project management', 'agile', 'scrum', 'kanban', 'planning',
                'organization', 'time management', 'prioritization', 'coordination',
                'risk management', 'quality assurance'
            },

            'business_acumen': {
                'business acumen', 'strategic thinking', 'market analysis',
                'customer focus', 'stakeholder management', 'budgeting',
                'cost analysis', 'roi', 'business development'
            }
        }

        # Create flattened skill sets for quick lookup
        self.all_technical_skills = set()
        for skill_set in self.technical_skills.values():
            self.all_technical_skills.update(skill_set)

        self.all_soft_skills = set()
        for skill_set in self.soft_skills.values():
            self.all_soft_skills.update(skill_set)

        # Combined skills for general matching
        self.all_skills = self.all_technical_skills.union(self.all_soft_skills)

    def extract_skills_from_text(self, text: str) -> Dict[str, List[str]]:
        """
        Extract skills from text input.

        Args:
            text: Input text to analyze

        Returns:
            Dictionary with 'technical' and 'soft' skill lists
        """
        if not text:
            return {'technical': [], 'soft': []}

        # Process text
        tokens = process_text(text, use_lemmatization=True, use_stemming=False)

        # Extract skills
        technical_skills = []
        soft_skills = []

        # Check for exact matches
        for token in tokens:
            token_lower = token.lower()

            if token_lower in self.all_technical_skills:
                technical_skills.append(token_lower)
            elif token_lower in self.all_soft_skills:
                soft_skills.append(token_lower)

        # Check for phrase matches (2-3 word combinations)
        phrases = self._extract_phrases(tokens)
        for phrase in phrases:
            phrase_lower = phrase.lower()

            if phrase_lower in self.all_technical_skills:
                technical_skills.append(phrase_lower)
            elif phrase_lower in self.all_soft_skills:
                soft_skills.append(phrase_lower)

        # Remove duplicates
        technical_skills = list(set(technical_skills))
        soft_skills = list(set(soft_skills))

        return {
            'technical': technical_skills,
            'soft': soft_skills
        }

    def _extract_phrases(self, tokens: List[str], max_length: int = 3) -> List[str]:
        """
        Extract phrases from tokens.

        Args:
            tokens: List of tokens
            max_length: Maximum phrase length

        Returns:
            List of phrases
        """
        phrases = []

        for length in range(2, max_length + 1):
            for i in range(len(tokens) - length + 1):
                phrase = ' '.join(tokens[i:i + length])
                phrases.append(phrase)

        return phrases

    def categorize_skills(self, skills: List[str]) -> Dict[str, List[str]]:
        """
        Categorize skills into their respective categories.

        Args:
            skills: List of skills to categorize

        Returns:
            Dictionary with categorized skills
        """
        categorized = defaultdict(list)

        for skill in skills:
            skill_lower = skill.lower()

            # Check technical skills
            for category, skill_set in self.technical_skills.items():
                if skill_lower in skill_set:
                    categorized[category].append(skill_lower)
                    break

            # Check soft skills
            for category, skill_set in self.soft_skills.items():
                if skill_lower in skill_set:
                    categorized[category].append(skill_lower)
                    break

            # If not categorized, add to general
            if not any(skill_lower in skill_set for skill_set in self.technical_skills.values()) and \
               not any(skill_lower in skill_set for skill_set in self.soft_skills.values()):
                categorized['general'].append(skill_lower)

        return dict(categorized)

    def get_skill_suggestions(self, partial_skill: str, max_suggestions: int = 5) -> List[str]:
        """
        Get skill suggestions based on partial input.

        Args:
            partial_skill: Partial skill name
            max_suggestions: Maximum number of suggestions

        Returns:
            List of skill suggestions
        """
        if not partial_skill:
            return []

        partial_lower = partial_skill.lower()
        suggestions = []

        # Check technical skills
        for skill in self.all_technical_skills:
            if partial_lower in skill.lower() and len(suggestions) < max_suggestions:
                suggestions.append(skill)

        # Check soft skills
        for skill in self.all_soft_skills:
            if partial_lower in skill.lower() and len(suggestions) < max_suggestions:
                suggestions.append(skill)

        return suggestions[:max_suggestions]

    def calculate_skill_match_score(self, user_skills: List[str], required_skills: List[str]) -> float:
        """
        Calculate skill match score between user and required skills.

        Args:
            user_skills: User's skills
            required_skills: Required skills for a position

        Returns:
            Match score between 0 and 1
        """
        if not required_skills:
            return 1.0

        if not user_skills:
            return 0.0

        # Normalize skills
        user_skills_set = {skill.lower() for skill in user_skills}
        required_skills_set = {skill.lower() for skill in required_skills}

        # Calculate intersection
        matched_skills = user_skills_set.intersection(required_skills_set)

        # Calculate score
        match_score = len(matched_skills) / len(required_skills_set)

        return match_score


# Global instance
skill_extractor = SkillExtractor()


def extract_skills_from_text(text: str) -> Dict[str, List[str]]:
    """Convenience function for skill extraction."""
    return skill_extractor.extract_skills_from_text(text)


def categorize_skills(skills: List[str]) -> Dict[str, List[str]]:
    """Convenience function for skill categorization."""
    return skill_extractor.categorize_skills(skills)


def get_skill_suggestions(partial_skill: str, max_suggestions: int = 5) -> List[str]:
    """Convenience function for skill suggestions."""
    return skill_extractor.get_skill_suggestions(partial_skill, max_suggestions)
