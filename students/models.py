from decimal import Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q


class Student(models.Model):
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    ]

    roll_number = models.CharField(max_length=20, unique=True)
    student_name = models.CharField(max_length=100)
    age = models.PositiveIntegerField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    department = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    legacy_marks = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    python_marks = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    java_marks = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    dbms_marks = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    computer_networks_marks = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    operating_systems_marks = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(python_marks__isnull=True)
                | Q(python_marks__gte=0, python_marks__lte=100),
                name='student_python_marks_range',
            ),
            models.CheckConstraint(
                condition=Q(java_marks__isnull=True)
                | Q(java_marks__gte=0, java_marks__lte=100),
                name='student_java_marks_range',
            ),
            models.CheckConstraint(
                condition=Q(dbms_marks__isnull=True)
                | Q(dbms_marks__gte=0, dbms_marks__lte=100),
                name='student_dbms_marks_range',
            ),
            models.CheckConstraint(
                condition=Q(computer_networks_marks__isnull=True)
                | Q(computer_networks_marks__gte=0, computer_networks_marks__lte=100),
                name='student_computer_networks_range',
            ),
            models.CheckConstraint(
                condition=Q(operating_systems_marks__isnull=True)
                | Q(operating_systems_marks__gte=0, operating_systems_marks__lte=100),
                name='student_operating_systems_range',
            ),
        ]

    def __str__(self):
        return f'{self.roll_number} - {self.student_name}'

    @property
    def total_marks(self):
        subject_marks = (
            self.python_marks,
            self.java_marks,
            self.dbms_marks,
            self.computer_networks_marks,
            self.operating_systems_marks,
        )
        if any(mark is None for mark in subject_marks):
            return None
        return sum(subject_marks, Decimal('0.00'))

    @property
    def percentage(self):
        total = self.total_marks
        if total is None:
            return None
        return total / Decimal('5')
