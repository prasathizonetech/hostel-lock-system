from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from .models import StudentProfile, OutPass
from .decorators import admin_required, student_required


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)

            # Redirect based on role
            if hasattr(user, 'profile'):
                if user.profile.role == 'admin':
                    return redirect('admin_dashboard')
                else:
                    return redirect('student_dashboard')
            elif user.is_staff:
                return redirect('admin_dashboard')
            else:
                return redirect('student_dashboard')

        else:
            messages.error(request, "Invalid username or password")

    return render(request, "login.html")


def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('login')


def dashboard(request):
    """Main dashboard - redirects based on user role"""
    if not request.user.is_authenticated:
        return redirect('login')
    
    if hasattr(request.user, 'profile'):
        if request.user.profile.role == 'admin':
            return redirect('admin_dashboard')
        else:
            return redirect('student_dashboard')
    elif request.user.is_staff:
        return redirect('admin_dashboard')
    else:
        return redirect('student_dashboard')


@login_required
@admin_required
def admin_dashboard(request):
    """Admin dashboard showing all outpass requests"""
    records = OutPass.objects.all().order_by('-time_out')
    # FIXED: status='IN' means student is inside (returned), 'OUT' means outside
    total_inside = records.filter(status='IN').count()
    total_outside = records.filter(status='OUT').count()
    
    context = {
        'records': records,
        'total_inside': total_inside,
        'total_outside': total_outside,
    }
    return render(request, "admin_dashboard.html", context)


@login_required
@student_required
def student_dashboard(request):
    """Student dashboard showing their outpass requests"""
    records = OutPass.objects.filter(student=request.user).order_by('-time_out')
    total_requests = records.count()
    approved_count = records.filter(status='IN').count()
    pending_count = records.filter(status='OUT').count()
    
    context = {
        'records': records,
        'total_requests': total_requests,
        'approved_count': approved_count,
        'pending_count': pending_count,
    }
    return render(request, "student_dashboard.html", context)


@login_required
@student_required
def create_outpass(request):
    """Create a new outpass request"""
    if request.method == "POST":
        purpose = request.POST.get("purpose")
        
        # Handle image upload
        image = request.FILES.get('image')
        
        if not image:
            messages.error(request, "Please upload an image")
            return render(request, "create_outpass.html")
        
        # Create the outpass record
        outpass = OutPass.objects.create(
            student=request.user,
            purpose=purpose,
            image=image,
            status='OUT'
        )
        
        messages.success(request, "Outpass request created successfully!")
        return redirect('student_dashboard')
    
    return render(request, "create_outpass.html")


@login_required
@admin_required
def mark_in(request, id):
    """Mark student as returned (IN)"""
    outpass = get_object_or_404(OutPass, id=id)
    outpass.status = 'IN'
    outpass.save()
    messages.success(request, f"Student {outpass.student.username} marked as IN")
    return redirect('admin_dashboard')


@login_required
@admin_required
def approve_outpass(request, id):
    """Approve an outpass request"""
    outpass = get_object_or_404(OutPass, id=id)
    outpass.status = 'IN'
    outpass.save()
    messages.success(request, f"Outpass {outpass.student.username} approved")
    return redirect('admin_dashboard')


def register_view(request):
    """Registration view for creating admin/student users"""
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")
        role = request.POST.get("role")
        reg_no = request.POST.get("reg_no")
        department = request.POST.get("department")
        
        # Validation
        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return render(request, "register.html")
        
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return render(request, "register.html")
        
        # Create user
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )
        
        # Set admin status based on role
        if role == 'admin':
            user.is_staff = True
            user.save()
        
        # Create student profile
        StudentProfile.objects.create(
            user=user,
            reg_no=reg_no,
            department=department,
            role=role
        )
        
        messages.success(request, f"User created successfully as {role}!")
        return redirect('login')
    
    return render(request, "register.html")
