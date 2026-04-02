"""
Web routes for the Career Path Advisor.

This module defines the web UI routes for user interaction.
"""

from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for, current_app, session
from typing import Dict, Any, List
import logging
from datetime import datetime

from ..core.recommender import CareerRecommender, CareerRecommendation
from ..core.simple_recommender import SimpleCareerRecommender
from ..core.simple_ml_recommender import simple_ml_recommender
from ..core.ml_recommender import ml_recommender  # ML-based recommender
from ..core.resources import resource_manager
from ..core.job_trends.service import job_trends_service
from ..core.resume_analyzer import resume_analyzer
from ..auth.auth_manager import auth_manager, login_required
from ..auth.user_store import user_store
from ..auth.oauth_handler import oauth_handler

# Create blueprint
web_bp = Blueprint('web', __name__)

# Initialize recommenders
career_recommender = CareerRecommender()
simple_recommender = SimpleCareerRecommender()  # Fallback recommender

@web_bp.route('/')
def index():
    """Landing page - public access."""
    current_app.logger.info("Accessing root route - index()")
    current_app.logger.info(f"is_logged_in: {auth_manager.is_logged_in()}")
    # If user is already logged in, redirect to dashboard
    if auth_manager.is_logged_in():
        current_app.logger.info("User is logged in, redirecting to dashboard")
        return redirect(url_for('web.dashboard'))
    current_app.logger.info("Rendering landing page")
    return render_template('landing.html')

# Test route to verify landing page works
@web_bp.route('/test-landing')
def test_landing():
    """Test route to verify landing page works."""
    current_app.logger.info("Accessing test-landing route")
    return render_template('landing.html')

@web_bp.route('/dashboard')
@login_required
def dashboard():
    """User dashboard - requires login."""
    user = auth_manager.get_current_user()

    # Mock data for dashboard - in a real app, this would come from database
    assessments = [
        {'date': '2024-01-15', 'type': 'Career Interest', 'result': 'Data Science'}
    ]
    technical_skills = ['Python', 'SQL', 'Machine Learning']
    soft_skills = ['Communication', 'Leadership', 'Problem Solving']
    recent_activities = [
        {'action': 'Completed Assessment', 'date': '2 days ago'},
        {'action': 'Viewed Career', 'date': '1 week ago'}
    ]

    return render_template('dashboard.html',
                         user=user,
                         assessments=assessments,
                         technical_skills=technical_skills,
                         soft_skills=soft_skills,
                         recent_activities=recent_activities,
                         assessment_count=len(assessments),
                         career_count=5,
                         resource_count=8)

@web_bp.route('/assessment', methods=['GET', 'POST'])
def assessment():
    """Career assessment form and results."""
    current_app.logger.info(f"Assessment route accessed with method: {request.method}")

    if request.method == 'POST':
        current_app.logger.info("Processing POST request for assessment")
        try:
            skills = request.form.getlist('skills')
            interests = request.form.getlist('interests')
            academic_background = request.form.get('academic_background', '')
            experience_level = request.form.get('experience_level', 'beginner')

            # Debug: Log what we received
            current_app.logger.info(f"Form data received - Skills: {skills}")
            current_app.logger.info(f"Form data received - Interests: {interests}")
            current_app.logger.info(f"Form data received - Academic: {academic_background}")
            current_app.logger.info(f"Form data received - Experience: {experience_level}")

            if not skills:
                flash('Please select at least one skill.', 'error')
                return render_template('assessment.html')

            user_data = {
                'skills': skills,
                'interests': interests,
                'academic_background': academic_background,
                'experience_level': experience_level
            }

            # Log user_data for debugging
            current_app.logger.info(f"User data for recommendations: {user_data}")

            # Use our new simple ML recommender that always works
            try:
                current_app.logger.info("Using simple ML recommender")
                recommendations = simple_ml_recommender.get_recommendations(user_data)
                current_app.logger.info(f"Generated {len(recommendations)} recommendations using simple ML recommender")
            except Exception as e:
                current_app.logger.error(f"Error with simple ML recommender: {e}", exc_info=True)
                recommendations = []

            # Debug: Log recommendations
            current_app.logger.info(f"Final recommendations count: {len(recommendations)}")

            # Make sure we're returning something
            response = render_template('results.html', recommendations=recommendations, user_data=user_data)
            current_app.logger.info("Successfully rendered results template")
            return response

        except Exception as e:
            current_app.logger.error(f"Error in assessment: {e}", exc_info=True)
            flash('An error occurred while processing your assessment. Please try again.', 'error')
            return render_template('assessment.html')

    current_app.logger.info("Rendering assessment form (GET request)")
    return render_template('assessment.html')

