cd C:\path\to\PathPilot# 🔐 OAuth Setup Guide - Google & GitHub Login

This guide will help you set up Google and GitHub OAuth authentication for PathPilot.

---

## 📋 Prerequisites

1. A Google account (for Google OAuth)
2. A GitHub account (for GitHub OAuth)
3. Your application running locally or deployed

---

## 🔧 Installation

First, install the required OAuth dependencies:

```powershell
pip install -r requirements.txt
```

This will install:
- `Authlib>=1.2.0` - OAuth library
- `httpx>=0.24.0` - HTTP client for OAuth

---

## 🌐 Part 1: Google OAuth Setup

### Step 1: Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click **"Select a project"** → **"New Project"**
3. Enter project name: `PathPilot` (or your preferred name)
4. Click **"Create"**

### Step 2: Enable Google+ API

1. In the Google Cloud Console, select your project
2. Go to **"APIs & Services"** → **"Library"**
3. Search for **"Google+ API"**
4. Click on it and press **"Enable"**

### Step 3: Configure OAuth Consent Screen

1. Go to **"APIs & Services"** → **"OAuth consent screen"**
2. Select **"External"** (unless you have a Google Workspace)
3. Click **"Create"**
4. Fill in the required fields:
   - **App name**: PathPilot
   - **User support email**: Your email
   - **Developer contact email**: Your email
5. Click **"Save and Continue"**
6. On the **Scopes** page, click **"Add or Remove Scopes"**
7. Add these scopes:
   - `openid`
   - `email`
   - `profile`
8. Click **"Save and Continue"**
9. Add test users (your email) if in testing mode
10. Click **"Save and Continue"**

### Step 4: Create OAuth Credentials

1. Go to **"APIs & Services"** → **"Credentials"**
2. Click **"Create Credentials"** → **"OAuth client ID"**
3. Select **"Web application"**
4. Configure:
   - **Name**: PathPilot Web Client
   - **Authorized JavaScript origins**:
     - `http://localhost:5000`
     - `http://127.0.0.1:5000`
   - **Authorized redirect URIs**:
     - `http://localhost:5000/auth/google/callback`
     - `http://127.0.0.1:5000/auth/google/callback`
5. Click **"Create"**
6. **Copy** the **Client ID** and **Client Secret**

### Step 5: Add Google Credentials to .env

1. Create a `.env` file in the root directory (copy from `.env.example`):
   ```powershell
   cp .env.example .env
   ```

2. Edit `.env` and add your Google credentials:
   ```env
   GOOGLE_CLIENT_ID=your-actual-client-id.apps.googleusercontent.com
   GOOGLE_CLIENT_SECRET=your-actual-client-secret
   ```

---

## 🐙 Part 2: GitHub OAuth Setup

### Step 1: Create a GitHub OAuth App

