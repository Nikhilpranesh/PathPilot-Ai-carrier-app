"""
Authentication API routes for user management.
"""

from flask import Blueprint, request, jsonify, session, current_app
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import jwt
import logging
from bson import ObjectId

from ..models.mongodb import get_collection
from ..models.schemas import UserSchema, ProfileSchema
from ..core.utils import validate_input_data

logger = logging.getLogger(__name__)

auth_bp = Blueprint('auth', __name__)

def generate_token(user_id: str, expires_in: int = 3600) -> str:
    """Generate JWT token for user authentication."""
    payload = {
        'user_id': str(user_id),
        'exp': datetime.utcnow() + timedelta(seconds=expires_in),
        'iat': datetime.utcnow()
    }
    return jwt.encode(payload, current_app.config['SECRET_KEY'], algorithm='HS256')

def verify_token(token: str) -> dict:
    """Verify JWT token and return payload."""
    try:
        payload = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        raise ValueError("Token has expired")
    except jwt.InvalidTokenError:
        raise ValueError("Invalid token")

@auth_bp.route('/signup', methods=['POST'])
def signup():
    """User registration endpoint."""
    try:
        data = request.get_json()

        # Validate input data
        if not validate_input_data(data, ['username', 'email', 'password']):
            return jsonify({'error': 'Missing required fields'}), 400

        users_collection = get_collection('users')
        profiles_collection = get_collection('profiles')

        # Check if user already exists
        existing_user = users_collection.find_one({
            '$or': [
                {'username': data['username']},
                {'email': data['email']}
            ]
        })

        if existing_user:
            return jsonify({'error': 'Username or email already exists'}), 409

        # Create user document
        user_data = {
            'username': data['username'],
            'email': data['email'],
            'password_hash': generate_password_hash(data['password']),
            'first_name': data.get('first_name'),
            'last_name': data.get('last_name'),
            'is_active': True,
            'is_verified': False,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }

        # Insert user
        result = users_collection.insert_one(user_data)
        user_id = result.inserted_id

        # Create profile document
        profile_data = {
            'user_id': user_id,
            'academic_background': data.get('academic_background'),
            'experience_level': data.get('experience_level', 'beginner'),
            'skills': data.get('skills', []),
            'interests': data.get('interests', []),
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }

        profiles_collection.insert_one(profile_data)

        # Generate token
        token = generate_token(str(user_id))

        logger.info(f"User registered successfully: {data['username']}")

        return jsonify({
            'message': 'User registered successfully',
            'user_id': str(user_id),
            'token': token
        }), 201

    except Exception as e:
        logger.error(f"Error in signup: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """User login endpoint."""
    try:
        data = request.get_json()

        # Validate input data
        if not validate_input_data(data, ['email', 'password']):
            return jsonify({'error': 'Missing required fields'}), 400

        users_collection = get_collection('users')

        # Find user by email
        user = users_collection.find_one({'email': data['email']})

        if not user or not check_password_hash(user['password_hash'], data['password']):
            return jsonify({'error': 'Invalid credentials'}), 401

        if not user.get('is_active', True):
            return jsonify({'error': 'Account is deactivated'}), 403

        # Update last login
        users_collection.update_one(
            {'_id': user['_id']},
            {'$set': {'last_login': datetime.utcnow()}}
        )

        # Generate token
        token = generate_token(str(user['_id']))

        logger.info(f"User logged in successfully: {user['username']}")

        return jsonify({
            'message': 'Login successful',
            'user_id': str(user['_id']),
            'username': user['username'],
            'token': token
        }), 200

    except Exception as e:
        logger.error(f"Error in login: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@auth_bp.route('/logout', methods=['POST'])
def logout():
    """User logout endpoint."""
    try:
        # In a stateless JWT system, logout is handled client-side
        # by removing the token. This endpoint can be used for logging.
        logger.info("User logged out")
        return jsonify({'message': 'Logout successful'}), 200

    except Exception as e:
        logger.error(f"Error in logout: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@auth_bp.route('/profile', methods=['GET'])
def get_profile():
    """Get user profile endpoint."""
    try:
        # Get token from header
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Missing or invalid authorization header'}), 401

        token = auth_header.split(' ')[1]

        # Verify token
        try:
            payload = verify_token(token)
            user_id = payload['user_id']
        except ValueError as e:
            return jsonify({'error': str(e)}), 401

        # Get user and profile data
        users_collection = get_collection('users')
        profiles_collection = get_collection('profiles')

        user = users_collection.find_one({'_id': ObjectId(user_id)})
        if not user:
            return jsonify({'error': 'User not found'}), 404

        profile = profiles_collection.find_one({'user_id': ObjectId(user_id)})

        # Prepare response data
        user_data = {
            'id': str(user['_id']),
            'username': user['username'],
            'email': user['email'],
            'first_name': user.get('first_name'),
            'last_name': user.get('last_name'),
            'is_verified': user.get('is_verified', False),
            'created_at': user['created_at'].isoformat() if user.get('created_at') else None
        }

        profile_data = None
        if profile:
            profile_data = {
                'academic_background': profile.get('academic_background'),
                'experience_level': profile.get('experience_level'),
                'skills': profile.get('skills', []),
                'interests': profile.get('interests', []),
                'education': profile.get('education'),
                'work_experience': profile.get('work_experience'),
                'certifications': profile.get('certifications', []),
                'languages': profile.get('languages', []),
                'location': profile.get('location'),
                'bio': profile.get('bio')
            }

        return jsonify({
            'user': user_data,
            'profile': profile_data
        }), 200

    except Exception as e:
        logger.error(f"Error in get_profile: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@auth_bp.route('/profile', methods=['PUT'])
def update_profile():
    """Update user profile endpoint."""
    try:
        # Get token from header
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Missing or invalid authorization header'}), 401

        token = auth_header.split(' ')[1]

        # Verify token
        try:
            payload = verify_token(token)
            user_id = payload['user_id']
        except ValueError as e:
            return jsonify({'error': str(e)}), 401

        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400

        # Update user data
        users_collection = get_collection('users')
        profiles_collection = get_collection('profiles')

        # Update user fields if provided
        user_updates = {}
        if 'first_name' in data:
            user_updates['first_name'] = data['first_name']
        if 'last_name' in data:
            user_updates['last_name'] = data['last_name']

        if user_updates:
            user_updates['updated_at'] = datetime.utcnow()
            users_collection.update_one(
                {'_id': ObjectId(user_id)},
                {'$set': user_updates}
            )

        # Update profile fields if provided
        profile_updates = {}
        profile_fields = [
            'academic_background', 'experience_level', 'skills', 'interests',
            'education', 'work_experience', 'certifications', 'languages',
            'location', 'bio'
        ]

        for field in profile_fields:
            if field in data:
                profile_updates[field] = data[field]

        if profile_updates:
            profile_updates['updated_at'] = datetime.utcnow()

            # Use upsert to create profile if it doesn't exist
            profiles_collection.update_one(
                {'user_id': ObjectId(user_id)},
                {'$set': profile_updates},
                upsert=True
            )

        logger.info(f"Profile updated successfully for user: {user_id}")

        return jsonify({'message': 'Profile updated successfully'}), 200

    except Exception as e:
        logger.error(f"Error in update_profile: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@auth_bp.route('/verify', methods=['POST'])
def verify_token_endpoint():
    """Verify JWT token endpoint."""
    try:
        # Get token from header
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Missing or invalid authorization header'}), 401

        token = auth_header.split(' ')[1]

        # Verify token
        try:
            payload = verify_token(token)
            user_id = payload['user_id']

            # Get user data
            users_collection = get_collection('users')
            user = users_collection.find_one({'_id': ObjectId(user_id)})

            if not user:
                return jsonify({'error': 'User not found'}), 404

            return jsonify({
                'valid': True,
                'user_id': str(user['_id']),
                'username': user['username'],
                'expires_at': payload['exp'].isoformat()
            }), 200

        except ValueError as e:
            return jsonify({'valid': False, 'error': str(e)}), 401

    except Exception as e:
        logger.error(f"Error in verify_token: {e}")
        return jsonify({'error': 'Internal server error'}), 500
