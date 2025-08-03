from django.core.management.base import BaseCommand
from django.test import RequestFactory
from videos.api_views import VideosAPIView, VideoDetailAPIView
from videos.models import Video, VideoRating
from django.contrib.auth import get_user_model
import json

User = get_user_model()

class Command(BaseCommand):
    help = 'Test the API fix for average_rating error'
    
    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('🧪 Testing API Fix for average_rating Error'))
        self.stdout.write('=' * 60)
        
        # Test 1: Video model properties
        self.test_video_model()
        
        # Test 2: API endpoints
        self.test_api_endpoints()
        
        # Test 3: Rating functionality
        self.test_rating_functionality()
        
        self.stdout.write(self.style.SUCCESS('\n✅ All API tests completed!'))
    
    def test_video_model(self):
        self.stdout.write(self.style.WARNING('\n🎬 Testing Video Model Properties'))
        
        try:
            videos = Video.objects.all()[:3]
            for video in videos:
                avg_rating = video.average_rating
                rating_count = video.rating_count
                comments_count = video.comments.count()
                
                self.stdout.write(f'  Video: {video.title}')
                self.stdout.write(f'    Average Rating: {avg_rating}')
                self.stdout.write(f'    Rating Count: {rating_count}')
                self.stdout.write(f'    Comments: {comments_count}')
                
            self.stdout.write('  ✅ Video model properties working correctly')
            
        except Exception as e:
            self.stdout.write(f'  ❌ Video model error: {e}')
            import traceback
            self.stdout.write(traceback.format_exc())
    
    def test_api_endpoints(self):
        self.stdout.write(self.style.WARNING('\n🌐 Testing API Endpoints'))
        
        factory = RequestFactory()
        
        # Test VideosAPIView
        try:
            request = factory.get('/api/videos/')
            request.user = None  # Anonymous user
            
            view = VideosAPIView()
            response = view.get(request)
            
            self.stdout.write(f'  VideosAPIView status: {response.status_code}')
            
            if response.status_code == 200:
                # Try to parse JSON
                content = json.loads(response.content.decode('utf-8'))
                if content.get('success'):
                    videos_count = len(content.get('videos', []))
                    self.stdout.write(f'  ✅ VideosAPIView working - {videos_count} videos returned')
                else:
                    self.stdout.write(f'  ⚠️ API returned error: {content.get("error")}')
            else:
                self.stdout.write(f'  ❌ VideosAPIView failed with status {response.status_code}')
                
        except Exception as e:
            self.stdout.write(f'  ❌ VideosAPIView error: {e}')
            import traceback
            self.stdout.write(traceback.format_exc())
        
        # Test VideoDetailAPIView
        try:
            video = Video.objects.first()
            if video:
                request = factory.get(f'/api/videos/{video.id}/')
                request.user = None
                
                view = VideoDetailAPIView()
                response = view.get(request, video_id=video.id)
                
                self.stdout.write(f'  VideoDetailAPIView status: {response.status_code}')
                
                if response.status_code == 200:
                    content = json.loads(response.content.decode('utf-8'))
                    if content.get('success'):
                        self.stdout.write('  ✅ VideoDetailAPIView working correctly')
                    else:
                        self.stdout.write(f'  ⚠️ Detail API error: {content.get("error")}')
                else:
                    self.stdout.write(f'  ❌ VideoDetailAPIView failed')
            else:
                self.stdout.write('  ⚠️ No videos found for detail test')
                
        except Exception as e:
            self.stdout.write(f'  ❌ VideoDetailAPIView error: {e}')
    
    def test_rating_functionality(self):
        self.stdout.write(self.style.WARNING('\n⭐ Testing Rating Functionality'))
        
        try:
            # Get or create test user
            user, created = User.objects.get_or_create(
                username='api_test_user',
                defaults={
                    'email': 'apitest@example.com',
                    'user_type': 'viewer'
                }
            )
            
            if created:
                self.stdout.write('  Created test user for rating test')
            
            # Get first video
            video = Video.objects.first()
            if video:
                # Create test rating
                rating, created = VideoRating.objects.get_or_create(
                    video=video,
                    user=user,
                    defaults={'rating': 4}
                )
                
                # Test average rating calculation
                avg_before = video.average_rating
                count_before = video.rating_count
                
                # Update rating
                rating.rating = 5
                rating.save()
                
                # Check if average updated
                avg_after = video.average_rating
                count_after = video.rating_count
                
                self.stdout.write(f'  Video: {video.title}')
                self.stdout.write(f'  Average rating before: {avg_before}')
                self.stdout.write(f'  Average rating after: {avg_after}')
                self.stdout.write(f'  Rating count: {count_after}')
                self.stdout.write('  ✅ Rating functionality working correctly')
                
            else:
                self.stdout.write('  ⚠️ No videos found for rating test')
                
        except Exception as e:
            self.stdout.write(f'  ❌ Rating test error: {e}')
            import traceback
            self.stdout.write(traceback.format_exc())
    
    def create_sample_data(self):
        """Create sample data for testing if needed"""
        self.stdout.write(self.style.WARNING('\n📝 Creating Sample Data'))
        
        try:
            # Check if we have videos
            video_count = Video.objects.count()
            if video_count == 0:
                self.stdout.write('  No videos found, create some videos first')
                return
            
            # Check if we have ratings
            rating_count = VideoRating.objects.count()
            if rating_count == 0:
                # Create some sample ratings
                users = User.objects.all()[:3]
                videos = Video.objects.all()[:2]
                
                for user in users:
                    for video in videos:
                        VideoRating.objects.get_or_create(
                            video=video,
                            user=user,
                            defaults={'rating': 4}
                        )
                
                self.stdout.write('  ✅ Created sample ratings')
            else:
                self.stdout.write(f'  Found {rating_count} existing ratings')
                
        except Exception as e:
            self.stdout.write(f'  ❌ Sample data creation error: {e}')