@web_bp.route('/careers')
def careers():
    """Browse all available careers."""
    careers_list = [
        {'id': 1, 'title': 'Data Scientist', 'description': 'Analyze complex data to help organizations make better decisions using statistical methods and machine learning.'},
        {'id': 2, 'title': 'Software Engineer', 'description': 'Design, develop, test, and maintain software applications and systems.'},
        {'id': 3, 'title': 'Product Manager', 'description': 'Lead product development strategy and coordinate cross-functional teams.'},
        {'id': 4, 'title': 'UX/UI Designer', 'description': 'Create user-centered design solutions for digital products and services.'},
        {'id': 5, 'title': 'Data Analyst', 'description': 'Collect, process, and analyze data to support business decision-making.'},
        {'id': 6, 'title': 'Machine Learning Engineer', 'description': 'Develop and deploy machine learning models and AI systems for real-world applications.'},
        {'id': 7, 'title': 'Web Developer', 'description': 'Create and maintain websites and web applications using various programming languages.'},
        {'id': 8, 'title': 'DevOps Engineer', 'description': 'Manage infrastructure, automate deployments, and ensure system reliability.'},
        {'id': 9, 'title': 'Business Analyst', 'description': 'Analyze business processes and recommend improvements using data insights.'},
        {'id': 10, 'title': 'Cybersecurity Analyst', 'description': 'Protect systems and networks from security threats and vulnerabilities.'},
        {'id': 11, 'title': 'Cloud Architect', 'description': 'Design and implement cloud computing strategies and solutions.'},
        {'id': 12, 'title': 'Mobile App Developer', 'description': 'Create applications for mobile devices using iOS and Android platforms.'},
        {'id': 13, 'title': 'Database Administrator', 'description': 'Manage and maintain database systems ensuring data integrity and security.'},
        {'id': 14, 'title': 'AI Research Scientist', 'description': 'Conduct research in artificial intelligence and develop new AI algorithms.'},
        {'id': 15, 'title': 'Full Stack Developer', 'description': 'Work on both frontend and backend development of web applications.'}
    ]
    return render_template('careers.html', careers=careers_list)

@web_bp.route('/career/<int:career_id>')
def career_detail(career_id):
    """Show detailed information about a specific career."""
    # Mock career data - in real app, fetch from database
    career = {
        'id': career_id,
        'title': 'Data Scientist',
        'description': 'Analyze complex data to help organizations make better decisions.',
        'required_skills': ['python', 'machine learning', 'statistics', 'sql'],
        'salary_range': '$80,000 - $150,000',
        'growth_potential': 'High',
        'job_outlook': 'Excellent'
    }

    # Mock similar careers
    similar_careers = [
        {'id': 2, 'title': 'Software Engineer', 'description': 'Design, develop, and maintain software applications.'},
        {'id': 5, 'title': 'Data Analyst', 'description': 'Collect, process, and analyze data to support business decisions.'}
    ]

    # Mock learning resources
    learning_resources = resource_manager.get_resources_for_skills(career['required_skills'])

    return render_template('career_detail.html',
                         career=career,
                         similar_careers=similar_careers,
                         learning_resources=learning_resources)

