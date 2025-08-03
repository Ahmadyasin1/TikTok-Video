#!/bin/bash
# Quick Deployment Script for Video Sharing App

echo "🚀 Video Sharing App - Deployment Helper"
echo "========================================"

# Check if git is initialized
if [ ! -d ".git" ]; then
    echo "📁 Initializing Git repository..."
    git init
    git add .
    git commit -m "Initial commit - Video Sharing App"
else
    echo "✅ Git repository already initialized"
fi

# Create .env template for production
echo "📝 Creating environment variables template..."
cat > .env.example << EOF
# Production Environment Variables
SECRET_KEY=your-super-secret-key-here-change-this
DEBUG=False
DATABASE_URL=postgresql://user:password@host:port/database
ALLOWED_HOSTS=yourdomain.com,*.railway.app,*.render.com

# Optional: Google Drive Integration
GOOGLE_DRIVE_STORAGE_JSON_KEY_FILE=path/to/credentials.json
GOOGLE_DRIVE_FOLDER_ID=your-folder-id
EOF

echo "✅ Created .env.example - Copy this to .env and fill in your values"

# Create quick deployment instructions
echo "📋 Next Steps:"
echo "1. Push your code to GitHub:"
echo "   git remote add origin https://github.com/yourusername/video-sharing.git"
echo "   git branch -M main"
echo "   git push -u origin main"
echo ""
echo "2. Choose a deployment platform:"
echo "   🔥 Railway (Recommended): https://railway.app"
echo "   🎨 Render: https://render.com"
echo "   ⚡ Vercel: https://vercel.com"
echo ""
echo "3. Set environment variables in your hosting platform dashboard"
echo "4. Your app will be live! 🎉"

echo ""
echo "📚 Check the deployment guides in:"
echo "   - deploy_railway.md (Recommended)"
echo "   - deploy_render.md"
echo "   - deploy_vercel.md"
