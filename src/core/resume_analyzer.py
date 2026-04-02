"""
Resume analysis and feedback generator using LLM integration.
This module adapts the functionality from the Node.js resume feedback project
into the Python/Flask PathPilot application.
"""

import os
from pypdf import PdfReader
from docx import Document
import json
import random
import re
from typing import Dict, List, Tuple, Optional
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class ResumeAnalyzer:
    """
    Class to handle resume analysis and feedback generation.
    Adapts the core functionality from the Node.js resume feedback project.
    """

    def __init__(self):
        """Initialize the resume analyzer with system prompts."""
        self.analysis_system_prompt = """You are an expert resume analyst and career advisor. Your task is to analyze resumes and provide detailed, actionable feedback.

Instructions:
1. Score the resume on a scale of 0-100 based on:
   - Content quality and relevance
   - Formatting and presentation
   - Clarity and conciseness
   - Keyword optimization for ATS systems
   - Professional language and tone

2. Provide specific, constructive feedback in JSON format with these exact keys:
   - score: Overall resume score (0-100)
   - ats_score: Applicant Tracking System compatibility score (0-100)
   - strengths: Array of 3-5 key strengths
   - weaknesses: Array of 3-5 areas for improvement
   - missing_keywords: Array of 5-10 industry-relevant keywords missing from the resume
   - rewrite_suggestions: Array of 3-5 specific suggestions to improve the resume

Return ONLY valid JSON with these keys. No explanations or extra text."""

        self.personal_brand_prompt = """You are a personal branding expert and career strategist. Your task is to analyze the resume for personal brand strength indicators.

Instructions:
1. Evaluate the personal brand strength on a scale of 0-100 based on:
   - Uniqueness of introduction/professional summary
   - Personality projection and authentic voice
   - Leadership indicators and initiative-taking
   - Soft-skill representation and interpersonal competencies
   - Consistency of messaging throughout the resume

2. Provide specific feedback in JSON format with these exact keys:
   - brand_score: Personal brand strength score (0-100)
   - uniqueness: Assessment of introduction/professional summary uniqueness
   - personality: Evaluation of personality projection
   - leadership: Analysis of leadership indicators
   - soft_skills: Review of soft-skill representation
   - consistency: Evaluation of messaging consistency
   - suggestions: Array of 3-5 specific suggestions to strengthen personal brand

Return ONLY valid JSON with these keys. No explanations or extra text."""

    def extract_text_from_pdf(self, pdf_buffer: bytes) -> str:
        """
        Extract text from PDF file buffer.

        Args:
            pdf_buffer: Bytes object containing PDF data

        Returns:
            Extracted text from PDF
        """
        try:
            from io import BytesIO
            pdf_stream = BytesIO(pdf_buffer)
            pdf_reader = PdfReader(pdf_stream)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {e}")
            raise ValueError(f"Failed to extract text from PDF: {str(e)}")

    def extract_text_from_docx(self, docx_buffer: bytes) -> str:
        """
        Extract text from DOCX file buffer.

        Args:
            docx_buffer: Bytes object containing DOCX data

        Returns:
            Extracted text from DOCX
        """
        try:
            from io import BytesIO
            docx_stream = BytesIO(docx_buffer)
            doc = Document(docx_stream)
            paragraphs = [paragraph.text for paragraph in doc.paragraphs]
            return "\n".join(paragraphs)
        except Exception as e:
            logger.error(f"Error extracting text from DOCX: {e}")
            raise ValueError(f"Failed to extract text from DOCX: {str(e)}")

    def extract_text_from_file(self, file_buffer: bytes, mime_type: str) -> str:
        """
        Extract text from file based on MIME type.

        Args:
            file_buffer: File content as bytes
            mime_type: MIME type of the file

        Returns:
            Extracted text from the file
        """
        if mime_type == 'application/pdf':
            return self.extract_text_from_pdf(file_buffer)
        elif mime_type == 'application/vnd.openxmlformats-officedocument.wordprocessingml.document':
            return self.extract_text_from_docx(file_buffer)
        else:
            raise ValueError(f'Unsupported file type: {mime_type}')

    def analyze_resume_mock(self, resume_text: str) -> Dict:
        """
        Mock function to analyze resume (in a real implementation, this would call an LLM API).

        Args:
            resume_text: Text content of the resume

        Returns:
            Analysis results in the specified JSON format
        """
        # Define sample data
        skills = ['JavaScript', 'React', 'Node.js', 'Python', 'SQL', 'MongoDB', 'AWS']
        strengths = [
            'Clear professional summary with relevant experience highlighted',
            'Quantified achievements with specific metrics (e.g., "improved response times by 40%")',
            'Well-organized work experience section with impactful bullet points',
            'Relevant technical skills section aligned with industry standards',
            'Consistent formatting and professional layout throughout'
        ]

        weaknesses = [
            'Some job descriptions lack specific metrics or quantifiable results',
            'Professional summary could be more targeted to specific roles',
            'Could benefit from more industry-specific action verbs',
            'Some sections lack white space for better readability',
            'Contact information section could be more prominent'
        ]

        missing_keywords = [
            'Agile methodology', 'Cloud computing', 'DevOps', 'CI/CD', 'Microservices',
            'RESTful APIs', 'Test-driven development', 'Scrum Master', 'Product management',
            'Data structures', 'Algorithms', 'System design'
        ]

        rewrite_suggestions = [
            'Rewrite job descriptions to begin with stronger action verbs',
            'Add more quantifiable metrics to achievements (e.g., percentages, dollar amounts, timeframes)',
            'Restructure professional summary to highlight unique value proposition',
            'Improve bullet point structure for better scanning by hiring managers',
            'Optimize keyword placement for better ATS compatibility'
        ]

        # Generate scores based on typical resume quality
        resume_score = random.randint(75, 95)  # 75-95
        ats_score = random.randint(70, 95)  # 70-95

        # Select random items from arrays
        random_strengths = random.sample(strengths, min(4, len(strengths)))
        random_weaknesses = random.sample(weaknesses, min(4, len(weaknesses)))
        random_keywords = random.sample(missing_keywords, min(8, len(missing_keywords)))
        random_suggestions = random.sample(rewrite_suggestions, min(4, len(rewrite_suggestions)))

        return {
            'score': resume_score,
            'ats_score': ats_score,
            'strengths': random_strengths,
            'weaknesses': random_weaknesses,
            'missing_keywords': random_keywords,
            'rewrite_suggestions': random_suggestions
        }

    def analyze_personal_brand_mock(self, resume_text: str) -> Dict:
        """
        Mock function to analyze personal brand strength (in a real implementation, this would call an LLM API).

        Args:
            resume_text: Text content of the resume

        Returns:
            Personal brand analysis results
        """
        uniqueness_assessments = [
            'Professional summary effectively captures unique value proposition',
            'Introduction lacks distinctive elements that differentiate from peers',
            'Summary combines common phrases without personal flair',
            'Opening statement creates memorable first impression'
        ]

        personality_evaluations = [
            'Authentic voice comes through in achievement descriptions',
            'Tone is consistent with professional persona throughout',
            'Writing style reflects genuine personality and enthusiasm',
            'Language feels generic and corporate rather than personal'
        ]

        leadership_indicators = [
            'Strong evidence of initiative-taking and ownership',
            'Leadership roles clearly articulated with impact metrics',
            'Examples of mentoring or team guidance provided',
            'Limited demonstration of influence beyond assigned duties'
        ]

        soft_skill_representations = [
            'Interpersonal competencies well-integrated throughout',
            'Communication strengths highlighted through collaborative projects',
            'Adaptability shown through diverse experience examples',
            'Emotional intelligence reflected in conflict resolution stories'
        ]

        consistency_evaluations = [
            'Messaging aligns across all sections and experiences',
            'Professional identity maintained from summary to closing',
            'Value proposition reinforced through specific examples',
            'Tone varies inconsistently between sections'
        ]

        improvement_suggestions = [
            'Infuse more distinctive personal anecdotes in professional summary',
            'Use more varied action verbs to showcase dynamic personality',
            'Add specific examples of mentorship or team leadership',
            'Integrate storytelling elements to make achievements memorable',
            'Ensure consistent tone and vocabulary throughout all sections'
        ]

        # Generate score based on typical brand strength
        brand_score = random.randint(60, 90)  # 60-90
        return {
            'brand_score': brand_score,
            'uniqueness': random.choice(uniqueness_assessments),
            'personality': random.choice(personality_evaluations),
            'leadership': random.choice(leadership_indicators),
            'soft_skills': random.choice(soft_skill_representations),
            'consistency': random.choice(consistency_evaluations),
            'suggestions': random.sample(improvement_suggestions, min(4, len(improvement_suggestions)))
        }

    def analyze_resume(self, resume_text: str) -> Dict:
        """
        Analyze resume and provide feedback.

        Args:
            resume_text: Text content of the resume

        Returns:
            Combined analysis results
        """
        # Analyze resume using mock LLM service
        analysis = self.analyze_resume_mock(resume_text)

        # Analyze personal brand strength
        personal_brand = self.analyze_personal_brand_mock(resume_text)

        # Combine analysis results
        full_analysis = {
            **analysis,
            'personal_brand': personal_brand
        }

        return full_analysis


# Global instance
resume_analyzer = ResumeAnalyzer()
