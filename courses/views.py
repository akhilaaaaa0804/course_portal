from functools import wraps
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from accounts.models import UserProfile
from .models import Course, Enrollment
from .forms import CourseForm


def ensure_sample_courses():
    if Course.objects.count() == 0:
        sample_courses = [
            {
                'code': 'CS101',
                'title': 'Python & Data Structures',
                'instructor': 'Dr. R. Nair',
                'category': 'Programming',
                'credits': 4,
                'seat_limit': 40,
                'description': 'Core Python programming, lists, dictionaries, trees, and recursion.',
            },
            {
                'code': 'DS201',
                'title': 'Exploratory Data Analysis',
                'instructor': 'Prof. S. Menon',
                'category': 'Data Science',
                'credits': 3,
                'seat_limit': 35,
                'description': 'Data cleaning, visualization, and statistical summaries.',
            },
            {
                'code': 'WD105',
                'title': 'Full Stack Web with Django',
                'instructor': 'Dr. A. Verma',
                'category': 'Web Development',
                'credits': 4,
                'seat_limit': 30,
                'description': 'MVT architecture, models, forms, authentication, and templates.',
            },
            {
                'code': 'DB202',
                'title': 'Relational Database Systems',
                'instructor': 'Prof. K. Iyer',
                'category': 'Database Systems',
                'credits': 3,
                'seat_limit': 45,
                'description': 'ER modeling, normalization (1NF–3NF/BCNF), and SQL queries.',
            },
        ]
        for item in sample_courses:
            Course.objects.get_or_create(code=item['code'], defaults=item)


def is_admin_user(user):
    if not user.is_authenticated:
        return False
    profile, _ = UserProfile.objects.get_or_create(
        user=user,
        defaults={'role': 'ADMIN' if user.is_staff else 'STUDENT'}
    )
    return profile.role == 'ADMIN' or user.is_superuser


def admin_required(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not is_admin_user(request.user):
            return redirect('access_denied')
        return view_func(request, *args, **kwargs)
    return _wrapped


@login_required
def dashboard_view(request):
    ensure_sample_courses()
    admin_flag = is_admin_user(request.user)
    total_courses = Course.objects.count()
    total_enrollments = Enrollment.objects.filter(status='ENROLLED').count()
    my_enrollments = Enrollment.objects.filter(student=request.user, status='ENROLLED').select_related('course')
    recent_courses = Course.objects.order_by('-created_at')[:5]

    context = {
        'is_admin': admin_flag,
        'total_courses': total_courses,
        'total_enrollments': total_enrollments,
        'my_enrollments': my_enrollments,
        'recent_courses': recent_courses,
    }
    return render(request, 'courses/dashboard.html', context)


@login_required
def course_list_view(request):
    ensure_sample_courses()
    category = request.GET.get('category', '').strip()

    courses = Course.objects.all().order_by('code')
    if category:
        courses = courses.filter(category=category)

    enrolled_ids = set(
        Enrollment.objects.filter(student=request.user, status='ENROLLED').values_list('course_id', flat=True)
    )

    context = {
        'courses': courses,
        'selected_category': category,
        'categories': Course.CATEGORY_CHOICES,
        'enrolled_ids': enrolled_ids,
        'is_admin': is_admin_user(request.user),
    }
    return render(request, 'courses/course_list.html', context)


@admin_required
def course_create_view(request):
    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Course created successfully.")
            return redirect('course_list')
    else:
        form = CourseForm()
    return render(request, 'courses/course_form.html', {'form': form, 'action': 'Add New Course'})


@admin_required
def course_update_view(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == 'POST':
        form = CourseForm(request.POST, instance=course)
        if form.is_valid():
            form.save()
            messages.success(request, "Course updated successfully.")
            return redirect('course_list')
    else:
        form = CourseForm(instance=course)
    return render(request, 'courses/course_form.html', {'form': form, 'action': f'Edit Course: {course.code}'})


@admin_required
def course_delete_view(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == 'POST':
        course.delete()
        messages.success(request, "Course deleted.")
        return redirect('course_list')
    return render(request, 'courses/course_confirm_delete.html', {'course': course})


@login_required
def enroll_course_view(request, pk):
    if is_admin_user(request.user):
        messages.error(request, "Admins manage courses; switch to a Student account to enroll.")
        return redirect('course_list')

    course = get_object_or_404(Course, pk=pk)
    if course.available_seats() <= 0:
        messages.error(request, f"No seats available for {course.code}.")
        return redirect('course_list')

    enrollment, created = Enrollment.objects.get_or_create(
        student=request.user,
        course=course,
        defaults={'status': 'ENROLLED'}
    )
    if not created:
        if enrollment.status == 'ENROLLED':
            messages.info(request, f"You are already registered in {course.code}.")
        else:
            enrollment.status = 'ENROLLED'
            enrollment.save()
            messages.success(request, f"Re-enrolled in {course.code}!")
    else:
        messages.success(request, f"Successfully registered for {course.code}!")
    return redirect('my_registrations')


@login_required
def drop_course_view(request, pk):
    enrollment = get_object_or_404(Enrollment, pk=pk, student=request.user)
    enrollment.status = 'DROPPED'
    enrollment.save()
    messages.warning(request, f"Dropped course {enrollment.course.code}.")
    return redirect('my_registrations')


@login_required
def my_registrations_view(request):
    if is_admin_user(request.user):
        enrollments = Enrollment.objects.select_related('student', 'course').order_by('-registered_on')
    else:
        enrollments = Enrollment.objects.filter(student=request.user).select_related('course').order_by('-registered_on')

    return render(request, 'courses/my_registrations.html', {
        'enrollments': enrollments,
        'is_admin': is_admin_user(request.user),
    })