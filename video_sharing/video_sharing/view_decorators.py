from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import Http404, JsonResponse
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_protect
from functools import wraps
import logging

logger = logging.getLogger(__name__)

def professional_view(view_func):
    """
    Decorator that adds professional error handling to any view
    """
    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        try:
            return view_func(request, *args, **kwargs)
        except PermissionDenied as e:
            logger.warning(f"Permission denied in {view_func.__name__}: {str(e)} - User: {request.user}")
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'error': str(e),
                    'error_code': 403,
                    'requires_login': not request.user.is_authenticated
                }, status=403)
            raise  # Let the middleware handle it
        except Http404 as e:
            logger.info(f"404 in {view_func.__name__}: {request.path}")
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'error': 'Resource not found',
                    'error_code': 404
                }, status=404)
            raise  # Let the middleware handle it
        except Exception as e:
            logger.error(f"Unexpected error in {view_func.__name__}: {str(e)}")
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'error': 'An unexpected error occurred',
                    'error_code': 500
                }, status=500)
            raise  # Let the middleware handle it
    
    return wrapped_view

def require_authenticated_user(view_func):
    """
    Enhanced login required decorator with professional error messages
    """
    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'error': 'Authentication required',
                    'error_code': 401,
                    'login_url': '/login/',
                    'action_required': 'login'
                }, status=401)
            
            messages.info(request, 'Please log in to access this page.')
            return redirect(f'/login/?next={request.path}')
        
        return view_func(request, *args, **kwargs)
    
    return wrapped_view

def require_staff_access(view_func):
    """
    Decorator for admin/staff-only views with professional error handling
    """
    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            logger.warning(f"Unauthenticated admin access attempt: {request.path}")
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'error': 'Authentication required for admin access',
                    'error_code': 401,
                    'login_url': '/login/',
                    'admin_required': True
                }, status=401)
            
            messages.warning(request, 'Administrator login required.')
            return redirect(f'/login/?next={request.path}')
        
        if not request.user.is_staff:
            logger.warning(f"Non-staff admin access attempt: {request.user.username}")
            raise PermissionDenied('Administrator privileges required')
        
        return view_func(request, *args, **kwargs)
    
    return wrapped_view

def safe_get_object_or_404(model, **kwargs):
    """
    Enhanced get_object_or_404 with better error messages
    """
    try:
        return get_object_or_404(model, **kwargs)
    except Http404:
        # Log the 404 for analytics
        model_name = model._meta.verbose_name if hasattr(model, '_meta') else str(model)
        logger.info(f"Object not found: {model_name} with {kwargs}")
        raise Http404(f"The requested {model_name} was not found or has been removed.")

def handle_form_errors(form, request):
    """
    Professional form error handling
    """
    if form.errors:
        # Log form validation errors
        logger.warning(f"Form validation errors: {form.errors}")
        
        # For AJAX requests, return structured error response
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': False,
                'error': 'Please correct the errors below',
                'errors': form.errors,
                'error_code': 400
            }, status=400)
        
        # For regular requests, add user-friendly messages
        for field, errors in form.errors.items():
            for error in errors:
                if field == '__all__':
                    messages.error(request, error)
                else:
                    field_name = form.fields[field].label if field in form.fields else field
                    messages.error(request, f"{field_name}: {error}")
    
    return None

def validate_ajax_request(view_func):
    """
    Decorator to ensure proper AJAX request handling
    """
    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            try:
                response = view_func(request, *args, **kwargs)
                # Ensure all AJAX responses are JSON
                if not isinstance(response, JsonResponse):
                    return JsonResponse({
                        'success': True,
                        'message': 'Operation completed successfully'
                    })
                return response
            except Exception as e:
                logger.error(f"AJAX error in {view_func.__name__}: {str(e)}")
                return JsonResponse({
                    'success': False,
                    'error': 'An error occurred while processing your request',
                    'error_code': 500
                }, status=500)
        else:
            return view_func(request, *args, **kwargs)
    
    return wrapped_view

def rate_limit_view(max_requests=100, window_seconds=60):
    """
    Simple view-level rate limiting decorator
    """
    def decorator(view_func):
        # This would need to be implemented with proper storage (Redis, etc.)
        # For now, it's a placeholder
        @wraps(view_func)
        def wrapped_view(request, *args, **kwargs):
            # Rate limiting logic would go here
            return view_func(request, *args, **kwargs)
        return wrapped_view
    return decorator

def log_user_action(action_name):
    """
    Decorator to log user actions for auditing
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapped_view(request, *args, **kwargs):
            # Log the user action
            logger.info(f"User action: {action_name} - User: {request.user} - IP: {request.META.get('REMOTE_ADDR')}")
            
            try:
                response = view_func(request, *args, **kwargs)
                # Log successful completion
                logger.info(f"User action completed: {action_name} - User: {request.user}")
                return response
            except Exception as e:
                # Log failed action
                logger.error(f"User action failed: {action_name} - User: {request.user} - Error: {str(e)}")
                raise
        
        return wrapped_view
    return decorator