@web_bp.route('/resources')
def resources():
    """Browse learning resources."""
    # Provide default resources if resource_manager returns empty
    try:
        resources_list = resource_manager.get_resources_for_skills([])
        if not resources_list:
            raise ValueError("No resources from manager")
    except:
        # Fallback resources
        resources_list = [
            {
                'title': 'Python for Beginners',
                'description': 'Learn Python programming from scratch with hands-on exercises and projects.',
                'url': 'https://www.python.org/about/gettingstarted/',
                'type': 'Course',
                'difficulty': 'Beginner',
                'duration': '4 weeks',
                'provider': 'Python.org'
            },
            {
                'title': 'Machine Learning Crash Course',
                'description': 'Google\'s fast-paced, practical introduction to machine learning.',
                'url': 'https://developers.google.com/machine-learning/crash-course',
                'type': 'Course',
                'difficulty': 'Intermediate',
                'duration': '15 hours',
                'provider': 'Google'
            },
            {
                'title': 'Web Development Bootcamp',
                'description': 'Complete web development course covering HTML, CSS, JavaScript, and more.',
                'url': 'https://www.freecodecamp.org/',
                'type': 'Bootcamp',
                'difficulty': 'Beginner',
                'duration': '300 hours',
                'provider': 'freeCodeCamp'
            },
            {
                'title': 'Data Science Specialization',
                'description': 'Comprehensive data science program covering statistics, R, and machine learning.',
                'url': 'https://www.coursera.org/specializations/jhu-data-science',
                'type': 'Specialization',
                'difficulty': 'Intermediate',
                'duration': '11 months',
                'provider': 'Johns Hopkins University'
            },
            {
                'title': 'JavaScript: The Complete Guide',
                'description': 'Master JavaScript with projects, challenges, and real-world applications.',
                'url': 'https://javascript.info/',
                'type': 'Tutorial',
                'difficulty': 'All Levels',
                'duration': 'Self-paced',
                'provider': 'JavaScript.info'
            },
            {
                'title': 'SQL for Data Analysis',
                'description': 'Learn SQL querying and data analysis techniques for business intelligence.',
                'url': 'https://mode.com/sql-tutorial/',
                'type': 'Tutorial',
                'difficulty': 'Beginner',
                'duration': '10 hours',
                'provider': 'Mode Analytics'
            },
            {
                'title': 'React - The Complete Guide',
                'description': 'Build powerful, fast, and user-friendly web applications with React.',
                'url': 'https://react.dev/learn',
                'type': 'Documentation',
                'difficulty': 'Intermediate',
                'duration': 'Self-paced',
                'provider': 'React Team'
            },
            {
                'title': 'Cloud Computing Fundamentals',
                'description': 'Introduction to cloud computing concepts, AWS, Azure, and Google Cloud.',
                'url': 'https://aws.amazon.com/training/',
                'type': 'Course',
                'difficulty': 'Beginner',
                'duration': '20 hours',
                'provider': 'AWS'
            },
            {
                'title': 'UX Design Principles',
                'description': 'Learn user experience design fundamentals and best practices.',
                'url': 'https://www.interaction-design.org/courses',
                'type': 'Course',
                'difficulty': 'Beginner',
                'duration': '6 weeks',
                'provider': 'Interaction Design Foundation'
            },
            {
                'title': 'Cybersecurity Basics',
                'description': 'Essential cybersecurity concepts, threats, and protection strategies.',
                'url': 'https://www.cybrary.it/',
                'type': 'Course',
                'difficulty': 'Beginner',
                'duration': '8 hours',
                'provider': 'Cybrary'
            }
        ]

    return render_template('resources.html', resources=resources_list)

@web_bp.route('/about')
def about():
    """About page."""
    return render_template('about.html')

