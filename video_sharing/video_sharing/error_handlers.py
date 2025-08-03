from django.shortcuts import render
from django.http import JsonResponse
from django.contrib.auth.decorators import user_passes_test
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
from django.contrib.admin.views.decorators import staff_member_required
from django.core.exceptions import PermissionDenied
from django.http import Http404
import logging
import json
from datetime import datetime

logger = logging.getLogger(__name__)

def handler403(request, exception=None):
    """Professional 403 Forbidden error handler"""
    
    # Log the access attempt
    logger.warning(f"403 Forbidden: {request.path} - User: {request.user} - IP: {request.META.get('REMOTE_ADDR')}")
    
    # For AJAX requests, return JSON
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': False,
            'error': 'Access denied. You do not have permission to access this resource.',
            'error_code': 403,
            'login_required': not request.user.is_authenticated,
            'admin_required': 'admin' in request.path.lower()
        }, status=403)
    
    # Determine the specific reason for access denial
    context = {
        'error_title': 'Access Denied',
        'error_code': 403,
        'user': request.user,
        'requested_path': request.path,
    }
    
    if not request.user.is_authenticated:
        context.update({
            'error_message': 'You must be logged in to access this page.',
            'action_button_text': 'Log In',
            'action_button_url': f'/login/?next={request.path}',
            'secondary_action_text': 'Create Account',
            'secondary_action_url': f'/register/?next={request.path}',
            'user_message': 'Please log in to your account or create a new one to continue.'
        })
    elif 'admin' in request.path.lower() and not request.user.is_staff:
        context.update({
            'error_message': 'This area is restricted to administrators only.',
            'action_button_text': 'Go to Dashboard',
            'action_button_url': '/dashboard/',
            'secondary_action_text': 'Browse Videos',
            'secondary_action_url': '/',
            'user_message': 'If you believe you should have administrative access, please contact your system administrator.'
        })
    else:
        context.update({
            'error_message': 'You do not have the required permissions to access this resource.',
            'action_button_text': 'Go Back',
            'action_button_url': request.META.get('HTTP_REFERER', '/'),
            'secondary_action_text': 'Home',
            'secondary_action_url': '/',
            'user_message': 'Your account may need additional permissions or upgrades to access this content.'
        })
    
    return render(request, 'errors/403.html', context, status=403)

def handler404(request, exception=None):
    """Professional 404 Not Found error handler"""
    
    # Log the 404 for analytics
    logger.info(f"404 Not Found: {request.path} - Referrer: {request.META.get('HTTP_REFERER', 'Direct')}")
    
    # For AJAX requests, return JSON
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': False,
            'error': 'The requested resource was not found.',
            'error_code': 404,
            'suggestions': [
                {'text': 'Browse All Videos', 'url': '/'},
                {'text': 'Search Videos', 'url': '/search/'},
                {'text': 'Popular Content', 'url': '/?sort=popular'}
            ]
        }, status=404)
    
    context = {
        'error_title': 'Page Not Found',
        'error_message': 'The page you are looking for might have been moved, deleted, or does not exist.',
        'error_code': 404,
        'requested_path': request.path,
        'action_button_text': 'Browse Videos',
        'action_button_url': '/',
        'secondary_action_text': 'Search',
        'secondary_action_url': '/search/',
        'user_message': 'Don\'t worry! You can find what you\'re looking for using the search feature or browsing our content.',
        'suggestions': [
            {'text': 'Browse All Videos', 'url': '/'},
            {'text': 'Popular Videos', 'url': '/?sort=popular'},
            {'text': 'Latest Uploads', 'url': '/?sort=latest'},
            {'text': 'Categories', 'url': '/categories/'},
            {'text': 'Upload Video', 'url': '/upload/'},
            {'text': 'My Dashboard', 'url': '/dashboard/'},
        ]
    }
    
    return render(request, 'errors/404.html', context, status=404)

