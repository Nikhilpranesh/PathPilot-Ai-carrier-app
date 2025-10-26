"""
Machine Learning-based Career Recommender using scikit-learn.
This module trains a model on career data to provide intelligent recommendations.
"""
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
import pickle
import os
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class MLCareerRecommendation:
    """ML-based career recommendation."""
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


class MLCareerRecommender:
    """
    Machine Learning-based Career Recommender.
    Uses TF-IDF vectorization and cosine similarity for matching.
    """
    
    def __init__(self, model_path: str = None):
        """Initialize the ML recommender."""
        self.model_path = model_path or 'models/ml_career_model.pkl'
        self.vectorizer = None
        self.career_vectors = None
        self.career_data = None
        self.scaler = StandardScaler()
        self.is_trained = False
        
        # Try to load existing model
        if os.path.exists(self.model_path):
            self.load_model()
    
    def prepare_training_data(self) -> pd.DataFrame:
        """
        Prepare comprehensive training data for the ML model.
        In production, this would come from a database.
        """
        careers_data = [
            {
                'title': 'Data Scientist',
                'description': 'Analyze complex data using statistical methods, machine learning, and data visualization to help organizations make data-driven decisions.',
                'required_skills': ['python', 'machine learning', 'statistics', 'sql', 'data analysis', 'pandas', 'numpy', 'scikit-learn'],
                'preferred_skills': ['deep learning', 'tensorflow', 'pytorch', 'big data', 'spark'],
                'related_interests': ['data science', 'artificial intelligence', 'research', 'analytics', 'problem solving'],
                'academic_backgrounds': ['computer science', 'mathematics', 'statistics', 'engineering'],
                'experience_levels': ['intermediate', 'advanced', 'expert'],
                'salary_range': '$80,000 - $150,000',
                'growth_potential': 'Excellent',
                'job_outlook': 'Very High Demand',
                'industry': 'Technology'
            },
            {
                'title': 'Machine Learning Engineer',
                'description': 'Design, build, and deploy machine learning models and AI systems for production environments.',
                'required_skills': ['python', 'machine learning', 'deep learning', 'tensorflow', 'pytorch', 'algorithms', 'mathematics'],
                'preferred_skills': ['mlops', 'kubernetes', 'docker', 'cloud computing', 'distributed systems'],
                'related_interests': ['artificial intelligence', 'deep learning', 'research', 'automation'],
                'academic_backgrounds': ['computer science', 'engineering', 'mathematics', 'physics'],
                'experience_levels': ['intermediate', 'advanced', 'expert'],
                'salary_range': '$90,000 - $160,000',
                'growth_potential': 'Excellent',
                'job_outlook': 'Very High Demand',
                'industry': 'Technology'
            },
            {
                'title': 'Software Engineer',
                'description': 'Design, develop, test, and maintain software applications using various programming languages and frameworks.',
                'required_skills': ['programming', 'java', 'python', 'javascript', 'algorithms', 'data structures', 'git'],
                'preferred_skills': ['system design', 'databases', 'cloud computing', 'devops', 'agile'],
                'related_interests': ['software development', 'technology', 'problem solving', 'innovation'],
                'academic_backgrounds': ['computer science', 'engineering', 'information technology'],
                'experience_levels': ['beginner', 'intermediate', 'advanced', 'expert'],
                'salary_range': '$70,000 - $140,000',
                'growth_potential': 'Excellent',
                'job_outlook': 'High Demand',
                'industry': 'Technology'
            },
            {
                'title': 'Web Developer',
                'description': 'Create and maintain websites and web applications using HTML, CSS, JavaScript, and modern frameworks.',
                'required_skills': ['html', 'css', 'javascript', 'react', 'nodejs', 'responsive design'],
                'preferred_skills': ['typescript', 'vue', 'angular', 'webpack', 'sass', 'rest api'],
                'related_interests': ['web development', 'design', 'user experience', 'frontend', 'backend'],
                'academic_backgrounds': ['computer science', 'web development', 'design', 'self-taught'],
                'experience_levels': ['beginner', 'intermediate', 'advanced'],
                'salary_range': '$60,000 - $120,000',
                'growth_potential': 'Very Good',
                'job_outlook': 'High Demand',
                'industry': 'Technology'
            },
            {
                'title': 'Data Analyst',
                'description': 'Collect, process, and analyze data to support business decisions using SQL, Excel, and visualization tools.',
                'required_skills': ['sql', 'excel', 'data analysis', 'statistics', 'tableau', 'power bi'],
                'preferred_skills': ['python', 'r', 'data visualization', 'business intelligence'],
                'related_interests': ['data analysis', 'business', 'analytics', 'reporting'],
                'academic_backgrounds': ['business', 'economics', 'mathematics', 'statistics'],
                'experience_levels': ['beginner', 'intermediate', 'advanced'],
                'salary_range': '$55,000 - $95,000',
                'growth_potential': 'Very Good',
                'job_outlook': 'High Demand',
                'industry': 'Business/Technology'
            },
            {
                'title': 'DevOps Engineer',
                'description': 'Manage infrastructure, automate deployments, and ensure system reliability using cloud platforms and CI/CD tools.',
                'required_skills': ['linux', 'docker', 'kubernetes', 'ci/cd', 'cloud computing', 'scripting', 'automation'],
                'preferred_skills': ['aws', 'azure', 'terraform', 'ansible', 'monitoring', 'security'],
                'related_interests': ['infrastructure', 'automation', 'cloud', 'system administration'],
                'academic_backgrounds': ['computer science', 'engineering', 'information technology'],
                'experience_levels': ['intermediate', 'advanced', 'expert'],
                'salary_range': '$80,000 - $140,000',
                'growth_potential': 'Excellent',
                'job_outlook': 'Very High Demand',
                'industry': 'Technology'
            },
            {
                'title': 'Product Manager',
                'description': 'Lead product development strategy, coordinate cross-functional teams, and drive product vision.',
                'required_skills': ['product management', 'communication', 'leadership', 'business analysis', 'agile', 'strategy'],
                'preferred_skills': ['data analysis', 'user research', 'roadmapping', 'stakeholder management'],
                'related_interests': ['business', 'technology', 'leadership', 'innovation', 'strategy'],
                'academic_backgrounds': ['business', 'computer science', 'engineering', 'mba'],
                'experience_levels': ['intermediate', 'advanced', 'expert'],
                'salary_range': '$85,000 - $145,000',
                'growth_potential': 'Excellent',
                'job_outlook': 'High Demand',
                'industry': 'Business/Technology'
            },
            {
                'title': 'UX/UI Designer',
                'description': 'Create user-centered design solutions for digital products using design thinking and prototyping tools.',
                'required_skills': ['design', 'figma', 'user research', 'prototyping', 'wireframing', 'user experience'],
                'preferred_skills': ['adobe xd', 'sketch', 'user testing', 'interaction design', 'design systems'],
                'related_interests': ['design', 'creativity', 'user experience', 'visual design', 'psychology'],
                'academic_backgrounds': ['design', 'human-computer interaction', 'psychology', 'arts'],
                'experience_levels': ['beginner', 'intermediate', 'advanced'],
                'salary_range': '$65,000 - $115,000',
                'growth_potential': 'Very Good',
                'job_outlook': 'Good Demand',
                'industry': 'Design/Technology'
            },
            {
                'title': 'Business Analyst',
                'description': 'Analyze business processes, identify improvements, and bridge the gap between business and technology.',
                'required_skills': ['business analysis', 'sql', 'communication', 'requirements gathering', 'process modeling'],
                'preferred_skills': ['data analysis', 'project management', 'agile', 'stakeholder management'],
                'related_interests': ['business', 'analytics', 'consulting', 'problem solving'],
                'academic_backgrounds': ['business', 'economics', 'management', 'information systems'],
                'experience_levels': ['beginner', 'intermediate', 'advanced'],
                'salary_range': '$60,000 - $110,000',
                'growth_potential': 'Good',
                'job_outlook': 'Moderate Demand',
                'industry': 'Business'
            },
            {
                'title': 'Cybersecurity Analyst',
                'description': 'Protect systems and networks from security threats, conduct vulnerability assessments, and respond to incidents.',
                'required_skills': ['security', 'networking', 'ethical hacking', 'risk assessment', 'incident response'],
                'preferred_skills': ['penetration testing', 'siem', 'cryptography', 'compliance', 'forensics'],
                'related_interests': ['security', 'technology', 'problem solving', 'investigation'],
                'academic_backgrounds': ['computer science', 'cybersecurity', 'information technology'],
                'experience_levels': ['intermediate', 'advanced', 'expert'],
                'salary_range': '$75,000 - $130,000',
                'growth_potential': 'Excellent',
                'job_outlook': 'Very High Demand',
                'industry': 'Technology/Security'
            },
            {
                'title': 'Cloud Architect',
                'description': 'Design and implement cloud computing strategies and solutions using AWS, Azure, or Google Cloud.',
                'required_skills': ['cloud computing', 'aws', 'azure', 'architecture', 'networking', 'security'],
                'preferred_skills': ['terraform', 'kubernetes', 'microservices', 'serverless', 'cost optimization'],
                'related_interests': ['cloud', 'infrastructure', 'architecture', 'scalability'],
                'academic_backgrounds': ['computer science', 'engineering', 'information technology'],
                'experience_levels': ['advanced', 'expert'],
                'salary_range': '$100,000 - $170,000',
                'growth_potential': 'Excellent',
                'job_outlook': 'Very High Demand',
                'industry': 'Technology'
            },
            {
                'title': 'Full Stack Developer',
                'description': 'Work on both frontend and backend development, building complete web applications from start to finish.',
                'required_skills': ['javascript', 'react', 'nodejs', 'databases', 'html', 'css', 'rest api'],
                'preferred_skills': ['typescript', 'mongodb', 'postgresql', 'docker', 'git', 'testing'],
                'related_interests': ['web development', 'full stack', 'technology', 'problem solving'],
                'academic_backgrounds': ['computer science', 'web development', 'self-taught'],
                'experience_levels': ['intermediate', 'advanced', 'expert'],
                'salary_range': '$75,000 - $135,000',
                'growth_potential': 'Excellent',
                'job_outlook': 'High Demand',
                'industry': 'Technology'
            }
        ]
        
        return pd.DataFrame(careers_data)
    
    def train_model(self):
        """
        Train the ML model on career data.
        Uses TF-IDF vectorization for text features.
        """
        logger.info("Training ML Career Recommender...")
        
        # Prepare training data
        self.career_data = self.prepare_training_data()
        
        # Create combined text features for each career
        career_texts = []
        for _, career in self.career_data.iterrows():
            # Combine all text features
            text = f"{career['title']} {career['description']} "
            text += ' '.join(career['required_skills']) + ' '
            text += ' '.join(career['preferred_skills']) + ' '
            text += ' '.join(career['related_interests'])
            career_texts.append(text.lower())
        
        # Train TF-IDF vectorizer
        self.vectorizer = TfidfVectorizer(
            max_features=500,
            min_df=1,
            max_df=0.9,
            ngram_range=(1, 2),
            stop_words='english'
        )
        
        self.career_vectors = self.vectorizer.fit_transform(career_texts)
        self.is_trained = True
        
        logger.info(f"Model trained on {len(self.career_data)} careers")
        logger.info(f"Feature dimensions: {self.career_vectors.shape}")
        
        # Save the model
        self.save_model()
    
    def get_recommendations(self, user_data: Dict[str, Any]) -> List[MLCareerRecommendation]:
        """
        Get ML-based career recommendations.
        
        Args:
            user_data: Dictionary with 'skills', 'interests', 'academic_background', 'experience_level'
            
        Returns:
            List of ML career recommendations sorted by match score
        """
        if not self.is_trained:
            logger.warning("Model not trained, training now...")
            self.train_model()
        
        # Extract user data
        user_skills = [s.lower().strip() for s in user_data.get('skills', [])]
        user_interests = [i.lower().strip() for i in user_data.get('interests', [])]
        academic_bg = user_data.get('academic_background', '').lower()
        experience = user_data.get('experience_level', 'beginner').lower()
        
        # Create user text vector
        user_text = ' '.join(user_skills) + ' ' + ' '.join(user_interests)
        if academic_bg:
            user_text += ' ' + academic_bg
        
        user_vector = self.vectorizer.transform([user_text.lower()])
        
        # Calculate cosine similarity with all careers
        similarities = cosine_similarity(user_vector, self.career_vectors)[0]
        
        # Create recommendations
        recommendations = []
        for idx, similarity in enumerate(similarities):
            career = self.career_data.iloc[idx]
            
            # Calculate detailed match scores
            skill_match = self._calculate_skill_match(user_skills, career['required_skills'])
            interest_match = self._calculate_interest_match(user_interests, career['related_interests'])
            
            # Overall match score (weighted combination)
            match_score = (
                similarity * 0.4 +  # TF-IDF similarity
                skill_match * 0.4 +  # Skill match
                interest_match * 0.2  # Interest match
            )
            
            # Experience level bonus
            if experience in career['experience_levels']:
                match_score *= 1.1  # 10% bonus
            
            # Academic background bonus
            if academic_bg and academic_bg in [bg.lower() for bg in career['academic_backgrounds']]:
                match_score *= 1.05  # 5% bonus
            
            # Cap at 1.0
            match_score = min(match_score, 1.0)
            
            # Only include careers with reasonable match
            if match_score > 0.15:
                matching_skills = [s for s in user_skills if s in [rs.lower() for rs in career['required_skills']]]
                missing_skills = [s for s in career['required_skills'] if s.lower() not in [us.lower() for us in user_skills]]
                
                recommendations.append(MLCareerRecommendation(
                    career_title=career['title'],
                    career_description=career['description'],
                    match_score=match_score,
                    skill_match_score=skill_match,
                    interest_match_score=interest_match,
                    matching_skills=matching_skills,
                    missing_skills=missing_skills[:5],  # Top 5 missing skills
                    required_skills=career['required_skills'],
                    salary_range=career['salary_range'],
                    growth_potential=career['growth_potential'],
                    confidence_score=similarity
                ))
        
        # Sort by match score
        recommendations.sort(key=lambda x: x.match_score, reverse=True)
        
        return recommendations[:10]
    
    def _calculate_skill_match(self, user_skills: List[str], required_skills: List[str]) -> float:
        """Calculate skill match score."""
        if not required_skills:
            return 0.0
        
        required_lower = [s.lower() for s in required_skills]
        matching = sum(1 for skill in user_skills if skill.lower() in required_lower)
        
        return matching / len(required_skills)
    
    def _calculate_interest_match(self, user_interests: List[str], career_interests: List[str]) -> float:
        """Calculate interest match score."""
        if not career_interests:
            return 0.0
        
        career_lower = [i.lower() for i in career_interests]
        matching = sum(1 for interest in user_interests if interest.lower() in career_lower)
        
        return matching / len(career_interests) if career_interests else 0.0
    
    def save_model(self):
        """Save the trained model to disk."""
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        
        model_data = {
            'vectorizer': self.vectorizer,
            'career_vectors': self.career_vectors,
            'career_data': self.career_data,
            'is_trained': self.is_trained
        }
        
        with open(self.model_path, 'wb') as f:
            pickle.dump(model_data, f)
        
        logger.info(f"Model saved to {self.model_path}")
    
    def load_model(self):
        """Load a trained model from disk."""
        try:
            with open(self.model_path, 'rb') as f:
                model_data = pickle.load(f)
            
            self.vectorizer = model_data['vectorizer']
            self.career_vectors = model_data['career_vectors']
            self.career_data = model_data['career_data']
            self.is_trained = model_data['is_trained']
            
            logger.info(f"Model loaded from {self.model_path}")
        except Exception as e:
            logger.warning(f"Could not load model: {e}")
            self.is_trained = False


# Global instance
ml_recommender = MLCareerRecommender()
