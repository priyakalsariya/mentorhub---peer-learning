from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

# Create your models here.
class Profile(models.Model):
    ROLE_CHOICES = (
        ('mentor', 'Mentor'),
        ('mentee', 'Mentee'),
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)

    # Common
    bio = models.TextField(blank=True, null=True)

    # Mentor-specific
    skills = models.CharField(max_length=200, blank=True, null=True)
    experience = models.CharField(max_length=200, blank=True, null=True)

    # Mentee-specific
    education = models.CharField(max_length=200, blank=True, null=True)
    interest = models.CharField(max_length=200, blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} ({self.role})"

    
class Session(models.Model):
    mentor = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="mentor_sessions")
    mentee = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="mentee_sessions")
    date = models.DateTimeField()
    status = models.CharField(
        max_length=20,
        choices=[("pending", "Pending"), ("approved", "Approved"), ("completed", "Completed")],
        default="pending"
    )

    def __str__(self):
        return f"{self.topic} - {self.mentor.username} → {self.mentee.username}"

class SessionRequest(models.Model):
    mentee = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='sent_requests')
    mentor = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='received_requests')
    status = models.CharField(
        max_length=10,
        choices=[('pending', 'Pending'), ('approved', 'Approved'), ('rejected', 'Rejected')],
        default='pending'
    )
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.mentee.user.username} → {self.mentor.user.username} ({self.status})"
    
class Material(models.Model):
    mentor = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    file = models.FileField(upload_to="materials/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    
class Availability(models.Model):
    mentor = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="availabilities")
    day_of_week = models.CharField(max_length=20)
    start_time = models.TimeField()
    end_time = models.TimeField()

    def __str__(self):
        return f"{self.day_of_week}: {self.start_time} - {self.end_time}"
    

    
