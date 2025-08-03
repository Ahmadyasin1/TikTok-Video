@echo off
echo 🚀 Video Sharing App - Quick Deployment Setup
echo =============================================

echo 📁 Setting up Git repository...
if not exist ".git" (
    git init
    echo ✅ Git repository initialized
) else (
    echo ✅ Git repository already exists
)

echo 📝 Adding all files...
git add .

echo 💬 Creating initial commit...
git commit -m "Initial commit - Video Sharing App ready for deployment"

echo.
echo 🎯 Next Steps:
echo 1. Create a new repository on GitHub
echo 2. Copy and run these commands:
echo.
echo    git remote add origin https://github.com/YOUR_USERNAME/video-sharing.git
echo    git branch -M main
echo    git push -u origin main
echo.
echo 3. Then deploy to Railway, Render, or Vercel
echo    See DEPLOYMENT_GUIDE.md for detailed instructions
echo.
echo 🎉 Your app is ready for deployment!

pause
