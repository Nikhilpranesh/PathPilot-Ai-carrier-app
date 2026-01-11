"""
Simple in-memory user storage.
In production, this would use MongoDB.
"""
from typing import Optional, Dict, Any
import uuid


class UserStore:
    """Simple in-memory user storage."""
    
    def __init__(self):
        """Initialize user store."""
        self.users = {}
        # Add a demo user
        self._add_demo_user()
    
    def _add_demo_user(self):
        """Add a demo user for testing."""
        from .auth_manager import AuthManager
        demo_user = {
            'id': 'demo123',
            'username': 'demo',
            'email': 'demo@example.com',
            'password_hash': AuthManager.hash_password('demo123'),
            'first_name': 'Demo',
            'last_name': 'User',
            'academic_background': 'Computer Science'
        }
        self.users['demo'] = demo_user
        self.users['demo@example.com'] = demo_user
    
    def create_user(self, username: str, email: str, password_hash: str, 
                   first_name: str = '', last_name: str = '', 
                   academic_background: str = '',
                   oauth_provider: str = None,
                   oauth_provider_id: str = None) -> Dict[str, Any]:
        """Create a new user."""
        user_id = str(uuid.uuid4())
        user = {
            'id': user_id,
            'username': username,
            'email': email,
            'password_hash': password_hash,
            'first_name': first_name,
            'last_name': last_name,
            'academic_background': academic_background,
            'oauth_provider': oauth_provider,
            'oauth_provider_id': oauth_provider_id
        }
        
        # Store by both username and email for easy lookup
        self.users[username] = user
        self.users[email] = user
        
        return user
    
    def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        """Get user by username."""
        return self.users.get(username)
    
    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Get user by email."""
        return self.users.get(email)
    
    def user_exists(self, username: str = None, email: str = None) -> bool:
        """Check if user exists."""
        if username and username in self.users:
            return True
        if email and email in self.users:
            return True
        return False


# Global instance
user_store = UserStore()
