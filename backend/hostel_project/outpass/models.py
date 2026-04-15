from django.db import models
from django.contrib.auth.models import User


class StudentProfile(models.Model):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('student', 'Student'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    reg_no = models.CharField(max_length=20, blank=True, null=True)
    department = models.CharField(max_length=100, blank=True, null=True)
    year = models.IntegerField(null=True, blank=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')
    
    def __str__(self):
        return f"{self.user.username} - {self.role}"
    
    def is_admin(self):
        """Check if user is admin based on role or is_staff"""
        return self.role == 'admin' or self.user.is_staff
    
    def is_student(self):
        """Check if user is a student"""
        return self.role == 'student'


class OutPass(models.Model):

    STATUS = (
        ('OUT', 'Outside'),
        ('IN', 'Inside'),
    )

    student = models.ForeignKey(User, on_delete=models.CASCADE)
    purpose = models.TextField()
    image = models.ImageField(upload_to='students/')
    time_out = models.DateTimeField(auto_now_add=True)
    time_in = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS, default='OUT')

    def __str__(self):
        return self.student.username