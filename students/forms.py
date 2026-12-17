from django import forms

from students.models import Student


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            'roll_number',
            'student_name',
            'age',
            'gender',
            'department',
            'email',
            'phone',
            'python_marks',
            'java_marks',
            'dbms_marks',
            'computer_networks_marks',
            'operating_systems_marks',
        ]
        labels = {
            'roll_number': 'Roll Number',
            'student_name': 'Student Name',
            'age': 'Age',
            'gender': 'Gender',
            'department': 'Department',
            'email': 'Email',
            'phone': 'Phone',
            'python_marks': 'Python Marks (out of 100)',
            'java_marks': 'Java Marks (out of 100)',
            'dbms_marks': 'DBMS Marks (out of 100)',
            'computer_networks_marks': 'Computer Networks Marks (out of 100)',
            'operating_systems_marks': 'Operating Systems Marks (out of 100)',
        }
        widgets = {
            'roll_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter roll number',
            }),
            'student_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter student name',
            }),
            'age': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter age',
                'min': 0,
            }),
            'gender': forms.Select(attrs={
                'class': 'form-select',
            }),
            'department': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter department',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter email address',
            }),
            'phone': forms.TelInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter phone number',
            }),
            'python_marks': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter Python marks (0 to 100)',
                'min': 0,
                'max': 100,
                'step': '0.01',
            }),
            'java_marks': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter Java marks (0 to 100)',
                'min': 0,
                'max': 100,
                'step': '0.01',
            }),
            'dbms_marks': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter DBMS marks (0 to 100)',
                'min': 0,
                'max': 100,
                'step': '0.01',
            }),
            'computer_networks_marks': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter Computer Networks marks (0 to 100)',
                'min': 0,
                'max': 100,
                'step': '0.01',
            }),
            'operating_systems_marks': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter Operating Systems marks (0 to 100)',
                'min': 0,
                'max': 100,
                'step': '0.01',
            }),
        }
