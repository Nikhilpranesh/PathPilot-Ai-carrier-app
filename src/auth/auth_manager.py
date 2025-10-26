"""
Authentication and session management.
"""
from flask import session, redirect, url_for
from functools import wraps
import bcrypt
from datetime import datetime
from typing import Optional, Dict, Any


class AuthManager:
    """Manage user authentication and sessions."""
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a password using bcrypt."""
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    @staticmethod
    def verify_password(password: str, hashed: str) -> bool:
        """Verify a password against its hash."""
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
    
    @staticmethod
    def login_user(user_data: Dict[str, Any]):
        """Log in a user by storing their data in session."""
        session['user_id'] = str(user_data.get('_id', user_data.get('id')))
        session['username'] = user_data.get('username')
        session['email'] = user_data.get('email')
        session['first_name'] = user_data.get('first_name', '')
        session['last_name'] = user_data.get('last_name', '')
        session['academic_background'] = user_data.get('academic_background', '')
        session['logged_in'] = True
        session['login_time'] = datetime.now().isoformat()
    
    @staticmethod
    def logout_user():
        """Log out the current user."""
        session.clear()
    
    @staticmethod
    def is_logged_in() -> bool:
        """Check if a user is logged in."""
        return session.get('logged_in', False)
    
    @staticmethod
    def get_current_user() -> Optional[Dict[str, Any]]:
        """Get the current logged-in user's data."""
        if not AuthManager.is_logged_in():
            return None
        
        return {
            'id': session.get('user_id'),
            'username': session.get('username'),
            'email': session.get('email'),
            'first_name': session.get('first_name'),
            'last_name': session.get('last_name'),
            'academic_background': session.get('academic_background'),
            'full_name': f"{session.get('first_name', '')} {session.get('last_name', '')}".strip()
        }


def login_required(f):
    """Decorator to require login for a route."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not AuthManager.is_logged_in():
            return redirect(url_for('web.login'))
        return f(*args, **kwargs)
    return decorated_function


# Global instance
auth_manager = AuthManager()
