"""
OAuth authentication handler for Google and GitHub login.
"""

from authlib.integrations.flask_client import OAuth
from flask import url_for, current_app
import os
from typing import Optional, Dict, Any


class OAuthHandler:
    """Handle OAuth authentication for multiple providers."""
    
    def __init__(self):
        self.oauth = OAuth()
        self.google = None
        self.github = None
    
    def init_app(self, app):
        """Initialize OAuth with Flask app."""
        self.oauth.init_app(app)
        
        # Configure Google OAuth
        google_client_id = os.getenv('GOOGLE_CLIENT_ID')
        google_client_secret = os.getenv('GOOGLE_CLIENT_SECRET')
        
        if google_client_id and google_client_secret and not google_client_id.startswith('your-'):
            self.google = self.oauth.register(
                name='google',
                client_id=google_client_id,
                client_secret=google_client_secret,
                server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
                client_kwargs={
                    'scope': 'openid email profile'
                }
            )
            app.logger.info("Google OAuth configured successfully")
        else:
            app.logger.warning("Google OAuth not configured - missing credentials in .env")
        
        # Configure GitHub OAuth
        github_client_id = os.getenv('GITHUB_CLIENT_ID')
        github_client_secret = os.getenv('GITHUB_CLIENT_SECRET')
        
        if github_client_id and github_client_secret and not github_client_id.startswith('your-'):
            self.github = self.oauth.register(
                name='github',
                client_id=github_client_id,
                client_secret=github_client_secret,
                access_token_url='https://github.com/login/oauth/access_token',
                access_token_params=None,
                authorize_url='https://github.com/login/oauth/authorize',
                authorize_params=None,
                api_base_url='https://api.github.com/',
                client_kwargs={'scope': 'user:email'},
            )
            app.logger.info("GitHub OAuth configured successfully")
        else:
            app.logger.warning("GitHub OAuth not configured - missing credentials in .env")
    
    def is_google_configured(self) -> bool:
        """Check if Google OAuth is configured."""
        return self.google is not None
    
    def is_github_configured(self) -> bool:
        """Check if GitHub OAuth is configured."""
        return self.github is not None
    
    def get_google_authorize_url(self, redirect_uri: str) -> Optional[str]:
        """Get Google OAuth authorization URL."""
        if not self.google:
            return None
        return self.google.authorize_redirect(redirect_uri)
    
    def get_github_authorize_url(self, redirect_uri: str) -> Optional[str]:
        """Get GitHub OAuth authorization URL."""
        if not self.github:
            return None
        return self.github.authorize_redirect(redirect_uri)
    
    def get_google_token(self) -> Optional[Dict[str, Any]]:
        """Get Google OAuth token."""
        if not self.google:
            return None
        return self.google.authorize_access_token()
    
    def get_github_token(self) -> Optional[Dict[str, Any]]:
        """Get GitHub OAuth token."""
        if not self.github:
            return None
        return self.github.authorize_access_token()
    
    def get_google_user_info(self, token: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Get user info from Google."""
        if not self.google:
            return None
        
        try:
            # Get user info from Google
            resp = self.google.get('https://www.googleapis.com/oauth2/v3/userinfo', token=token)
            user_info = resp.json()
            
            return {
                'provider': 'google',
                'provider_user_id': user_info.get('sub'),
                'email': user_info.get('email'),
                'first_name': user_info.get('given_name', ''),
                'last_name': user_info.get('family_name', ''),
                'profile_picture': user_info.get('picture'),
                'email_verified': user_info.get('email_verified', False)
            }
        except Exception as e:
            current_app.logger.error(f"Error getting Google user info: {e}")
            return None
    
    def get_github_user_info(self, token: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Get user info from GitHub."""
        if not self.github:
            return None
        
        try:
            # Get user info from GitHub
            resp = self.github.get('user', token=token)
            user_info = resp.json()
            
            # Get primary email
            email_resp = self.github.get('user/emails', token=token)
            emails = email_resp.json()
            primary_email = next((e['email'] for e in emails if e['primary']), None)
            
            # Parse name
            full_name = user_info.get('name', '')
            name_parts = full_name.split(' ', 1) if full_name else ['', '']
            first_name = name_parts[0] if len(name_parts) > 0 else ''
            last_name = name_parts[1] if len(name_parts) > 1 else ''
            
            return {
                'provider': 'github',
                'provider_user_id': str(user_info.get('id')),
                'email': primary_email or user_info.get('email'),
                'username': user_info.get('login'),
                'first_name': first_name,
                'last_name': last_name,
                'profile_picture': user_info.get('avatar_url'),
                'email_verified': True  # GitHub emails are verified
            }
        except Exception as e:
            current_app.logger.error(f"Error getting GitHub user info: {e}")
            return None


# Global OAuth handler instance
oauth_handler = OAuthHandler()
