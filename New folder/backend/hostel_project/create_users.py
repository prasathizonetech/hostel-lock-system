import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hostel_project.settings')
django.setup()

from django.contrib.auth.models import User
from outpass.models import StudentProfile

# Create test student
if not User.objects.filter(username='student').exists():
    user = User.objects.create_user(username='student', password='student123', email='student@hostel.com')
    StudentProfile.objects.create(user=user, reg_no='STU001', department='Computer Science', role='student')
    print('Student user created: username=student, password=student123')
else:
    print('Student user already exists')

# Create test admin
if not User.objects.filter(username='admin').exists():
    user = User.objects.create_user(username='admin', password='admin123', email='admin@hostel.com')
    user.is_staff = True
    user.save()
    StudentProfile.objects.create(user=user, reg_no='ADM001', department='Administration', role='admin')
    print('Admin user created: username=admin, password=admin123')
else:
    print('Admin user already exists')

print('\nLogin credentials:')
print('Student: username=student, password=student123')
print('Admin:   username=admin, password=admin123')

