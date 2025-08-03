# Deploy to Railway (Recommended)

## Step 1: Prepare Your Project
Your project is already configured! You have:
- ✅ Procfile
- ✅ requirements.txt  
- ✅ runtime.txt
- ✅ Production settings

## Step 2: Create Railway Account
1. Go to https://railway.app
2. Sign up with GitHub account (recommended)

## Step 3: Deploy
1. Click "New Project"
2. Select "Deploy from GitHub repo"
3. Connect your GitHub account
4. Push your code to GitHub first:

```bash
# Initialize git repository
git init
git add .
git commit -m "Initial commit"

# Create GitHub repository and push
git remote add origin https://github.com/yourusername/video-sharing.git
git branch -M main
git push -u origin main
```

## Step 4: Configure Environment Variables
In Railway dashboard, add these environment variables:
- `SECRET_KEY`: Generate a new secret key
- `DEBUG`: False
- `DATABASE_URL`: (Railway will provide PostgreSQL automatically)

## Step 5: Domain
Railway will provide a free domain like: https://your-app-name.railway.app

## Features:
- ✅ Free 500 hours/month
- ✅ Automatic PostgreSQL database
- ✅ Custom domain support
- ✅ Easy GitHub integration
- ✅ Automatic deployments
