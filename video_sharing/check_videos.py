import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'video_sharing.settings')
django.setup()

from videos.models import Video

print(f"Total videos in database: {Video.objects.count()}")
print(f"Active videos: {Video.objects.filter(is_active=True).count()}")

videos = Video.objects.all()[:5]
for video in videos:
    print(f"Video {video.id}: '{video.title}' - Active: {video.is_active} - Creator: {video.creator}")
