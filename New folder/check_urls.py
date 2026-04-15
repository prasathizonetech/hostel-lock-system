import os
import sys
import django

# Add the project directory to the path
sys.path.insert(0, 'd:/hostel lock system izone/New folder/backend/hostel_project')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hostel_project.settings')
django.setup()

from django.urls import get_resolver

resolver = get_resolver()
urlpatterns = resolver.url_patterns

print("URL Patterns:")
for pattern in urlpatterns:
    print(f"  {pattern}")