@web_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    """Contact page."""
    if request.method == 'POST':
        # Handle contact form submission
        flash('Thank you for your message! We\'ll get back to you soon.', 'success')
        return redirect(url_for('web.contact'))

    return render_template('contact.html')

@web_bp.route('/api-docs')
def api_docs():
    """API documentation page."""
    return render_template('api_docs.html')

@web_bp.route('/search')
def search():
    """Search functionality."""
    query = request.args.get('q', '')
    results = []

    if query:
        # Mock search results - in real app, implement actual search
        results = [
            {
                'title': 'Data Scientist',
                'description': 'Analyze complex data to help organizations make better decisions.',
                'type': 'career',
                'url': url_for('web.career_detail', career_id=1)
            },
            {
                'title': 'Python for Beginners',
                'description': 'Learn Python programming fundamentals with hands-on exercises',
                'type': 'resource',
                'url': 'https://www.python.org/doc/tutorial/'
            }
        ]

    return render_template('search.html', query=query, results=results)

@web_bp.route('/trends')
def trends():
    """Job market trends page."""
    try:
        popular_careers = job_trends_service.get_popular_careers(limit=5)
    except Exception as e:
        current_app.logger.error(f"Error fetching trends: {e}")
        popular_careers = []

    return render_template('trends.html', popular_careers=popular_careers)


@web_bp.route('/resume-feedback', methods=['GET', 'POST'])
@login_required
def resume_feedback():
    """Resume feedback and assessment page."""
    user = auth_manager.get_current_user()

    if request.method == 'POST':
        try:
            # Get uploaded resume file
            if 'resume' not in request.files:
                flash('No resume file provided.', 'error')
                return render_template('resume_feedback.html', user=user)

            resume_file = request.files['resume']

            if resume_file.filename == '':
                flash('No file selected.', 'error')
                return render_template('resume_feedback.html', user=user)

            # Validate file type
            allowed_extensions = {'pdf', 'doc', 'docx'}
            if '.' not in resume_file.filename or \
               resume_file.filename.rsplit('.', 1)[1].lower() not in allowed_extensions:
                flash('Invalid file type. Please upload a PDF, DOC, or DOCX file.', 'error')
                return render_template('resume_feedback.html', user=user)

            # Read file content
            resume_content = resume_file.read()

            # Process resume with LLM
            try:
                resume_text = resume_analyzer.extract_text_from_file(resume_content, resume_file.content_type)
                feedback = resume_analyzer.analyze_resume(resume_text)
            except Exception as e:
                current_app.logger.error(f"Error processing resume: {e}")
                flash('Error processing resume: ' + str(e), 'error')
                return render_template('resume_feedback.html', user=user)

            flash('Resume analyzed successfully!', 'success')
            return render_template('resume_feedback.html', user=user, feedback=feedback)

        except Exception as e:
            current_app.logger.error(f"Error processing resume: {e}")
            flash('An error occurred while processing your resume. Please try again.', 'error')
            return render_template('resume_feedback.html', user=user)

    return render_template('resume_feedback.html', user=user)


@web_bp.route('/profile')
@login_required
def profile():
    """User profile page."""
    from datetime import datetime

    # Get current user
    user = auth_manager.get_current_user()

    # Mock assessment history
    assessments = [
        {
            'id': 1,
            'skills': ['python', 'machine learning'],
            'interests': ['data science'],
            'created_at': datetime(2025, 1, 15, 10, 0, 0)
        }
    ]

    # Mock skills data
    technical_skills = [
        {'name': 'Python', 'level': 'Intermediate', 'progress': 75},
        {'name': 'Machine Learning', 'level': 'Beginner', 'progress': 40}
    ]

    soft_skills = [
        {'name': 'Communication', 'level': 'Advanced', 'progress': 90},
        {'name': 'Problem Solving', 'level': 'Intermediate', 'progress': 70}
    ]

    # Mock recent activities
    recent_activities = [
        {
            'icon': 'clipboard-check',
            'color': 'success',
            'description': 'Completed career assessment',
            'timestamp': '2 hours ago'
        },
        {
            'icon': 'eye',
            'color': 'info',
            'description': 'Viewed Data Scientist career',
            'timestamp': '1 day ago'
        }
    ]

    return render_template('profile.html',
                         user=user,
                         assessments=assessments,
                         technical_skills=technical_skills,
                         soft_skills=soft_skills,
                         recent_activities=recent_activities,
                         assessment_count=len(assessments),
                         career_count=3,
                         resource_count=5)


