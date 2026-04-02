"""
MongoDB schemas using Pydantic for data validation.
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, validator
from bson import ObjectId

class PyObjectId(str):
    """Custom ObjectId for Pydantic v2 compatibility."""

    @classmethod
    def __get_pydantic_core_schema__(cls, source_type, handler):
        from pydantic_core import core_schema
        return core_schema.union_schema([
            core_schema.is_instance_schema(ObjectId),
            core_schema.chain_schema([
                core_schema.str_schema(),
                core_schema.no_info_plain_validator_function(cls.validate),
            ])
        ])

    @classmethod
    def validate(cls, v):
        if isinstance(v, ObjectId):
            return str(v)
        if isinstance(v, str):
            if not ObjectId.is_valid(v):
                raise ValueError("Invalid ObjectId")
            return v
        raise ValueError("Invalid ObjectId")

class UserSchema(BaseModel):
    """User schema for authentication and profile management."""

    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    username: str = Field(..., min_length=3, max_length=50)
    email: str
    password_hash: str
    first_name: Optional[str] = Field(None, max_length=50)
    last_name: Optional[str] = Field(None, max_length=50)
    is_active: bool = Field(default=True)
    is_verified: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    last_login: Optional[datetime] = None

    class Config:
        populate_by_name = True
        json_schema_extra = {
            "example": {
                "username": "john_doe",
                "email": "john.doe@example.com",
                "first_name": "John",
                "last_name": "Doe"
            }
        }

class ProfileSchema(BaseModel):
    """User profile schema for skills, interests, and academic information."""

    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    user_id: PyObjectId
    academic_background: Optional[str] = Field(None, max_length=200)
    experience_level: str = Field(..., pattern="^(beginner|intermediate|advanced|expert)$")
    skills: List[str] = Field(default_factory=list)
    interests: List[str] = Field(default_factory=list)
    education: Optional[Dict[str, Any]] = None
    work_experience: Optional[List[Dict[str, Any]]] = None
    certifications: Optional[List[str]] = Field(default_factory=list)
    languages: Optional[List[str]] = Field(default_factory=list)
    location: Optional[str] = None
    bio: Optional[str] = Field(None, max_length=500)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    @validator('skills', 'interests', 'certifications', 'languages')
    def validate_list_items(cls, v):
        if v is not None:
            return [item.lower().strip() for item in v if item.strip()]
        return v

    class Config:
        populate_by_name = True
        json_schema_extra = {
            "example": {
                "user_id": "507f1f77bcf86cd799439011",
                "academic_background": "Computer Science Bachelor's Degree",
                "experience_level": "intermediate",
                "skills": ["python", "machine learning", "data analysis"],
                "interests": ["artificial intelligence", "data science", "web development"]
            }
        }

class CareerSchema(BaseModel):
    """Career path schema with required skills and market information."""

    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    title: str = Field(..., max_length=100)
    description: str = Field(..., max_length=1000)
    category: str = Field(..., max_length=50)
    required_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)
    soft_skills: List[str] = Field(default_factory=list)
    salary_range: Optional[Dict[str, int]] = None
    growth_potential: str = Field(..., pattern="^(low|medium|high|very_high)$")
    job_outlook: str = Field(..., pattern="^(poor|fair|good|excellent)$")
    future_scope: str = Field(..., max_length=500)
    learning_resources: List[Dict[str, Any]] = Field(default_factory=list)
    market_demand_score: Optional[float] = Field(None, ge=0, le=100)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    @validator('required_skills', 'preferred_skills', 'soft_skills')
    def validate_skills(cls, v):
        if v is not None:
            return [skill.lower().strip() for skill in v if skill.strip()]
        return v

    class Config:
        populate_by_name = True
        json_schema_extra = {
            "example": {
                "title": "Data Scientist",
                "description": "Analyze complex data to help organizations make better decisions.",
                "category": "Technology",
                "required_skills": ["python", "machine learning", "statistics"],
                "growth_potential": "high",
                "job_outlook": "excellent",
                "future_scope": "High demand for data scientists expected to continue with AI/ML growth."
            }
        }

class AssessmentSchema(BaseModel):
    """Career assessment schema for storing user assessment results."""

    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    user_id: PyObjectId
    skills: List[str] = Field(default_factory=list)
    interests: List[str] = Field(default_factory=list)
    academic_background: Optional[str] = None
    experience_level: str
    recommendations: List[Dict[str, Any]] = Field(default_factory=list)
    assessment_score: Optional[float] = Field(None, ge=0, le=100)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    @validator('skills', 'interests')
    def validate_list_items(cls, v):
        if v is not None:
            return [item.lower().strip() for item in v if item.strip()]
        return v

    class Config:
        populate_by_name = True
        json_schema_extra = {
            "example": {
                "user_id": "507f1f77bcf86cd799439011",
                "skills": ["python", "machine learning"],
                "interests": ["data science", "artificial intelligence"],
                "experience_level": "intermediate"
            }
        }

class JobTrendSchema(BaseModel):
    """Job market trends schema for career demand and salary information."""

    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    career_id: PyObjectId
    date: datetime = Field(default_factory=datetime.utcnow)
    demand_score: float = Field(..., ge=0, le=100)
    growth_rate: float = Field(..., ge=-100, le=100)
    job_postings: int = Field(..., ge=0)
    salary_trend: str = Field(..., pattern="^(decreasing|stable|increasing)$")
    market_status: str = Field(..., pattern="^(saturated|balanced|growing|booming)$")
    top_locations: List[str] = Field(default_factory=list)
    industry_trends: Optional[Dict[str, Any]] = None
    source: str = Field(..., max_length=100)

    class Config:
        populate_by_name = True
        json_schema_extra = {
            "example": {
                "career_id": "507f1f77bcf86cd799439011",
                "demand_score": 85.5,
                "growth_rate": 12.3,
                "job_postings": 1500,
                "salary_trend": "increasing",
                "market_status": "growing",
                "source": "Adzuna API"
            }
        }

class LearningResourceSchema(BaseModel):
    """Learning resource schema for educational materials."""

    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    title: str = Field(..., max_length=200)
    description: str = Field(..., max_length=1000)
    url: str
    type: str = Field(..., pattern="^(course|book|video|article|tutorial|project|certification)$")
    difficulty: str = Field(..., pattern="^(beginner|intermediate|advanced)$")
    cost: str = Field(..., pattern="^(free|low|medium|high|premium)$")
    duration: Optional[str] = None
    provider: str = Field(..., max_length=100)
    tags: List[str] = Field(default_factory=list)
    rating: Optional[float] = Field(None, ge=0, le=5)
    reviews_count: Optional[int] = Field(None, ge=0)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    @validator('tags')
    def validate_tags(cls, v):
        if v is not None:
            return [tag.lower().strip() for tag in v if tag.strip()]
        return v

    class Config:
        populate_by_name = True
        json_schema_extra = {
            "example": {
                "title": "Python for Data Science",
                "description": "Comprehensive course covering Python fundamentals for data analysis.",
                "url": "https://example.com/python-data-science",
                "type": "course",
                "difficulty": "beginner",
                "cost": "free",
                "provider": "Coursera",
                "tags": ["python", "data science", "programming"]
            }
        }
