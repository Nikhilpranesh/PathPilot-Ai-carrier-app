"""
API routes for the Career Path Advisor.

This module defines all REST API endpoints for the application.
"""

from flask import Blueprint, request, jsonify, current_app
from marshmallow import Schema, fields, ValidationError
from typing import Dict, Any, List
import logging

from ..core.recommender import CareerRecommender, CareerRecommendation
from ..core.resources import resource_manager
from ..core.job_trends.service import job_trends_service

# Create blueprint
api_bp = Blueprint('api', __name__)

# Import and register other API blueprints
from .auth import auth_bp
from .recommendations import recommendations_bp

# Register blueprints
api_bp.register_blueprint(auth_bp, url_prefix='/users')
api_bp.register_blueprint(recommendations_bp, url_prefix='/recommend')

# Schemas for request validation
class CareerRecommendationRequest(Schema):
    skills = fields.List(fields.Str(), required=True)
    interests = fields.List(fields.Str(), required=False)
    academic_background = fields.Str(required=False)
    experience_level = fields.Str(required=False)
    max_recommendations = fields.Int(required=False)

class ResourceSearchRequest(Schema):
    skills = fields.List(fields.Str(), required=True)
    difficulty_level = fields.Str(required=False)
    resource_type = fields.Str(required=False)
    max_results = fields.Int(required=False)

class JobTrendsRequest(Schema):
    career_title = fields.Str(required=True)
    country = fields.Str(required=False)

# Initialize recommender
career_recommender = CareerRecommender()

@api_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'service': 'Career Path Advisor API',
        'version': '1.0.0'
    })

@api_bp.route('/recommendations', methods=['POST'])
def get_career_recommendations():
    """Get career recommendations based on user input."""
    try:
        # Validate request data
        schema = CareerRecommendationRequest()
        data = schema.load(request.json)

        # Get recommendations
        recommendations = career_recommender.get_recommendations(data)

        # Convert to serializable format
        serialized_recommendations = []
        for rec in recommendations:
            serialized_rec = {
                'career_id': rec.career_id,
                'career_title': rec.career_title,
                'career_description': rec.career_description,
                'similarity_score': round(rec.similarity_score, 3),
                'skill_match_score': round(rec.skill_match_score, 3),
                'interest_match_score': round(rec.interest_match_score, 3),
                'market_trend_score': round(rec.market_trend_score, 3),
                'overall_score': round(rec.overall_score, 3),
                'matching_skills': rec.matching_skills,
                'missing_skills': rec.missing_skills,
                'learning_resources': rec.learning_resources,
                'market_demand': rec.market_demand,
                'salary_range': rec.salary_range,
                'growth_potential': rec.growth_potential
            }
            serialized_recommendations.append(serialized_rec)

        return jsonify({
            'success': True,
            'recommendations': serialized_recommendations,
            'total_count': len(serialized_recommendations),
            'user_input': data
        }), 200

    except ValidationError as e:
        return jsonify({
            'success': False,
            'error': 'Validation error',
            'details': e.messages
        }), 400

    except Exception as e:
        current_app.logger.error(f"Error getting recommendations: {e}")
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'message': 'An error occurred while processing your request'
        }), 500

@api_bp.route('/resources', methods=['POST'])
def search_learning_resources():
    """Search for learning resources based on skills."""
    try:
        # Validate request data
        schema = ResourceSearchRequest()
        data = schema.load(request.json)

        # Get resources
        resources = resource_manager.get_resources_for_skills(
            skills=data['skills'],
            difficulty_level=data.get('difficulty_level'),
            resource_type=data.get('resource_type'),
            max_results=data.get('max_results', 10)
        )

        # Convert to serializable format
        serialized_resources = []
        for resource in resources:
            serialized_resource = {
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
            serialized_resources.append(serialized_resource)

        return jsonify({
            'success': True,
            'resources': serialized_resources,
            'total_count': len(serialized_resources),
            'search_criteria': data
        }), 200

    except ValidationError as e:
        return jsonify({
            'success': False,
            'error': 'Validation error',
            'details': e.messages
        }), 400

    except Exception as e:
        current_app.logger.error(f"Error searching resources: {e}")
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'message': 'An error occurred while searching resources'
        }), 500

@api_bp.route('/resources/<resource_id>', methods=['GET'])
def get_learning_resource(resource_id: str):
    """Get a specific learning resource by ID."""
    try:
        resource = resource_manager.get_resource_by_id(resource_id)

        if not resource:
            return jsonify({
                'success': False,
                'error': 'Resource not found',
                'message': f'No resource found with ID: {resource_id}'
            }), 404

        # Convert to serializable format
        serialized_resource = {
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

        return jsonify({
            'success': True,
            'resource': serialized_resource
        }), 200

    except Exception as e:
        current_app.logger.error(f"Error getting resource {resource_id}: {e}")
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'message': 'An error occurred while retrieving the resource'
        }), 500

@api_bp.route('/trends', methods=['POST'])
def get_job_trends():
    """Get job market trends for a specific career."""
    try:
        # Validate request data
        schema = JobTrendsRequest()
        data = schema.load(request.json)

        # Get trends
        trends = job_trends_service.get_career_trends(
            career_title=data['career_title'],
            country=data.get('country')
        )

        return jsonify({
            'success': True,
            'trends': trends,
            'career_title': data['career_title'],
            'country': data.get('country', 'default')
        }), 200

    except ValidationError as e:
        return jsonify({
            'success': False,
            'error': 'Validation error',
            'details': e.messages
        }), 400

    except Exception as e:
        current_app.logger.error(f"Error getting job trends: {e}")
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'message': 'An error occurred while retrieving job trends'
        }), 500

@api_bp.route('/trends/popular', methods=['GET'])
def get_popular_careers():
    """Get currently popular careers based on market trends."""
    try:
        limit = request.args.get('limit', 10, type=int)
        popular_careers = job_trends_service.get_popular_careers(limit=limit)

        return jsonify({
            'success': True,
            'popular_careers': popular_careers,
            'limit': limit
        }), 200

    except Exception as e:
        current_app.logger.error(f"Error getting popular careers: {e}")
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'message': 'An error occurred while retrieving popular careers'
        }), 500

@api_bp.route('/resources/statistics', methods=['GET'])
def get_resource_statistics():
    """Get statistics about available learning resources."""
    try:
        stats = resource_manager.get_resource_statistics()

        return jsonify({
            'success': True,
            'statistics': stats
        }), 200

    except Exception as e:
        current_app.logger.error(f"Error getting resource statistics: {e}")
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'message': 'An error occurred while retrieving statistics'
        }), 500

@api_bp.route('/providers/status', methods=['GET'])
def get_provider_status():
    """Get status of available job trends providers."""
    try:
        providers = job_trends_service.get_available_providers()
        current_provider = job_trends_service.get_provider_status()

        return jsonify({
            'success': True,
            'current_provider': current_provider,
            'available_providers': providers
        }), 200

    except Exception as e:
        current_app.logger.error(f"Error getting provider status: {e}")
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'message': 'An error occurred while retrieving provider status'
        }), 500

# Error handlers
@api_bp.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False,
        'error': 'Not found',
        'message': 'The requested endpoint was not found'
    }), 404

@api_bp.errorhandler(405)
def method_not_allowed(error):
    return jsonify({
        'success': False,
        'error': 'Method not allowed',
        'message': 'The HTTP method is not allowed for this endpoint'
    }), 405

@api_bp.errorhandler(500)
def internal_error(error):
    return jsonify({
        'success': False,
        'error': 'Internal server error',
        'message': 'An unexpected error occurred'
    }), 500
