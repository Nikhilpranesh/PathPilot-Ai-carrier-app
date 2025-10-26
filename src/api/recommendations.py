"""
Career recommendations API routes.
"""

from flask import Blueprint, request, jsonify, current_app
from bson import ObjectId
import logging
from datetime import datetime

from ..models.mongodb import get_collection
from ..core.recommender import CareerRecommender
from ..core.utils import validate_input_data

logger = logging.getLogger(__name__)

recommendations_bp = Blueprint('recommendations', __name__)

@recommendations_bp.route('/careers', methods=['POST'])
def get_career_recommendations():
    """Generate career recommendations based on user input."""
    try:
        data = request.get_json()

        # Validate input data
        required_fields = ['skills', 'interests', 'experience_level']
        if not validate_input_data(data, required_fields):
            return jsonify({'error': 'Missing required fields'}), 400

        # Extract user input
        skills = data.get('skills', [])
        interests = data.get('interests', [])
        experience_level = data.get('experience_level', 'beginner')
        academic_background = data.get('academic_background')

        # Initialize recommender
        recommender = CareerRecommender()

        # Generate recommendations
        recommendations = recommender.get_recommendations(
            skills=skills,
            interests=interests,
            experience_level=experience_level,
            academic_background=academic_background,
            max_recommendations=5
        )

        # Store assessment if user_id is provided
        if 'user_id' in data and data['user_id']:
            try:
                assessments_collection = get_collection('assessments')
                assessment_data = {
                    'user_id': ObjectId(data['user_id']),
                    'skills': skills,
                    'interests': interests,
                    'academic_background': academic_background,
                    'experience_level': experience_level,
                    'recommendations': [
                        {
                            'career_id': str(rec.career_id) if hasattr(rec, 'career_id') else None,
                            'career_title': rec.career_title,
                            'score': rec.score,
                            'matching_skills': rec.matching_skills,
                            'matching_interests': rec.matching_interests,
                            'market_demand_score': rec.market_demand_score
                        }
                        for rec in recommendations
                    ],
                    'assessment_score': sum(rec.score for rec in recommendations) / len(recommendations) if recommendations else 0,
                    'created_at': datetime.utcnow()
                }

                assessments_collection.insert_one(assessment_data)
                logger.info(f"Assessment stored for user: {data['user_id']}")

            except Exception as e:
                logger.warning(f"Failed to store assessment: {e}")
                # Continue without storing assessment

        # Prepare response
        response_data = []
        for rec in recommendations:
            career_data = {
                'career_title': rec.career_title,
                'description': rec.description,
                'why_recommended': {
                    'matching_skills': rec.matching_skills,
                    'matching_interests': rec.matching_interests,
                    'overall_score': rec.score
                },
                'future_scope': rec.future_scope,
                'market_demand_score': rec.market_demand_score,
                'required_skills': rec.required_skills,
                'salary_range': rec.salary_range,
                'growth_potential': rec.growth_potential,
                'learning_resources': rec.learning_resources
            }
            response_data.append(career_data)

        logger.info(f"Generated {len(response_data)} career recommendations")

        return jsonify({
            'recommendations': response_data,
            'total_recommendations': len(response_data),
            'assessment_timestamp': datetime.utcnow().isoformat()
        }), 200

    except Exception as e:
        logger.error(f"Error in get_career_recommendations: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@recommendations_bp.route('/careers/<career_id>', methods=['GET'])
def get_career_details(career_id):
    """Get detailed information about a specific career."""
    try:
        careers_collection = get_collection('careers')
        job_trends_collection = get_collection('job_trends')
        resources_collection = get_collection('learning_resources')

        # Get career details
        career = careers_collection.find_one({'_id': ObjectId(career_id)})
        if not career:
            return jsonify({'error': 'Career not found'}), 404

        # Get latest job market trends
        latest_trends = job_trends_collection.find_one(
            {'career_id': ObjectId(career_id)},
            sort=[('date', -1)]
        )

        # Get learning resources for this career
        resources = list(resources_collection.find({
            'tags': {'$in': career.get('required_skills', [])}
        }).limit(10))

        # Prepare response
        career_data = {
            'id': str(career['_id']),
            'title': career['title'],
            'description': career['description'],
            'category': career.get('category'),
            'required_skills': career.get('required_skills', []),
            'preferred_skills': career.get('preferred_skills', []),
            'soft_skills': career.get('soft_skills', []),
            'salary_range': career.get('salary_range'),
            'growth_potential': career.get('growth_potential'),
            'job_outlook': career.get('job_outlook'),
            'future_scope': career.get('future_scope'),
            'market_demand_score': career.get('market_demand_score'),
            'job_market_trends': {
                'demand_score': latest_trends.get('demand_score') if latest_trends else None,
                'growth_rate': latest_trends.get('growth_rate') if latest_trends else None,
                'job_postings': latest_trends.get('job_postings') if latest_trends else None,
                'salary_trend': latest_trends.get('salary_trend') if latest_trends else None,
                'market_status': latest_trends.get('market_status') if latest_trends else None,
                'last_updated': latest_trends.get('date').isoformat() if latest_trends and latest_trends.get('date') else None
            } if latest_trends else None,
            'learning_resources': [
                {
                    'id': str(resource['_id']),
                    'title': resource['title'],
                    'description': resource['description'],
                    'url': resource['url'],
                    'type': resource['type'],
                    'difficulty': resource['difficulty'],
                    'cost': resource['cost'],
                    'provider': resource['provider'],
                    'rating': resource.get('rating')
                }
                for resource in resources
            ],
            'created_at': career.get('created_at').isoformat() if career.get('created_at') else None,
            'updated_at': career.get('updated_at').isoformat() if career.get('updated_at') else None
        }

        return jsonify(career_data), 200

    except Exception as e:
        logger.error(f"Error in get_career_details: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@recommendations_bp.route('/careers', methods=['GET'])
def list_careers():
    """List all available careers with optional filtering."""
    try:
        careers_collection = get_collection('careers')

        # Get query parameters
        category = request.args.get('category')
        skill = request.args.get('skill')
        limit = int(request.args.get('limit', 20))
        offset = int(request.args.get('offset', 0))

        # Build query
        query = {}
        if category:
            query['category'] = category
        if skill:
            query['required_skills'] = {'$in': [skill.lower()]}

        # Get careers
        careers = list(careers_collection.find(query).skip(offset).limit(limit))

        # Get total count
        total_count = careers_collection.count_documents(query)

        # Prepare response
        careers_data = []
        for career in careers:
            career_data = {
                'id': str(career['_id']),
                'title': career['title'],
                'description': career['description'],
                'category': career.get('category'),
                'required_skills': career.get('required_skills', []),
                'growth_potential': career.get('growth_potential'),
                'job_outlook': career.get('job_outlook'),
                'market_demand_score': career.get('market_demand_score')
            }
            careers_data.append(career_data)

        return jsonify({
            'careers': careers_data,
            'total_count': total_count,
            'limit': limit,
            'offset': offset,
            'has_more': offset + limit < total_count
        }), 200

    except Exception as e:
        logger.error(f"Error in list_careers: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@recommendations_bp.route('/skills', methods=['GET'])
def list_skills():
    """List all available skills for career matching."""
    try:
        careers_collection = get_collection('careers')

        # Aggregate all unique skills from careers
        pipeline = [
            {'$unwind': '$required_skills'},
            {'$group': {'_id': '$required_skills'}},
            {'$sort': {'_id': 1}}
        ]

        skills = list(careers_collection.aggregate(pipeline))
        skills_list = [skill['_id'] for skill in skills]

        return jsonify({
            'skills': skills_list,
            'total_skills': len(skills_list)
        }), 200

    except Exception as e:
        logger.error(f"Error in list_skills: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@recommendations_bp.route('/categories', methods=['GET'])
def list_categories():
    """List all career categories."""
    try:
        careers_collection = get_collection('careers')

        # Get unique categories
        categories = careers_collection.distinct('category')

        return jsonify({
            'categories': categories,
            'total_categories': len(categories)
        }), 200

    except Exception as e:
        logger.error(f"Error in list_categories: {e}")
        return jsonify({'error': 'Internal server error'}), 500
