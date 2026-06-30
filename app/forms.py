# app/forms.py
from django import forms
from django.contrib.auth.models import User
from .models import Student, Course, Marks

class RegistrationForm(forms.ModelForm):
    username = forms.CharField(max_length=150, required=True)
    password = forms.CharField(widget=forms.PasswordInput(), required=True)
    email = forms.EmailField(required=True)

    class Meta:
        model = Student
        fields = ['name', 'mobile', 'dob', 'gender', 'address', 'profile_pic']

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Username must be unique.") # [cite: 184]
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists() or Student.objects.filter(email=email).exists():
            raise forms.ValidationError("Email must be unique.") # [cite: 185, 196]
        return email

    def clean_mobile(self):
        mobile = self.cleaned_data.get('mobile')
        if len(mobile) != 10 or not mobile.isdigit():
            raise forms.ValidationError("Mobile Number must be exactly 10 digits.") # [cite: 197]
        return mobile

class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = '__all__'

class MarksForm(forms.ModelForm):
    class Meta:
        model = Marks
        fields = ['student', 'course', 'internal_marks', 'external_marks']

    def clean_internal_marks(self):
        marks = self.cleaned_data.get('internal_marks')
        if marks < 0 or marks > 30: raise forms.ValidationError("Internal marks must be 0-30.") # [cite: 233]
        return marks

    def clean_external_marks(self):
        marks = self.cleaned_data.get('external_marks')
        if marks < 0 or marks > 70: raise forms.ValidationError("External marks must be 0-70.") # [cite: 234]
        return marks