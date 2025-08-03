from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from . import error_handlers

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('videos.urls')),
    path('users/', include('users.urls')),
    # Error handling API endpoints
    path('api/error-report/', error_handlers.error_report_api, name='error_report_api'),
    path('api/security-incident/', error_handlers.security_incident_api, name='security_incident_api'),
    path('api/health/', error_handlers.health_check_api, name='health_check_api'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Professional error handlers
handler403 = 'video_sharing.error_handlers.handler403'
handler404 = 'video_sharing.error_handlers.handler404'
handler500 = 'video_sharing.error_handlers.handler500'
