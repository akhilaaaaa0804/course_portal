from django.db import models
from django.contrib.auth.models import User


class Course(models.Model):
    CATEGORY_CHOICES = [
        ('Programming', 'Programming'),
        ('Data Science', 'Data Science'),
        ('Web Development', 'Web Development'),
        ('Database Systems', 'Database Systems'),
    ]
    code = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=150)
    instructor = models.CharField(max_length=100)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='Data Science')
    credits = models.PositiveIntegerField(default=3)
    seat_limit = models.PositiveIntegerField(default=40)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def enrolled_count(self):
        return self.registrations.filter(status='ENROLLED').count()

    def available_seats(self):
        return max(self.seat_limit - self.enrolled_count(), 0)

    def __str__(self):
        return f"{self.code} - {self.title}"


class Enrollment(models.Model):
    STATUS_CHOICES = [
        ('ENROLLED', 'Enrolled'),
        ('DROPPED', 'Dropped'),
    ]
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='registrations')
    registered_on = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='ENROLLED')

    class Meta:
        unique_together = ('student', 'course')

    def __str__(self):
        return f"{self.student.username} -> {self.course.code} ({self.status})"