@web_bp.route('/profile/update-avatar', methods=['POST'])
@login_required
def update_avatar():
    """Update user avatar."""
    try:
        if 'avatar' not in request.files:
            return jsonify({'error': 'No avatar file provided'}), 400

        file = request.files['avatar']

        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        # Validate file type
        allowed_extensions = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
        if '.' not in file.filename or \
           file.filename.rsplit('.', 1)[1].lower() not in allowed_extensions:
            return jsonify({'error': 'Invalid file type. Allowed: png, jpg, jpeg, gif, webp'}), 400

        # Read file and convert to base64 for storage
        import base64
        file_data = file.read()
        encoded_string = base64.b64encode(file_data).decode('utf-8')
        avatar_url = f'data:image/{file.filename.rsplit(".", 1)[1]};base64,{encoded_string}'

        # Update user's avatar in the user store (in a real app, this would be saved to database)
        # Since we store users by username and email, we need to update both references
        user = auth_manager.get_current_user()
        user['avatar'] = avatar_url

        # Update the user in user_store (in a real app, this would be saved to database)
        # Since we store users by username and email, we need to update both references
        user_store.users[user['username']] = user
        user_store.users[user['email']] = user

        return jsonify({'success': True, 'avatar_url': avatar_url})

    except Exception as e:
        current_app.logger.error(f"Error updating avatar: {e}")
        return jsonify({'error': 'Failed to update avatar'}), 500


@web_bp.route('/profile/reset', methods=['POST'])
@login_required
def reset_profile():
    """Reset user profile data (keep account, clear data)."""
    try:
        user = auth_manager.get_current_user()

        # Keep essential account info but reset profile data
        reset_user = {
            'id': user['id'],
            'username': user['username'],
            'email': user['email'],
            'first_name': user.get('first_name', ''),
            'last_name': user.get('last_name', ''),
            'academic_background': '',
            'experience_level': 'beginner',
            'interests': [],
            'avatar': '',
            'assessments': [],
            'career_recommendations': [],
            'saved_resources': [],
            'reset_date': datetime.now().isoformat()
        }

        # Preserve password_hash if it exists (for regular users)
        if 'password_hash' in user:
            reset_user['password_hash'] = user['password_hash']

        # Preserve OAuth info if it exists (for OAuth users)
        if 'oauth_provider' in user:
            reset_user['oauth_provider'] = user['oauth_provider']
        if 'oauth_provider_id' in user:
            reset_user['oauth_provider_id'] = user['oauth_provider_id']

        # Update user in store
        user_store.users[user['username']] = reset_user
        user_store.users[user['email']] = reset_user

        return jsonify({'success': True, 'message': 'Profile reset successfully'})

    except Exception as e:
        current_app.logger.error(f"Error resetting profile: {e}")
        return jsonify({'error': 'Failed to reset profile'}), 500
@web_bp.route('/profile/delete', methods=['POST'])
@login_required
def delete_account():
    """Delete user account and all data."""
    try:
        user = auth_manager.get_current_user()

        # Remove user from store
        if user['username'] in user_store.users:
            del user_store.users[user['username']]
        if user['email'] in user_store.users:
            del user_store.users[user['email']]

        # Clear session
        session.clear()

        return jsonify({'success': True, 'message': 'Account deleted successfully'})

    except Exception as e:
        current_app.logger.error(f"Error deleting account: {e}")
        return jsonify({'error': 'Failed to delete account'}), 500


