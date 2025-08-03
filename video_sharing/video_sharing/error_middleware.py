from django.http import HttpResponseForbidden, HttpResponseNotFound, HttpResponseServerError
from django.shortcuts import render
from django.utils.deprecation import MiddlewareMixin
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
import logging
import traceback

logger = logging.getLogger(__name__)

class ProfessionalErrorHandlingMiddleware(MiddlewareMixin):
    """
    Comprehensive error handling middleware for professional user experience
    """
    
    def process_exception(self, request, exception):
        """Handle all exceptions with professional error pages"""
        try:
            # Log the error with full traceback
            logger.error(f"Unhandled exception: {str(exception)}")
            logger.error(f"Traceback: {traceback.format_exc()}")
            logger.error(f"Request path: {request.path}")
            logger.error(f"User: {request.user if hasattr(request, 'user') else 'Anonymous'}")
            
            # For AJAX requests, return JSON error
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                from django.http import JsonResponse
                return JsonResponse({
                    'success': False,
                    'error': 'An unexpected error occurred. Please try again later.',
                    'error_code': 500
                }, status=500)
            
            # For regular requests, show professional error page
            context = {
                'error_title': 'Unexpected Error',
                'error_message': 'We apologize for the inconvenience. Our team has been notified.',
                'error_code': 500,
                'user_message': 'Please try refreshing the page or contact support if the problem persists.',
                'support_email': 'support@videoshare.com',
                'error_id': f"ERR-{hash(str(exception))}"[:8]
            }
            
            return render(request, 'errors/500.html', context, status=500)
            
        except Exception as e:
            # Fallback error handling
            logger.critical(f"Error in error handling middleware: {str(e)}")
            return HttpResponseServerError("A critical error occurred. Please contact support.")

class AccessControlMiddleware(MiddlewareMixin):
    """
    Handle permission-based access control with professional error messages
    """
    
    def process_response(self, request, response):
        """Process responses and handle permission errors"""
        
        # Handle 403 Forbidden errors
        if response.status_code == 403:
            # For AJAX requests
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                from django.http import JsonResponse
                return JsonResponse({
                    'success': False,
                    'error': 'You do not have permission to access this resource.',
                    'error_code': 403,
                    'action_required': 'login' if not request.user.is_authenticated else 'upgrade_account'
                }, status=403)
            
            # For regular requests
            context = {
                'error_title': 'Access Denied',
                'error_code': 403,
                'user': request.user,
                'requested_path': request.path,
            }
            
            if not request.user.is_authenticated:
                context.update({
                    'error_message': 'You need to log in to access this page.',
                    'action_button_text': 'Log In',
                    'action_button_url': '/login/',
                    'secondary_action_text': 'Create Account',
                    'secondary_action_url': '/register/'
                })
            elif not request.user.is_staff and 'admin' in request.path:
                context.update({
                    'error_message': 'This area is restricted to administrators only.',
                    'action_button_text': 'Go to Dashboard',
                    'action_button_url': '/dashboard/',
                    'secondary_action_text': 'Browse Videos',
                    'secondary_action_url': '/'
                })
            else:
                context.update({
                    'error_message': 'You do not have permission to access this resource.',
                    'action_button_text': 'Go Back',
                    'action_button_url': request.META.get('HTTP_REFERER', '/'),
                    'secondary_action_text': 'Home',
                    'secondary_action_url': '/'
                })
            
            return render(request, 'errors/403.html', context, status=403)
        
        # Handle 404 Not Found errors
        elif response.status_code == 404:
            # For AJAX requests
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                from django.http import JsonResponse
                return JsonResponse({
                    'success': False,
                    'error': 'The requested resource was not found.',
                    'error_code': 404
                }, status=404)
            
            # For regular requests
            context = {
                'error_title': 'Page Not Found',
                'error_message': 'The page you are looking for might have been moved, deleted, or does not exist.',
                'error_code': 404,
                'requested_path': request.path,
                'action_button_text': 'Browse Videos',
                'action_button_url': '/',
                'secondary_action_text': 'Search',
                'secondary_action_url': '/search/',
                'suggestions': [
                    {'text': 'Browse All Videos', 'url': '/'},
                    {'text': 'Popular Videos', 'url': '/?sort=popular'},
                    {'text': 'Latest Uploads', 'url': '/?sort=latest'},
                    {'text': 'Upload Video', 'url': '/upload/'},
                ]
            }
            
            return render(request, 'errors/404.html', context, status=404)
        
        return response

class SecurityMiddleware(MiddlewareMixin):
    """
    Enhanced security middleware with professional error handling
    """
    
    def process_request(self, request):
        """Process requests for security violations"""
        
        # Check for suspicious activity
        suspicious_patterns = [
            '.php', '.asp', '.jsp', 'wp-admin', 'phpmyadmin',
            'eval(', 'base64_decode', '<script>', 'javascript:',
            'union select', 'drop table', 'delete from'
        ]
        
        path_lower = request.path.lower()
        if any(pattern in path_lower for pattern in suspicious_patterns):
            logger.warning(f"Suspicious request blocked: {request.path} from {request.META.get('REMOTE_ADDR')}")
            
            context = {
                'error_title': 'Suspicious Activity Detected',
                'error_message': 'Your request has been blocked for security reasons.',
                'error_code': 403,
                'user_message': 'If you believe this is an error, please contact our support team.',
                'support_email': 'security@videoshare.com'
            }
            
            return render(request, 'errors/security.html', context, status=403)
        
        return None

class RateLimitMiddleware(MiddlewareMixin):
    """
    Simple rate limiting with professional error messages
    """
    
    def __init__(self, get_response=None):
        self.get_response = get_response
        self.request_counts = {}
        super().__init__(get_response)
    
    def process_request(self, request):
        """Basic rate limiting"""
        import time
        
        # Get client IP
        client_ip = request.META.get('HTTP_X_FORWARDED_FOR')
        if client_ip:
            client_ip = client_ip.split(',')[0].strip()
        else:
            client_ip = request.META.get('REMOTE_ADDR')
        
        # Simple rate limiting (100 requests per minute)
        current_time = time.time()
        minute_ago = current_time - 60
        
        if client_ip not in self.request_counts:
            self.request_counts[client_ip] = []
        
        # Clean old requests
        self.request_counts[client_ip] = [
            req_time for req_time in self.request_counts[client_ip] 
            if req_time > minute_ago
        ]
        
        # Check rate limit
        if len(self.request_counts[client_ip]) > 100:
            logger.warning(f"Rate limit exceeded for IP: {client_ip}")
            
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                from django.http import JsonResponse
                return JsonResponse({
                    'success': False,
                    'error': 'Too many requests. Please slow down.',
                    'error_code': 429,
                    'retry_after': 60
                }, status=429)
            
            context = {
                'error_title': 'Too Many Requests',
                'error_message': 'You have made too many requests in a short time.',
                'error_code': 429,
                'user_message': 'Please wait a moment before trying again.',
                'retry_after': '1 minute'
            }
            
            return render(request, 'errors/429.html', context, status=429)
        
        # Add current request
        self.request_counts[client_ip].append(current_time)
        
        return None
