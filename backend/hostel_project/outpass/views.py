from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.contrib.auth.models import User
from .models import OutPass, StudentProfile
from .decorators import admin_required, student_required


# ================================
# HELPER FUNCTIONS
# ================================

def get_user_role(user):
    """
    Get the role of a user.
    Returns 'admin' if user is_staff or profile.role is 'admin'
    Returns 'student' otherwise
    """
    if user.is_staff:
        return 'admin'
    
    if hasattr(user, 'profile'):
        return user.profile.role
    
    return 'student'


def redirect_by_role(user):
    """
    Redirect user to appropriate dashboard based on their role.
    Returns the URL name to redirect to.
    """
    role = get_user_role(user)
    
    if role == 'admin':
        return 'admin_dashboard'
    else:
        return 'student_dashboard'


# ================================
# LOGIN VIEW
# ================================

def login_view(request):
    # Prevent redirect loop: If user is already logged in but has no valid session
    # or session is corrupted, logout first then show login page
    if request.user.is_authenticated:
        # Verify the user actually exists in database
        try:
            # Force refresh from database to ensure user is valid
            request.user.refresh_from_db()
            # If we get here, user is valid - redirect to appropriate dashboard
            return redirect(redirect_by_role(request.user))
        except:
            # User doesn't exist or is corrupted - logout and show login
            logout(request)
    
    # Initialize next_url as None
    next_url = None
    
    # Handle 'next' parameter from both GET and POST
    # Django's @login_required passes ?next=/student-dashboard/
    if request.method == 'GET':
        next_url = request.GET.get('next')
    elif request.method == 'POST':
        next_url = request.POST.get('next')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        # Validate input
        if not username or not password:
            messages.error(request, "Please enter both username and password")
            return render(request, 'login.html')

        # Authenticate using Django's built-in auth system
        # Uses PBKDF2SHA256 password hashing (secure)
        user = authenticate(request, username=username, password=password)

        if user is not None:
            # Check if user is active
            if user.is_active:
                login(request, user)
                
                # Get the redirect URL based on role
                redirect_url = redirect_by_role(user)
                
                # Welcome message based on role
                role = get_user_role(user)
                if role == 'admin':
                    messages.success(request, f"Welcome Admin {user.username}!")
                else:
                    messages.success(request, f"Welcome {user.username}!")
                
                # CRITICAL FIX: Handle 'next' parameter properly
                # Priority: 1) next parameter from form/URL, 2) role-based redirect
                # Only redirect to 'next' if it's a safe internal URL
                if next_url and next_url.startswith('/'):
                    # Validate next_url is safe (no open redirect vulnerability)
                    # Only allow internal URLs
                    if not next_url.startswith('//') and not next_url.startswith('http'):
                        # Double-check user has permission to access next_url
                        # For dashboards, redirect to role-based dashboard instead
                        if 'dashboard' in next_url:
                            # Let role-based logic handle dashboard redirect
                            pass
                        else:
                            return redirect(next_url)
                
                return redirect(redirect_url)
            else:
                messages.error(request, "Your account is disabled. Contact administrator.")
        else:
            # Invalid credentials - show error message
            messages.error(request, "Invalid username or password.")
    
    context = {
        'next': next_url,  # Pass next to template for form submission
    }
    return render(request, 'login.html', context)


# ================================
# LOGOUT VIEW
# ================================

def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('login')


# ================================
# UNIFIED DASHBOARD (Redirects based on role)
# ================================

@login_required
def dashboard(request):
    """
    Unified dashboard that redirects to appropriate dashboard based on role.
    This is the main entry point after login.
    """
    return redirect(redirect_by_role(request.user))


# ================================
# ADMIN DASHBOARD
# ================================

@login_required
@admin_required
def admin_dashboard(request):
    """
    Admin dashboard - only accessible by admin users.
    Shows all outpass records and statistics.
    """
    # Get all outpass records
    records = OutPass.objects.all().order_by('-time_out')
    total_inside = OutPass.objects.filter(status='IN').count()
    total_outside = OutPass.objects.filter(status='OUT').count()
    total_students = StudentProfile.objects.filter(role='student').count()

    context = {
        'records': records,
        'total_inside': total_inside,
        'total_outside': total_outside,
        'total_students': total_students,
        'user': request.user,
    }
    return render(request, 'admin_dashboard.html', context)


# ================================
# STUDENT DASHBOARD
# ================================

@login_required
@student_required
def student_dashboard(request):
    """
    Student dashboard - only accessible by student users.
    Shows only the logged-in student's outpass records.
    """
    records = OutPass.objects.filter(student=request.user).order_by('-time_out')
    
    context = {
        'records': records,
        'user': request.user,
    }
    return render(request, 'student_dashboard.html', context)


# ================================
# CREATE OUTPASS
# ================================

@login_required
@student_required
def create_outpass(request):
    """
    Create outpass - only accessible by student users.
    Admins cannot create outpasses (they manage them).
    """
    if request.method == 'POST':
        purpose = request.POST.get('purpose')
        image = request.FILES.get('image')

        if not purpose:
            messages.error(request, "Please provide a purpose for the outpass.")
            return render(request, 'create_outpass.html')

        if not image:
            messages.error(request, "Please upload an image.")
            return render(request, 'create_outpass.html')

        OutPass.objects.create(
            student=request.user,
            purpose=purpose,
            image=image,
            status='OUT'
        )

        messages.success(request, "Outpass Created Successfully")
        return redirect('student_dashboard')

    return render(request, 'create_outpass.html')


# ================================
# MARK STUDENT IN
# ================================

@login_required
@admin_required
def mark_in(request, id):
    """
    Mark student as 'IN' - only accessible by admin users.
    Students cannot mark themselves as IN (admin must approve).
    """
    record = get_object_or_404(OutPass, id=id)
    
    # Only admin can mark IN
    record.status = 'IN'
    record.time_in = timezone.now()
    record.save()
    messages.success(request, f"Marked {record.student.username} as IN Successfully")

    return redirect('admin_dashboard')


# ================================
# APPROVE OUTPASS (Optional - for admin)
# ================================

@login_required
@admin_required
def approve_outpass(request, id):
    """
    Approve an outpass request - only accessible by admin.
    """
    record = get_object_or_404(OutPass, id=id)
    record.status = 'OUT'  # Approve and set to OUT
    record.save()
    messages.success(request, f"Outpass approved for {record.student.username}")
    
    return redirect('admin_dashboard')

