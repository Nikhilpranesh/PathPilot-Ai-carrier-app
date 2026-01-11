# ⚡ Quick OAuth Setup - TL;DR

## 🚨 Current Status

Google and GitHub login buttons are **now functional** but require OAuth credentials to work.

---

## 🔧 Quick Setup (5 minutes)

### 1. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 2. Create .env File
```powershell
cp .env.example .env
```

### 3. Get Google Credentials

1. Go to: https://console.cloud.google.com/
2. Create new project → Enable Google+ API
3. Create OAuth credentials (Web application)
4. Add redirect URI: `http://127.0.0.1:5000/auth/google/callback`
5. Copy Client ID and Secret

### 4. Get GitHub Credentials

1. Go to: https://github.com/settings/developers
2. New OAuth App
3. Callback URL: `http://127.0.0.1:5000/auth/github/callback`
4. Copy Client ID and Secret

### 5. Update .env

```env
GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your-client-secret

GITHUB_CLIENT_ID=your-github-client-id
GITHUB_CLIENT_SECRET=your-github-client-secret
```

### 6. Restart Server

```powershell
python run.py
```

---

## ✅ What's Been Fixed

- ✅ OAuth dependencies added to `requirements.txt`
- ✅ OAuth handler created (`src/auth/oauth_handler.py`)
- ✅ OAuth routes added to web routes
- ✅ Login buttons now link to OAuth endpoints
- ✅ Automatic user creation on first OAuth login
- ✅ Environment variables configured in `.env.example`

---

## 🎯 What You Need To Do

**Option 1: Set up OAuth (Recommended)**
- Follow the setup guide in `OAUTH_SETUP_GUIDE.md`
- Takes ~5-10 minutes per provider
- Enables Google and GitHub login

**Option 2: Use Email/Password Login (Already Working)**
- No setup needed
- Use demo account: `demo@example.com` / `demo123`
- Or create new account via signup

---

## 📚 Full Documentation

See `OAUTH_SETUP_GUIDE.md` for:
- Detailed step-by-step instructions
- Screenshots and examples
- Troubleshooting guide
- Security best practices
- Production deployment tips

---

## 🐛 Common Issues

**"Google login is not configured"**
→ You need to add credentials to `.env` file

**"redirect_uri_mismatch"**
→ Use `http://127.0.0.1:5000` not `localhost`

**Dependencies error**
→ Run `pip install -r requirements.txt`

---

## 💡 Quick Test

Without OAuth credentials, you can still:
- Use email/password login ✅
- Create new accounts ✅
- All other features work ✅

The OAuth buttons will show a friendly error message until configured.