1. Go to [GitHub Settings](https://github.com/settings/profile)
2. Click **"Developer settings"** (bottom of left sidebar)
3. Click **"OAuth Apps"**
4. Click **"New OAuth App"**

### Step 2: Configure OAuth App

Fill in the application details:

- **Application name**: PathPilot
- **Homepage URL**: `http://localhost:5000`
- **Application description**: AI-Powered Career Path Advisor
- **Authorization callback URL**: `http://127.0.0.1:5000/auth/github/callback`

Click **"Register application"**

### Step 3: Generate Client Secret

1. After creating the app, you'll see your **Client ID**
2. Click **"Generate a new client secret"**
3. **Copy** both the **Client ID** and **Client Secret** immediately
   - ⚠️ The secret will only be shown once!

### Step 4: Add GitHub Credentials to .env

Edit your `.env` file and add GitHub credentials:

```env
GITHUB_CLIENT_ID=your-github-client-id
GITHUB_CLIENT_SECRET=your-github-client-secret
```

---

## 📝 Complete .env Configuration

Your `.env` file should look like this:

```env
# Flask Configuration
SECRET_KEY=your-secret-key-change-this-in-production
FLASK_ENV=development
FLASK_DEBUG=1

# MongoDB Configuration
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/?appName=Cluster0
MONGODB_DB=career_advisor

# OAuth Configuration (Google)
GOOGLE_CLIENT_ID=123456789-abcdefghijk.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=GOCSPX-your_actual_secret_here

# OAuth Configuration (GitHub)
GITHUB_CLIENT_ID=Iv1.a1b2c3d4e5f6g7h8
GITHUB_CLIENT_SECRET=1234567890abcdef1234567890abcdef12345678

# OAuth Redirect URI
OAUTH_REDIRECT_URI=http://127.0.0.1:5000
```

---

## 🚀 Testing OAuth Login

### Step 1: Start the Application

```powershell
python run.py
```

### Step 2: Open Browser

Navigate to: `http://127.0.0.1:5000`

### Step 3: Test Google Login

1. Click the **Google** button on the login page
2. You'll be redirected to Google's login page
3. Sign in with your Google account
4. Grant permissions to PathPilot
5. You'll be redirected back and logged in automatically

### Step 4: Test GitHub Login

1. Click the **GitHub** button on the login page
2. You'll be redirected to GitHub's authorization page
3. Click **"Authorize"**
4. You'll be redirected back and logged in automatically

---

## 🔒 Security Best Practices

### 1. Never Commit Credentials

Add `.env` to your `.gitignore`:

```gitignore
.env
*.env
!.env.example
```

### 2. Use Strong Secret Keys

Generate a secure secret key:

```python
import secrets
print(secrets.token_hex(32))
```

### 3. Production Configuration

For production deployment:

1. **Update redirect URIs** in Google Cloud Console and GitHub OAuth settings:
   - Replace `http://localhost:5000` with your production domain
   - Example: `https://pathpilot.com/auth/google/callback`

2. **Update .env** with production URLs:
   ```env
   OAUTH_REDIRECT_URI=https://pathpilot.com
   ```

3. **Enable HTTPS** - OAuth requires HTTPS in production

---

## 🐛 Troubleshooting

### Google Login Not Working

**Error: "redirect_uri_mismatch"**
- ✅ Check that redirect URI in Google Console exactly matches: `http://127.0.0.1:5000/auth/google/callback`
- ✅ Make sure you're accessing the app via `127.0.0.1` not `localhost`

**Error: "invalid_client"**
- ✅ Verify `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` in `.env`
- ✅ Make sure there are no extra spaces or quotes

**Error: "access_denied"**
- ✅ User denied permission - this is normal user behavior
- ✅ Make sure you added your email as a test user in OAuth consent screen

### GitHub Login Not Working

**Error: "The redirect_uri MUST match the registered callback URL"**
- ✅ Check redirect URI in GitHub OAuth settings: `http://127.0.0.1:5000/auth/github/callback`
- ✅ Ensure you're using `127.0.0.1` not `localhost`

**Error: "Application suspended"**
- ✅ Your OAuth app might be suspended - check GitHub notifications

**Error: "No email found"**
- ✅ GitHub user must have a public email or primary email
- ✅ Go to GitHub Settings → Emails → Make sure an email is set

### General Issues

**OAuth buttons show error message**
- ✅ Check that `.env` file exists and has correct credentials
- ✅ Restart the Flask application after changing `.env`
- ✅ Check application logs for specific error messages

**Dependencies not installed**
- ✅ Run `pip install -r requirements.txt` again
- ✅ Make sure you're in the correct virtual environment

---

## 📊 How It Works

### Authentication Flow

```
1. User clicks "Google" or "GitHub" button
   ↓
2. App redirects to OAuth provider (Google/GitHub)
   ↓
3. User logs in and grants permissions
   ↓
4. OAuth provider redirects back to callback URL with code
   ↓
5. App exchanges code for access token
   ↓
6. App fetches user info (email, name, etc.)
   ↓
7. App creates/finds user account
   ↓
8. User is logged in and redirected to home page
```

### User Account Creation

- **First-time users**: Account is automatically created
- **Existing users**: Logged in with existing account (matched by email)
- **No password required**: OAuth users don't need passwords
- **Profile info**: Name and email are fetched from OAuth provider

---

## 🎯 Features Implemented

✅ **Google OAuth Login**
- Sign in with Google account
- Automatic user creation
- Profile information sync

✅ **GitHub OAuth Login**
- Sign in with GitHub account
- Automatic user creation
- Username and email sync

✅ **Seamless Integration**
- Works alongside email/password login
- Same user experience after login
- Secure session management

✅ **Error Handling**
- Graceful error messages
- Fallback to regular login
- Detailed logging for debugging

---

## 🔄 Updating Credentials

If you need to change OAuth credentials:

1. Update credentials in Google Cloud Console or GitHub
2. Update `.env` file with new credentials
3. Restart the Flask application:
   ```powershell
   # Stop the server (Ctrl+C)
   python run.py
   ```

---

## 📚 Additional Resources

- [Google OAuth Documentation](https://developers.google.com/identity/protocols/oauth2)
- [GitHub OAuth Documentation](https://docs.github.com/en/apps/oauth-apps/building-oauth-apps)
- [Authlib Documentation](https://docs.authlib.org/en/latest/)
- [Flask OAuth Integration](https://docs.authlib.org/en/latest/client/flask.html)

---

## ✅ Checklist

Before going live, make sure:

- [ ] Google OAuth credentials configured
- [ ] GitHub OAuth credentials configured
- [ ] `.env` file created with actual credentials
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Tested Google login locally
- [ ] Tested GitHub login locally
- [ ] `.env` added to `.gitignore`
- [ ] Production redirect URIs configured (if deploying)
- [ ] HTTPS enabled (for production)

---

## 🎉 Success!

Once configured, users can:
- Sign in with Google in one click
- Sign in with GitHub in one click
- No need to remember passwords
- Faster registration process
- Secure authentication

**Your OAuth authentication is now ready! 🚀**
