from django.urls import path
from . import views

urlpatterns = [
    # Authentication URLs
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),

    # Main dashboard (redirects based on role)
    path('', views.dashboard, name='dashboard'),

    # Role-based dashboards
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('student-dashboard/', views.student_dashboard, name='student_dashboard'),

    # Outpass management
    path('create/', views.create_outpass, name='create_outpass'),
    path('mark-in/<int:id>/', views.mark_in, name='mark_in'),
    path('approve/<int:id>/', views.approve_outpass, name='approve_outpass'),
]