def handler500(request):
    """Professional 500 Internal Server Error handler"""
    
    # Log the server error
    logger.error(f"500 Server Error: {request.path} - User: {request.user} - IP: {request.META.get('REMOTE_ADDR')}")
    
    # Generate error ID for tracking
    error_id = f"ERR-{hash(f'{request.path}{datetime.now().isoformat()}')})"[:8]
    
    # For AJAX requests, return JSON
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': False,
            'error': 'An internal server error occurred. Please try again later.',
            'error_code': 500,
            'error_id': error_id,
            'retry_suggested': True
        }, status=500)
    
    context = {
        'error_title': 'Server Error',
        'error_message': 'We apologize for the inconvenience. Our technical team has been automatically notified and is working to resolve this issue.',
        'error_code': 500,
        'error_id': error_id,
        'user_message': 'Please try refreshing the page in a few moments. If the problem persists, you can report it to our support team.',
        'support_email': 'support@videoshare.com',
        'action_button_text': 'Try Again',
        'action_button_url': request.path,
        'secondary_action_text': 'Go Home',
        'secondary_action_url': '/'
    }
    
    return render(request, 'errors/500.html', context, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def error_report_api(request):
    """API endpoint for client-side error reporting"""
    try:
        data = json.loads(request.body)
        
        # Log the client-side error
        logger.error(f"Client Error Report: {data}")
        
        # Here you could save to database, send to monitoring service, etc.
        
        return JsonResponse({
            'success': True,
            'message': 'Error report received successfully',
            'report_id': f"REPORT-{hash(str(data))})"[:8]
        })
        
    except Exception as e:
        logger.error(f"Failed to process error report: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': 'Failed to process error report'
        }, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def security_incident_api(request):
    """API endpoint for security incident reporting"""
    try:
        data = json.loads(request.body)
        
        # Log the security incident
        logger.warning(f"Security Incident: {data}")
        
        # Here you could integrate with security monitoring tools
        
        return JsonResponse({
            'success': True,
            'message': 'Security incident logged',
            'incident_id': f"SEC-{hash(str(data))})"[:8]
        })
        
    except Exception as e:
        logger.error(f"Failed to log security incident: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': 'Failed to log incident'
        }, status=500)

@require_http_methods(["GET", "HEAD"])
def health_check_api(request):
    """Simple health check endpoint for error recovery"""
    return JsonResponse({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'server': 'VideoShare'
    })

# Custom permission checking decorator
def require_permission(permission_name):
    """Decorator to check specific permissions with professional error handling"""
    def decorator(view_func):
        def wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                raise PermissionDenied("Authentication required")
            
            if not request.user.has_perm(permission_name):
                raise PermissionDenied(f"Permission '{permission_name}' required")
            
            return view_func(request, *args, **kwargs)
        return wrapped_view
    return decorator

def require_staff_or_owner(view_func):
    """Decorator to require staff privileges or object ownership"""
    def wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            raise PermissionDenied("Authentication required")
        
        # If user is staff, allow access
        if request.user.is_staff:
            return view_func(request, *args, **kwargs)
        
        # For non-staff users, check if they own the object
        # This would need to be customized based on the specific view
        # For now, just check if they're accessing their own profile/content
        
        user_id = kwargs.get('user_id') or kwargs.get('pk')
        if user_id and str(request.user.id) == str(user_id):
            return view_func(request, *args, **kwargs)
        
        raise PermissionDenied("Staff privileges or ownership required")
    
    return wrapped_view

# Enhanced admin protection
def enhanced_staff_required(view_func):
    """Enhanced staff requirement with detailed error messages"""
    def wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            logger.warning(f"Unauthenticated admin access attempt: {request.path} from {request.META.get('REMOTE_ADDR')}")
            raise PermissionDenied("Please log in to access the admin area")
        
        if not request.user.is_staff:
            logger.warning(f"Non-staff admin access attempt: {request.user.username} to {request.path}")
            raise PermissionDenied("Administrator privileges required")
        
        return view_func(request, *args, **kwargs)
    
    return wrapped_view
