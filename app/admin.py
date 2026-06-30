from django.contrib import admin
from .models import Student, Course, Marks

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'mobile', 'gender')
    search_fields = ('name', 'email')

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('course_name', 'course_code', 'credits')
    search_fields = ('course_name', 'course_code')

@admin.register(Marks)
class MarksAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'internal_marks', 'external_marks', 'total_marks', 'grade')
    list_filter = ('course', 'grade')