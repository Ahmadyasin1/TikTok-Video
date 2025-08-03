# Deploy to Render (Alternative)

## Step 1: Create Render Account
1. Go to https://render.com
2. Sign up with GitHub account

## Step 2: Create Web Service
1. Click "New" → "Web Service"
2. Connect your GitHub repository
3. Configure:
   - Environment: Python 3
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn video_sharing.wsgi:application`

## Step 3: Environment Variables
Add these in Render dashboard:
- `SECRET_KEY`: Your Django secret key
- `DEBUG`: False
- `DATABASE_URL`: (Render provides PostgreSQL)

## Step 4: Domain
Render provides: https://your-app-name.onrender.com

## Features:
- ✅ Completely free tier
- ✅ Automatic SSL certificates
- ✅ PostgreSQL database included
- ✅ Custom domain support
- ✅ GitHub integration
