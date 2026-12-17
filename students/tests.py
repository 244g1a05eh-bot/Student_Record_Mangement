from decimal import Decimal

from django.db import IntegrityError, connection, transaction
from django.db.migrations.executor import MigrationExecutor
from django.test import TestCase, TransactionTestCase
from django.urls import reverse

from students.forms import StudentForm
from students.models import Student


SUBJECT_FIELDS = (
    'python_marks',
    'java_marks',
    'dbms_marks',
    'computer_networks_marks',
    'operating_systems_marks',
)


def valid_student_data():
    return {
        'roll_number': 'STU-001',
        'student_name': 'Test Student',
        'age': '20',
        'gender': 'Other',
        'department': 'Computer Science',
        'email': 'student@example.com',
        'phone': '1234567890',
        'python_marks': '50.00',
        'java_marks': '50.00',
        'dbms_marks': '50.00',
        'computer_networks_marks': '50.00',
        'operating_systems_marks': '50.00',
    }


class DashboardAnalyticsTests(TestCase):
    def test_dashboard_uses_database_records_for_summary_and_charts(self):
        complete_student = Student.objects.create(
            roll_number='DASH-001',
            student_name='Complete Student',
            age=20,
            gender='Other',
            department='Computer Science',
            email='complete@example.com',
            phone='1234567890',
            python_marks=Decimal('100.00'),
            java_marks=Decimal('90.00'),
            dbms_marks=Decimal('80.00'),
            computer_networks_marks=Decimal('70.00'),
            operating_systems_marks=Decimal('60.00'),
        )
        Student.objects.create(
            roll_number='DASH-002',
            student_name='Incomplete Student',
            age=21,
            gender='Female',
            department='Mathematics',
            email='incomplete@example.com',
            phone='0987654321',
            python_marks=Decimal('0.00'),
        )

        response = self.client.get(reverse('students:dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_students'], 2)
        self.assertEqual(response.context['complete_student_count'], 1)
        self.assertEqual(response.context['average_percentage'], Decimal('80.00'))
        self.assertEqual(
            response.context['top_performer'].pk,
            complete_student.pk,
        )
        self.assertEqual(response.context['department_count'], 2)
        self.assertEqual(
            response.context['subject_chart_data'][0],
            {'label': 'Python', 'value': 50.0},
        )
        self.assertEqual(
            response.context['department_chart_data'],
            [
                {'label': 'Computer Science', 'value': 1},
                {'label': 'Mathematics', 'value': 1},
            ],
        )

    def test_dashboard_shows_recent_database_records_not_the_reference_poster(self):
        earlier_student = Student.objects.create(
            roll_number='RECENT-001',
            student_name='Earlier Student',
            age=20,
            gender='Other',
            department='Computer Science',
            email='earlier@example.com',
            phone='1234567890',
        )
        latest_student = Student.objects.create(
            roll_number='RECENT-002',
            student_name='Latest Student',
            age=21,
            gender='Female',
            department='Mathematics',
            email='latest@example.com',
            phone='0987654321',
        )

        response = self.client.get(reverse('students:dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            list(response.context['recent_students']),
            [latest_student, earlier_student],
        )
        self.assertContains(response, 'Recent Students')
        self.assertContains(response, 'student-hero-crop.png')
        self.assertNotContains(response, 'classic-premium-hero.png')
        self.assertContains(response, 'Latest Student')

    def test_dashboard_shows_unavailable_for_missing_performance_data(self):
        Student.objects.create(
            roll_number='DASH-003',
            student_name='Unscored Student',
            age=19,
            gender='Male',
            department='Physics',
            email='unscored@example.com',
            phone='1111111111',
        )

        response = self.client.get(reverse('students:dashboard'))

        self.assertIsNone(response.context['average_percentage'])
        self.assertIsNone(response.context['top_performer'])
        self.assertFalse(response.context['has_subject_data'])
        self.assertContains(response, 'Not available')
        self.assertContains(response, 'Subject averages will appear')


class StudentDirectoryAndProfileTests(TestCase):
    def test_directory_searches_by_name_or_roll_number(self):
        matching = Student.objects.create(
            roll_number='DIR-001',
            student_name='Ada Student',
            age=20,
            gender='Female',
            department='Computer Science',
            email='ada@example.com',
            phone='1234567890',
        )
        Student.objects.create(
            roll_number='DIR-002',
            student_name='Grace Student',
            age=21,
            gender='Female',
            department='Mathematics',
            email='grace@example.com',
            phone='0987654321',
        )

        by_name = self.client.get(reverse('students:student_list'), {'q': 'ada'})
        by_roll = self.client.get(reverse('students:student_list'), {'q': 'DIR-001'})

        self.assertEqual(list(by_name.context['students']), [matching])
        self.assertEqual(list(by_roll.context['students']), [matching])
        self.assertEqual(by_name.context['total_students'], 2)

    def test_add_and_edit_student_preserve_the_legacy_mark(self):
        legacy_student = Student.objects.create(
            roll_number='EDIT-001',
            student_name='Original Name',
            age=22,
            gender='Other',
            department='Physics',
            email='original@example.com',
            phone='1111111111',
            legacy_marks=Decimal('87.50'),
        )

        add_data = valid_student_data()
        add_response = self.client.post(reverse('students:add_student'), add_data)
        added_student = Student.objects.get(roll_number='STU-001')

        self.assertEqual(add_response.status_code, 302)
        self.assertIsNone(added_student.legacy_marks)

        edit_data = valid_student_data()
        edit_data.update({
            'roll_number': 'EDIT-001',
            'student_name': 'Updated Name',
            'python_marks': '91.00',
        })
        edit_response = self.client.post(
            reverse('students:edit_student', args=[legacy_student.pk]),
            edit_data,
        )
        legacy_student.refresh_from_db()

        self.assertEqual(edit_response.status_code, 302)
        self.assertEqual(legacy_student.student_name, 'Updated Name')
        self.assertEqual(legacy_student.python_marks, Decimal('91.00'))
        self.assertEqual(legacy_student.legacy_marks, Decimal('87.50'))

    def test_profile_displays_legacy_mark_separately_from_subject_scores(self):
        student = Student.objects.create(
            roll_number='PROFILE-001',
            student_name='Profile Student',
            age=20,
            gender='Other',
            department='Computer Science',
            email='profile@example.com',
            phone='1234567890',
            legacy_marks=Decimal('75.00'),
            python_marks=Decimal('100.00'),
            java_marks=Decimal('90.00'),
            dbms_marks=Decimal('80.00'),
            computer_networks_marks=Decimal('70.00'),
            operating_systems_marks=Decimal('60.00'),
        )

        response = self.client.get(
            reverse('students:student_profile', args=[student.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Previous mark retained')
        self.assertContains(response, '75.00 / 100')
        self.assertContains(response, '400.00 / 500')
        self.assertContains(response, '80.00%')

    def test_delete_is_post_only(self):
        student = Student.objects.create(
            roll_number='DEL-001',
            student_name='Delete Student',
            age=20,
            gender='Other',
            department='Computer Science',
            email='delete@example.com',
            phone='1234567890',
        )
        delete_url = reverse('students:delete_student', args=[student.pk])

        get_response = self.client.get(delete_url)
        self.assertEqual(get_response.status_code, 405)
        self.assertTrue(Student.objects.filter(pk=student.pk).exists())

        post_response = self.client.post(delete_url)
        self.assertEqual(post_response.status_code, 302)
        self.assertFalse(Student.objects.filter(pk=student.pk).exists())


class StudentFormTests(TestCase):
    def test_subject_fields_are_required_and_legacy_marks_is_not_in_form(self):
        form = StudentForm()

        self.assertNotIn('legacy_marks', form.fields)
        for field_name in SUBJECT_FIELDS:
            with self.subTest(field=field_name):
                self.assertTrue(form.fields[field_name].required)

    def test_subject_labels_are_clear(self):
        form = StudentForm()
        expected_labels = {
            'python_marks': 'Python Marks (out of 100)',
            'java_marks': 'Java Marks (out of 100)',
            'dbms_marks': 'DBMS Marks (out of 100)',
            'computer_networks_marks': 'Computer Networks Marks (out of 100)',
            'operating_systems_marks': 'Operating Systems Marks (out of 100)',
        }

        for field_name, label in expected_labels.items():
            with self.subTest(field=field_name):
                self.assertEqual(form.fields[field_name].label, label)

    def test_subject_fields_accept_zero_and_one_hundred(self):
        data = valid_student_data()
        for index, field_name in enumerate(SUBJECT_FIELDS):
            data[field_name] = '0.00' if index % 2 == 0 else '100.00'

        form = StudentForm(data=data)

        self.assertTrue(form.is_valid(), form.errors)

    def test_each_subject_field_rejects_marks_outside_the_range(self):
        for field_name in SUBJECT_FIELDS:
            for value in ('-0.01', '100.01'):
                data = valid_student_data()
                data[field_name] = value
                form = StudentForm(data=data)

                with self.subTest(field=field_name, value=value):
                    self.assertFalse(form.is_valid())
                    self.assertIn(field_name, form.errors)

    def test_database_constraints_reject_marks_above_one_hundred(self):
        for field_name in SUBJECT_FIELDS:
            data = {
                'roll_number': 'STU-001',
                'student_name': 'Test Student',
                'age': 20,
                'gender': 'Other',
                'department': 'Computer Science',
                'email': 'student@example.com',
                'phone': '1234567890',
                'legacy_marks': None,
                'python_marks': Decimal('50.00'),
                'java_marks': Decimal('50.00'),
                'dbms_marks': Decimal('50.00'),
                'computer_networks_marks': Decimal('50.00'),
                'operating_systems_marks': Decimal('50.00'),
            }
            data[field_name] = Decimal('100.01')

            with self.subTest(field=field_name):
                with self.assertRaises(IntegrityError):
                    with transaction.atomic():
                        Student.objects.create(**data)


class StudentMarksCalculationTests(TestCase):
    def test_total_and_percentage_are_calculated(self):
        student = Student(
            python_marks=Decimal('100.00'),
            java_marks=Decimal('80.50'),
            dbms_marks=Decimal('90.00'),
            computer_networks_marks=Decimal('75.00'),
            operating_systems_marks=Decimal('80.00'),
        )

        self.assertEqual(student.total_marks, Decimal('425.50'))
        self.assertEqual(student.percentage, Decimal('85.10'))

    def test_calculations_are_unavailable_when_any_subject_mark_is_missing(self):
        student = Student(
            python_marks=Decimal('0.00'),
            java_marks=Decimal('80.50'),
            dbms_marks=Decimal('90.00'),
            computer_networks_marks=Decimal('75.00'),
            operating_systems_marks=None,
        )

        self.assertIsNone(student.total_marks)
        self.assertIsNone(student.percentage)


class LegacyMarksMigrationTests(TransactionTestCase):
    reset_sequences = True

    def setUp(self):
        super().setUp()
        executor = MigrationExecutor(connection)
        latest_targets = executor.loader.graph.leaf_nodes()
        old_targets = [
            target for target in latest_targets if target[0] != 'students'
        ]
        old_targets.append(('students', '0001_initial'))
        executor.migrate(old_targets)

        old_apps = executor.loader.project_state(old_targets).apps
        OldStudent = old_apps.get_model('students', 'Student')
        student = OldStudent.objects.create(
            roll_number='LEGACY-001',
            student_name='Legacy Student',
            age=21,
            gender='Other',
            department='Computer Science',
            email='legacy@example.com',
            phone='1234567890',
            marks=Decimal('87.50'),
        )
        self.student_id = student.pk

        executor = MigrationExecutor(connection)
        latest_targets = executor.loader.graph.leaf_nodes()
        executor.migrate(latest_targets)
        new_apps = executor.loader.project_state(latest_targets).apps
        self.NewStudent = new_apps.get_model('students', 'Student')

    def tearDown(self):
        try:
            executor = MigrationExecutor(connection)
            executor.migrate(executor.loader.graph.leaf_nodes())
        finally:
            super().tearDown()

    def test_existing_marks_value_is_preserved_by_the_migration(self):
        student = self.NewStudent.objects.get(pk=self.student_id)

        self.assertEqual(student.legacy_marks, Decimal('87.50'))
        self.assertIsNone(student.python_marks)
        self.assertEqual(self.NewStudent.objects.count(), 1)
