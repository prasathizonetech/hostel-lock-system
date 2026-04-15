from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps


def admin_required(view_func):
    """
    Decorator to restrict access to admin users only.
    Admin can be defined by:
    - is_staff=True in Django User model
    - role='admin' in StudentProfile model
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        # Check if user is authenticated
        if not request.user.is_authenticated:
            messages.error(request, "Please login to access this page.")
            return redirect('login')
        
        # Check if user is admin (either is_staff or role='admin')
        is_admin = False
        
        if hasattr(request.user, 'profile'):
            # Check profile role
            is_admin = request.user.profile.role == 'admin'
        
        # Also allow Django staff users
        if request.user.is_staff:
            is_admin = True
        
        if not is_admin:
            messages.error(request, "Access denied. Admin privileges required.")
            # Redirect to appropriate dashboard based on role
            if hasattr(request.user, 'profile') and request.user.profile.role == 'student':
                return redirect('student_dashboard')
            return redirect('login')
        
        return view_func(request, *args, **kwargs)
    
    return wrapper


def student_required(view_func):
    """
    Decorator to restrict access to student users only.
    Students are users with role='student' in their profile.
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        # Check if user is authenticated
        if not request.user.is_authenticated:
            messages.error(request, "Please login to access this page.")
            return redirect('login')
        
        # Check if user is a student
        is_student = False
        
        if hasattr(request.user, 'profile'):
            # Check profile role
            is_student = request.user.profile.role == 'student'
        
        # If no profile exists, treat as student (backward compatibility)
        # or you can set is_student = False
        
        if not is_student:
            messages.error(request, "Access denied. Student privileges required.")
            # Redirect to admin dashboard if admin
            if request.user.is_staff or (hasattr(request.user, 'profile') and request.user.profile.role == 'admin'):
                return redirect('admin_dashboard')
            return redirect('login')
        
        return view_func(request, *args, **kwargs)
    
    return wrapper


def role_required(allowed_roles):
    """
    Generic decorator to restrict access based on roles.
    
    Usage:
        @role_required(['admin'])
        def my_view(request):
            ...
    
    Args:
        allowed_roles: List of allowed roles (e.g., ['admin', 'student'])
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            # Check if user is authenticated
            if not request.user.is_authenticated:
                messages.error(request, "Please login to access this page.")
                return redirect('login')
            
            # Get user's role
            user_role = 'student'  # Default role
            
            if hasattr(request.user, 'profile'):
                user_role = request.user.profile.role
            
            # Also check is_staff for admin
            if request.user.is_staff:
                user_role = 'admin'
            
            # Check if user's role is in allowed roles
            if user_role not in allowed_roles:
                messages.error(request, f"Access denied. Required roles: {', '.join(allowed_roles)}")
                return redirect('login')
            
            return view_func(request, *args, **kwargs)
        
        return wrapper
    return decorator

