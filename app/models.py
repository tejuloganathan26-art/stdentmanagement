from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator

class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student')
    name = models.CharField(max_length=255) # Fixed: changed from max_name=100
    email = models.EmailField(unique=True)
    mobile = models.CharField(max_length=10)
    dob = models.DateField()
    gender = models.CharField(max_length=50)
    address = models.TextField()
    profile_pic = models.ImageField(upload_to='profile_pics/', null=True, blank=True)

    def __str__(self):
        return self.name

    @property
    def calculate_gpa(self):
        marks_list = Marks.objects.filter(student=self)
        if not marks_list.exists():
            return 0.0
        
        grade_points_map = {'O': 10, 'A+': 9, 'A': 8, 'B+': 7, 'B': 6, 'C': 5, 'F': 0}
        total_weighted_points = 0
        total_credits = 0
        
        for m in marks_list:
            credits = m.course.credits
            gp = grade_points_map.get(m.grade, 0)
            total_weighted_points += (credits * gp)
            total_credits += credits
            
        return round(total_weighted_points / total_credits, 2) if total_credits > 0 else 0.0

class Course(models.Model):
    course_name = models.CharField(max_length=255, unique=True)
    course_code = models.CharField(max_length=20, unique=True)
    credits = models.PositiveIntegerField()
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.course_name} ({self.course_code})"

class Marks(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='marks')
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    internal_marks = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(30)])
    external_marks = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(70)])
    total_marks = models.IntegerField(editable=False)
    grade = models.CharField(max_length=2, editable=False)

    class Meta:
        unique_together = ('student', 'course')

    def save(self, *args, **kwargs):
        self.total_marks = self.internal_marks + self.external_marks
        if self.total_marks >= 90:
            self.grade = 'O'
        elif self.total_marks >= 80:
            self.grade = 'A+'
        elif self.total_marks >= 70:
            self.grade = 'A'
        elif self.total_marks >= 60:
            self.grade = 'B+'
        elif self.total_marks >= 50:
            self.grade = 'B'
        elif self.total_marks >= 40:
            self.grade = 'C'
        else:
            self.grade = 'F'
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.student.name} - {self.course.course_name}: {self.grade}"