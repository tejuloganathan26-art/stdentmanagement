# app/views.py
import csv
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.db.models import Q
from .models import Student, Course, Marks
from .forms import RegistrationForm, CourseForm, MarksForm

# ==================== MODULE 1: AUTHENTICATION [cite: 177] ====================
def register_view(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST, request.FILES)
        if form.is_valid():  # Keep this line clean and simple
            cleaned = form.cleaned_data
            user = User.objects.create_user(
                username=cleaned['username'], 
                email=cleaned['email'], 
                password=cleaned['password']
            )
            student = form.save(commit=False)
            student.user = user
            student.email = cleaned['email']
            student.save()
            messages.success(request, "Registration successful! Please log in.")
            return redirect('login')
    else:
        form = RegistrationForm()
    return render(request, 'register.html', {'form': form})

def home_view(request):
    return render(request, 'home.html')

def login_view(request):
    if request.method == 'POST':
        username_val = request.POST.get('username')
        password_val = request.POST.get('password')
        
        # Authenticate the credentials against the database
        user = authenticate(request, username=username_val, password=password_val)
        
        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            
            # Redirect based on whether they are an Admin or a Student
            if user.is_superuser:
                return redirect('/admin/')  # Redirects Admin to Django Admin Panel
            else:
                return redirect('dashboard')  # Redirects Student to their dashboard
        else:
            # If authentication fails, show error message
            messages.error(request, "Invalid username or password. Please try again.")
            return redirect('login')
            
    return render(request, 'login.html')

def logout_view(request):
    logout(request) # [cite: 181]
    return redirect('login')

# ==================== MODULE 6: STUDENT DASHBOARD [cite: 269] ====================
@login_required
def dashboard_view(request):
    # Determine context if viewer is administrator or standard student
    try:
        student = request.user.student
        marks = Marks.objects.filter(student=student)
        total_courses = marks.count() # [cite: 271]
        total_marks = sum(m.total_marks for m in marks) # [cite: 272]
        gpa = student.calculate_gpa # [cite: 273]
        
        context = {
            'is_admin': False, 'student': student, 'marks': marks,
            'total_courses': total_courses, 'total_marks': total_marks, 'gpa': gpa # [cite: 270-275]
        }
    except AttributeError:
        # User is an Admin staff member
        context = {
            'is_admin': True,
            'total_students': Student.objects.count(),
            'total_courses': Course.objects.count()
        }
    if not request.user.is_authenticated:
        return redirect('login')
    return render(request, 'dashboard.html', context)

# ==================== MODULE 2: STUDENT MANAGEMENT (CRUD) [cite: 187] ====================
@login_required
def student_list(request):
    
    query = request.GET.get('search', '') # [cite: 209, 288]
    course_filter = request.GET.get('course', '') # [cite: 293]
    
    students = Student.objects.all()
    if query:
        students = students.filter(Q(name__icontains=query) | Q(email__icontains=query)) # [cite: 289-290]
    if course_filter:
        students = students.filter(marks__course_id=course_filter).distinct() # [cite: 293]
        
    # Bonus Feature: Pagination [cite: 297]
    paginator = Paginator(students, 5) # Show 5 records per page [cite: 299]
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    courses = Course.objects.all()
    return render(request, 'student_list.html', {'page_obj': page_obj, 'courses': courses, 'query': query})

@login_required
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if student.user: student.user.delete()
    student.delete() # [cite: 208]
    return redirect('student_list')

# ==================== MODULE 3: COURSE MANAGEMENT (CRUD) [cite: 210] ====================
@login_required
def course_list(request):
    courses = Course.objects.all()
    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            form.save() # [cite: 221]
            return redirect('course_list')
    else:
        form = CourseForm()
    return render(request, 'course_list.html', {'courses': courses, 'form': form})

# ==================== MODULE 4: MARKS MANAGEMENT (CRUD) [cite: 225] ====================
@login_required
def marks_list(request):
    marks = Marks.objects.all()
    if request.method == 'POST':
        form = MarksForm(request.POST)
        if form.is_valid():
            form.save() # [cite: 239]
            return redirect('marks_list')
    else:
        form = MarksForm()
    return render(request, 'marks_list.html', {'marks': marks, 'form': form})

# ==================== BONUS FEATURE: EXPORT DATA TO CSV [cite: 302] ====================
@login_required
def export_students_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="students_performance.csv"' # 
    
    writer = csv.writer(response)
    writer.writerow(['Full Name', 'Email', 'Mobile', 'GPA'])
    
    for s in Student.objects.all():
        writer.writerow([s.name, s.email, s.mobile, s.calculate_gpa])
        
    return response