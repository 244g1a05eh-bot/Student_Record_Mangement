from decimal import Decimal

from django.contrib import messages
from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from students.forms import StudentForm
from students.models import Student


SUBJECTS = (
    ('Python', 'python_marks'),
    ('Java', 'java_marks'),
    ('DBMS', 'dbms_marks'),
    ('Computer Networks', 'computer_networks_marks'),
    ('Operating Systems', 'operating_systems_marks'),
)


def dashboard(request):
    students = Student.objects.all()
    complete_students = list(
        students.filter(**{
            f'{field_name}__isnull': False
            for _, field_name in SUBJECTS
        })
    )
    complete_students.sort(
        key=lambda student: (
            -student.percentage,
            student.student_name.casefold(),
            student.roll_number.casefold(),
        )
    )

    total_students = students.count()
    complete_student_count = len(complete_students)
    if complete_students:
        average_percentage = (
            sum(
                (student.percentage for student in complete_students),
                Decimal('0.00'),
            )
            / Decimal(complete_student_count)
        ).quantize(Decimal('0.01'))
        average_percentage_display = f'{average_percentage:.2f}%'
    else:
        average_percentage = None
        average_percentage_display = 'Not available'

    subject_averages = Student.objects.aggregate(**{
        f'average_{field_name}': Avg(field_name)
        for _, field_name in SUBJECTS
    })
    subject_chart_data = [
        {
            'label': label,
            'value': (
                float(subject_averages[f'average_{field_name}'])
                if subject_averages[f'average_{field_name}'] is not None
                else None
            ),
        }
        for label, field_name in SUBJECTS
    ]

    department_stats = list(
        students.order_by()
        .values('department')
        .annotate(total=Count('pk'))
        .order_by('department')
    )
    recent_students = students.order_by('-pk')[:5]
    department_chart_data = [
        {
            'label': department['department'] or 'Unspecified',
            'value': department['total'],
        }
        for department in department_stats
    ]

    top_performers = complete_students[:5]
    top_performer_detail = (
        f'{top_performers[0].percentage:.2f}% average'
        if top_performers
        else 'No completed subject records'
    )
    return render(
        request,
        'students/dashboard.html',
        {
            'total_students': total_students,
            'average_percentage': average_percentage,
            'average_percentage_display': average_percentage_display,
            'complete_student_count': complete_student_count,
            'department_count': len(department_stats),
            'top_performer': top_performers[0] if top_performers else None,
            'top_performer_detail': top_performer_detail,
            'top_performers': top_performers,
            'recent_students': recent_students,
            'subject_chart_data': subject_chart_data,
            'has_subject_data': any(
                item['value'] is not None for item in subject_chart_data
            ),
            'department_chart_data': department_chart_data,
            'department_stats': department_stats,
        },
    )


def student_list(request):
    query = request.GET.get('q', '').strip()
    all_students = Student.objects.all()
    students = all_students

    if query:
        students = students.filter(
            Q(student_name__icontains=query)
            | Q(roll_number__icontains=query)
        )

    complete_student_count = all_students.filter(**{
        f'{field_name}__isnull': False
        for _, field_name in SUBJECTS
    }).count()
    department_count = (
        all_students.order_by()
        .values('department')
        .distinct()
        .count()
    )

    return render(
        request,
        'student_list.html',
        {
            'students': students,
            'total_students': all_students.count(),
            'complete_student_count': complete_student_count,
            'department_count': department_count,
            'query': query,
        },
    )


def add_student(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Student added successfully.')
            return redirect('students:student_list')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = StudentForm()

    return render(
        request,
        'students/student_form.html',
        {'form': form, 'page_title': 'Add Student'},
    )


def edit_student(request, student_id):
    student = get_object_or_404(Student, pk=student_id)
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, 'Student updated successfully.')
            return redirect('students:student_list')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = StudentForm(instance=student)

    return render(
        request,
        'students/student_form.html',
        {'form': form, 'student': student, 'page_title': 'Edit Student'},
    )


def student_profile(request, student_id):
    student = get_object_or_404(Student, pk=student_id)
    return render(
        request,
        'students/student_profile.html',
        {'student': student},
    )


@require_POST
def delete_student(request, student_id):
    student = get_object_or_404(Student, pk=student_id)
    student.delete()
    messages.success(request, 'Student deleted successfully.')
    return redirect('students:student_list')
