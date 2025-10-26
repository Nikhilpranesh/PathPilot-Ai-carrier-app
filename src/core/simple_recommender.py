"""
Simple career recommender that works without complex vectorization.
"""
from typing import List, Dict, Any
from dataclasses import dataclass


@dataclass
class SimpleCareerRecommendation:
    """Simple career recommendation."""
    career_title: str
    career_description: str
    match_score: float
    matching_skills: List[str]
    required_skills: List[str]
    salary_range: str
    growth_potential: str


class SimpleCareerRecommender:
    """Simple rule-based career recommender."""
    
    def __init__(self):
        """Initialize with predefined career data."""
        self.careers = [
            {
                'title': 'Data Scientist',
                'description': 'Analyze complex data to help organizations make better decisions using statistical methods and machine learning.',
                'required_skills': ['python', 'machine learning', 'statistics', 'sql', 'data analysis'],
                'related_interests': ['data science', 'artificial intelligence', 'research', 'problem solving'],
                'salary_range': '$80,000 - $150,000',
                'growth_potential': 'Excellent'
            },
            {
                'title': 'Software Engineer',
                'description': 'Design, develop, test, and maintain software applications and systems.',
                'required_skills': ['programming', 'java', 'python', 'javascript', 'problem solving'],
                'related_interests': ['software development', 'technology', 'problem solving'],
                'salary_range': '$70,000 - $140,000',
                'growth_potential': 'Excellent'
            },
            {
                'title': 'Web Developer',
                'description': 'Create and maintain websites and web applications using various programming languages and frameworks.',
                'required_skills': ['html', 'css', 'javascript', 'react', 'nodejs'],
                'related_interests': ['web development', 'design', 'technology'],
                'salary_range': '$60,000 - $120,000',
                'growth_potential': 'Very Good'
            },
            {
                'title': 'Machine Learning Engineer',
                'description': 'Develop and deploy machine learning models and AI systems for real-world applications.',
                'required_skills': ['python', 'machine learning', 'deep learning', 'tensorflow', 'pytorch'],
                'related_interests': ['artificial intelligence', 'data science', 'research'],
                'salary_range': '$90,000 - $160,000',
                'growth_potential': 'Excellent'
            },
            {
                'title': 'Data Analyst',
                'description': 'Collect, process, and analyze data to support business decision-making.',
                'required_skills': ['sql', 'excel', 'data analysis', 'statistics', 'visualization'],
                'related_interests': ['data science', 'business', 'analytics'],
                'salary_range': '$55,000 - $95,000',
                'growth_potential': 'Very Good'
            },
            {
                'title': 'Product Manager',
                'description': 'Lead product development strategy and coordinate cross-functional teams.',
                'required_skills': ['project management', 'communication', 'leadership', 'business analysis'],
                'related_interests': ['business', 'technology', 'leadership'],
                'salary_range': '$85,000 - $145,000',
                'growth_potential': 'Excellent'
            },
            {
                'title': 'UX/UI Designer',
                'description': 'Create user-centered design solutions for digital products and services.',
                'required_skills': ['design', 'figma', 'user research', 'prototyping', 'creativity'],
                'related_interests': ['design', 'creativity', 'user experience'],
                'salary_range': '$65,000 - $115,000',
                'growth_potential': 'Very Good'
            },
            {
                'title': 'DevOps Engineer',
                'description': 'Manage infrastructure, automate deployments, and ensure system reliability.',
                'required_skills': ['linux', 'docker', 'kubernetes', 'ci/cd', 'cloud computing'],
                'related_interests': ['technology', 'automation', 'infrastructure'],
                'salary_range': '$80,000 - $140,000',
                'growth_potential': 'Excellent'
            },
            {
                'title': 'Business Analyst',
                'description': 'Analyze business processes and recommend improvements using data insights.',
                'required_skills': ['business analysis', 'sql', 'communication', 'problem solving'],
                'related_interests': ['business', 'analytics', 'consulting'],
                'salary_range': '$60,000 - $110,000',
                'growth_potential': 'Good'
            },
            {
                'title': 'Cybersecurity Analyst',
                'description': 'Protect systems and networks from security threats and vulnerabilities.',
                'required_skills': ['security', 'networking', 'ethical hacking', 'risk assessment'],
                'related_interests': ['security', 'technology', 'problem solving'],
                'salary_range': '$75,000 - $130,000',
                'growth_potential': 'Excellent'
            }
        ]
    
    def get_recommendations(self, user_data: Dict[str, Any]) -> List[SimpleCareerRecommendation]:
        """
        Get career recommendations based on user skills and interests.
        
        Args:
            user_data: Dictionary with 'skills' and 'interests' lists
            
        Returns:
            List of career recommendations sorted by match score
        """
        user_skills = [s.lower().strip() for s in user_data.get('skills', [])]
        user_interests = [i.lower().strip() for i in user_data.get('interests', [])]
        
        recommendations = []
        
        for career in self.careers:
            # Calculate skill match
            career_skills = [s.lower() for s in career['required_skills']]
            matching_skills = [s for s in user_skills if any(cs in s or s in cs for cs in career_skills)]
            skill_match = len(matching_skills) / len(career_skills) if career_skills else 0
            
            # Calculate interest match
            career_interests = [i.lower() for i in career['related_interests']]
            interest_match = sum(1 for ui in user_interests if any(ci in ui or ui in ci for ci in career_interests))
            interest_match = interest_match / len(career_interests) if career_interests else 0
            
            # Overall match score (weighted)
            match_score = (skill_match * 0.7) + (interest_match * 0.3)
            
            # Only include careers with some match
            if match_score > 0.1:
                recommendations.append(SimpleCareerRecommendation(
                    career_title=career['title'],
                    career_description=career['description'],
                    match_score=match_score,
                    matching_skills=matching_skills,
                    required_skills=career['required_skills'],
                    salary_range=career['salary_range'],
                    growth_potential=career['growth_potential']
                ))
        
        # Sort by match score
        recommendations.sort(key=lambda x: x.match_score, reverse=True)
        
        return recommendations[:10]  # Return top 10
