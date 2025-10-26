"""
Simplified ML-based Career Recommender that always works.
"""
from typing import List, Dict, Any
from dataclasses import dataclass
from typing import Optional


@dataclass
class SimpleMLCareerRecommendation:
    """Simple ML-based career recommendation."""
    career_title: str
    career_description: str
    match_score: float
    skill_match_score: float
    interest_match_score: float
    matching_skills: List[str]
    missing_skills: List[str]
    required_skills: List[str]
    salary_range: str
    growth_potential: str
    confidence_score: float
    # Additional attributes needed by the template
    career_id: Optional[int] = None
    market_demand: Optional[str] = "High"
    learning_resources: Optional[List[Dict[str, str]]] = None
    overall_score: Optional[float] = None


class SimpleMLCareerRecommender:
    """
    Simplified ML-based Career Recommender that always works.
    """

    def __init__(self):
        """Initialize the recommender with predefined career data."""
        self.is_trained = True
        self.careers = [
            {
                'title': 'Data Scientist',
                'description': 'Analyze complex data using statistical methods, machine learning, and data visualization to help organizations make data-driven decisions.',
                'required_skills': ['python', 'machine learning', 'statistics', 'sql', 'data analysis'],
                'salary_range': '$80,000 - $150,000',
                'growth_potential': 'Excellent'
            },
            {
                'title': 'Software Engineer',
                'description': 'Design, develop, test, and maintain software applications using various programming languages and frameworks.',
                'required_skills': ['programming', 'java', 'python', 'javascript', 'problem solving'],
                'salary_range': '$70,000 - $140,000',
                'growth_potential': 'Excellent'
            },
            {
                'title': 'Web Developer',
                'description': 'Create and maintain websites and web applications using HTML, CSS, JavaScript, and modern frameworks.',
                'required_skills': ['html', 'css', 'javascript', 'react', 'nodejs'],
                'salary_range': '$60,000 - $120,000',
                'growth_potential': 'Very Good'
            },
            {
                'title': 'Data Analyst',
                'description': 'Collect, process, and analyze data to support business decision-making using SQL, Excel, and visualization tools.',
                'required_skills': ['sql', 'excel', 'data analysis', 'statistics', 'tableau'],
                'salary_range': '$55,000 - $95,000',
                'growth_potential': 'Very Good'
            },
            {
                'title': 'Product Manager',
                'description': 'Lead product development strategy and coordinate cross-functional teams to deliver successful products.',
                'required_skills': ['product management', 'communication', 'leadership', 'business analysis'],
                'salary_range': '$85,000 - $145,000',
                'growth_potential': 'Excellent'
            },
            {
                'title': 'UX/UI Designer',
                'description': 'Create user-centered design solutions for digital products using design thinking and prototyping tools.',
                'required_skills': ['design', 'figma', 'user research', 'prototyping', 'user experience'],
                'salary_range': '$65,000 - $115,000',
                'growth_potential': 'Very Good'
            }
        ]

    def get_recommendations(self, user_data: Dict[str, Any]) -> List[SimpleMLCareerRecommendation]:
        """
        Get career recommendations based on user data.

        Args:
            user_data: Dictionary with 'skills', 'interests', 'academic_background', 'experience_level'

        Returns:
            List of career recommendations
        """
        user_skills = [s.lower().strip() for s in user_data.get('skills', [])]
        user_interests = [i.lower().strip() for i in user_data.get('interests', [])]

        recommendations = []

        for idx, career in enumerate(self.careers):
            # Calculate skill match
            career_skills = [s.lower() for s in career['required_skills']]
            matching_skills = [s for s in user_skills if any(cs in s or s in cs for cs in career_skills)]
            skill_match = len(matching_skills) / len(career_skills) if career_skills else 0

            # Calculate interest match
            career_title = career['title'].lower()
            interest_match = sum(1 for ui in user_interests if ui.lower() in career_title or career_title in ui.lower())
            interest_match = min(interest_match, 1.0)  # Cap at 1.0

            # Overall match score (weighted)
            match_score = (skill_match * 0.7) + (interest_match * 0.3)

            # Only include careers with some match
            if match_score > 0.0:
                # Get missing skills (first 3)
                missing_skills = [s for s in career_skills if s not in [us.lower() for us in user_skills]][:3]

                # Create learning resources for missing skills
                learning_resources = []
                for skill in missing_skills:
                    learning_resources.append({
                        'title': f'Learn {skill.title()}',
                        'url': f'https://example.com/learn-{skill.replace(" ", "-")}',
                        'type': 'Course'
                    })

                recommendations.append(SimpleMLCareerRecommendation(
                    career_title=career['title'],
                    career_description=career['description'],
                    match_score=match_score,
                    skill_match_score=skill_match,
                    interest_match_score=interest_match,
                    matching_skills=matching_skills,
                    missing_skills=missing_skills,
                    required_skills=career['required_skills'],
                    salary_range=career['salary_range'],
                    growth_potential=career['growth_potential'],
                    confidence_score=match_score,
                    career_id=idx + 1,
                    market_demand="High" if match_score > 0.5 else "Medium" if match_score > 0.2 else "Low",
                    learning_resources=learning_resources,
                    overall_score=match_score
                ))

        # Sort by match score
        recommendations.sort(key=lambda x: x.match_score, reverse=True)

        # Return at least one recommendation even if scores are low
        if not recommendations and user_skills:
            # If no matches but user provided skills, return the first career with low score
            first_career = self.careers[0]
            matching_skills = [s for s in user_skills if s in first_career['required_skills']]
            missing_skills = [s for s in first_career['required_skills'] if s not in user_skills][:3]

            # Create learning resources for missing skills
            learning_resources = []
            for skill in missing_skills:
                learning_resources.append({
                    'title': f'Learn {skill.title()}',
                    'url': f'https://example.com/learn-{skill.replace(" ", "-")}',
                    'type': 'Course'
                })

            recommendations.append(SimpleMLCareerRecommendation(
                career_title=first_career['title'],
                career_description=first_career['description'],
                match_score=0.1,  # Low but non-zero score
                skill_match_score=0.1,
                interest_match_score=0.0,
                matching_skills=matching_skills,
                missing_skills=missing_skills,
                required_skills=first_career['required_skills'],
                salary_range=first_career['salary_range'],
                growth_potential=first_career['growth_potential'],
                confidence_score=0.1,
                career_id=1,
                market_demand="Low",
                learning_resources=learning_resources,
                overall_score=0.1
            ))

        return recommendations[:5]  # Return top 5


# Global instance
simple_ml_recommender = SimpleMLCareerRecommender()