@web_bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login page."""
    # If already logged in, redirect to home
    if auth_manager.is_logged_in():
        return redirect(url_for('web.index'))

    if request.method == 'POST':
        try:
            email = request.form.get('email')
            password = request.form.get('password')
            remember = request.form.get('remember')

            # Get user from store
            user = user_store.get_user_by_email(email)

            if not user:
                flash('Invalid email or password. Please try again.', 'error')
                return render_template('login.html')

            # Verify password
            if not auth_manager.verify_password(password, user['password_hash']):
                flash('Invalid email or password. Please try again.', 'error')
                return render_template('login.html')

            # Login successful
            auth_manager.login_user(user)
            flash(f'Welcome back, {user.get("first_name", user["username"])}!', 'success')
            return redirect(url_for('web.index'))

        except Exception as e:
            current_app.logger.error(f"Error in login: {e}")
            flash('An error occurred during login. Please try again.', 'error')
            return render_template('login.html')

    return render_template('login.html')

@web_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    """User signup page."""
    # If already logged in, redirect to home
    if auth_manager.is_logged_in():
        return redirect(url_for('web.index'))

    if request.method == 'POST':
        try:
            username = request.form.get('username')
            email = request.form.get('email')
            password = request.form.get('password')
            first_name = request.form.get('first_name')
            last_name = request.form.get('last_name')
            academic_background = request.form.get('academic_background')

            # Validate inputs
            if not username or not email or not password:
                flash('Please fill in all required fields.', 'error')
                return render_template('signup.html')

            # Check if user already exists
            if user_store.user_exists(username=username, email=email):
                flash('Username or email already exists. Please try another.', 'error')
                return render_template('signup.html')

            # Hash password and create user
            password_hash = auth_manager.hash_password(password)
            user = user_store.create_user(
                username=username,
                email=email,
                password_hash=password_hash,
                first_name=first_name,
                last_name=last_name,
                academic_background=academic_background
            )

            # Auto-login after signup
            auth_manager.login_user(user)
            flash(f'Welcome, {first_name}! Your account has been created successfully.', 'success')
            return redirect(url_for('web.index'))

        except Exception as e:
            current_app.logger.error(f"Error in signup: {e}")
            flash('An error occurred during registration. Please try again.', 'error')
            return render_template('signup.html')

    return render_template('signup.html')

@web_bp.route('/logout')
@login_required
def logout():
    """User logout."""
    user = auth_manager.get_current_user()
    auth_manager.logout_user()
    flash(f'Goodbye, {user.get("first_name", "User")}! You have been logged out successfully.', 'success')
    return redirect(url_for('web.login'))

@web_bp.route('/test-recommendations')
def test_recommendations():
    """Test route to verify recommendations are working."""
    # Test data
    user_data = {
        'skills': ['python', 'machine learning', 'data analysis'],
        'interests': ['data science', 'artificial intelligence'],
        'academic_background': 'Computer Science',
        'experience_level': 'intermediate'
    }

    try:
        # Test our simple ML recommender
        recommendations = simple_ml_recommender.get_recommendations(user_data)

        return render_template('test_results.html', recommendations=recommendations, user_data=user_data)
    except Exception as e:
        current_app.logger.error(f"Error in test recommendations: {e}", exc_info=True)
        return f"Error: {str(e)}", 500

# OAuth Routes
@web_bp.route('/auth/google')
def google_login():
    """Initiate Google OAuth login."""
    if not oauth_handler.is_google_configured():
        flash('Google login is not configured. Please contact the administrator.', 'error')
        return redirect(url_for('web.login'))

    redirect_uri = url_for('web.google_callback', _external=True)
    return oauth_handler.get_google_authorize_url(redirect_uri)

@web_bp.route('/auth/google/callback')
def google_callback():
    """Handle Google OAuth callback."""
    try:
        if not oauth_handler.is_google_configured():
            flash('Google login is not configured.', 'error')
            return redirect(url_for('web.login'))

        # Get token
        token = oauth_handler.get_google_token()
        if not token:
            flash('Failed to authenticate with Google.', 'error')
            return redirect(url_for('web.login'))

        # Get user info
        user_info = oauth_handler.get_google_user_info(token)
        if not user_info:
            flash('Failed to get user information from Google.', 'error')
            return redirect(url_for('web.login'))

        # Check if user exists
        email = user_info['email']
        user = user_store.get_user_by_email(email)

        if not user:
            # Create new user
            username = email.split('@')[0]  # Use email prefix as username
            # Make username unique if it exists
            base_username = username
            counter = 1
            while user_store.user_exists(username=username):
                username = f"{base_username}{counter}"
                counter += 1

            user = user_store.create_user(
                username=username,
                email=email,
                password_hash='',  # No password for OAuth users
                first_name=user_info.get('first_name', ''),
                last_name=user_info.get('last_name', ''),
                oauth_provider='google',
                oauth_provider_id=user_info.get('provider_user_id')
            )
            flash(f'Welcome, {user_info.get("first_name", "User")}! Your account has been created.', 'success')
        else:
            flash(f'Welcome back, {user.get("first_name", "User")}!', 'success')

        # Login user
        auth_manager.login_user(user)
        return redirect(url_for('web.index'))

    except Exception as e:
        current_app.logger.error(f"Error in Google OAuth callback: {e}", exc_info=True)
        flash('An error occurred during Google login. Please try again.', 'error')
        return redirect(url_for('web.login'))

@web_bp.route('/auth/github')
def github_login():
    """Initiate GitHub OAuth login."""
    if not oauth_handler.is_github_configured():
        flash('GitHub login is not configured. Please contact the administrator.', 'error')
        return redirect(url_for('web.login'))

    redirect_uri = url_for('web.github_callback', _external=True)
    return oauth_handler.get_github_authorize_url(redirect_uri)

@web_bp.route('/auth/github/callback')
def github_callback():
    """Handle GitHub OAuth callback."""
    try:
        if not oauth_handler.is_github_configured():
            flash('GitHub login is not configured.', 'error')
            return redirect(url_for('web.login'))

        # Get token
        token = oauth_handler.get_github_token()
        if not token:
            flash('Failed to authenticate with GitHub.', 'error')
            return redirect(url_for('web.login'))

        # Get user info
        user_info = oauth_handler.get_github_user_info(token)
        if not user_info:
            flash('Failed to get user information from GitHub.', 'error')
            return redirect(url_for('web.login'))

        # Check if user exists
        email = user_info['email']
        if not email:
            flash('GitHub account does not have a public email. Please add one and try again.', 'error')
            return redirect(url_for('web.login'))

        user = user_store.get_user_by_email(email)

        if not user:
            # Create new user
            username = user_info.get('username', email.split('@')[0])
            # Make username unique if it exists
            base_username = username
            counter = 1
            while user_store.user_exists(username=username):
                username = f"{base_username}{counter}"
                counter += 1

            user = user_store.create_user(
                username=username,
                email=email,
                password_hash='',  # No password for OAuth users
                first_name=user_info.get('first_name', ''),
                last_name=user_info.get('last_name', ''),
                oauth_provider='github',
                oauth_provider_id=user_info.get('provider_user_id')
            )
            flash(f'Welcome, {user_info.get("first_name") or username}! Your account has been created.', 'success')
        else:
            flash(f'Welcome back, {user.get("first_name") or user.get("username")}!', 'success')

        # Login user
        auth_manager.login_user(user)
        return redirect(url_for('web.index'))

    except Exception as e:
        current_app.logger.error(f"Error in GitHub OAuth callback: {e}", exc_info=True)
        flash('An error occurred during GitHub login. Please try again.', 'error')
        return redirect(url_for('web.login'))
