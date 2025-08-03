# Deploy to Vercel (For Static + API)

## Step 1: Install Vercel CLI
```bash
npm install -g vercel
```

## Step 2: Create vercel.json
```json
{
  "version": 2,
  "builds": [
    {
      "src": "video_sharing/wsgi.py",
      "use": "@vercel/python",
      "config": { "maxLambdaSize": "15mb", "runtime": "python3.9" }
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "video_sharing/wsgi.py"
    }
  ]
}
```

## Step 3: Deploy
```bash
vercel --prod
```

## Features:
- ✅ Completely free
- ✅ Global CDN
- ✅ Custom domain
- ✅ Automatic deployments
- ⚠️ Limited for large files/videos
