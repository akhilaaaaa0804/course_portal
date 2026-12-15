from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from .forms import RegisterForm
from .models import UserProfile


def portal_home_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'accounts/portal_home.html')


def register_view(request):
    default_role = request.GET.get('role', 'STUDENT').upper()
    if default_role not in ('ADMIN', 'STUDENT'):
        default_role = 'STUDENT'

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            role = form.cleaned_data['role']
            if role == 'ADMIN':
                user.is_staff = True
            user.save()
            UserProfile.objects.create(
                user=user,
                role=role,
                department=form.cleaned_data['department']
            )
            messages.success(request, f"{role.title()} account created! Please log in.")
            return redirect('admin_login' if role == 'ADMIN' else 'student_login')
    else:
        form = RegisterForm(initial={'role': default_role})
    return render(request, 'accounts/register.html', {'form': form, 'default_role': default_role})


def _role_login(request, expected_role):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            profile, _ = UserProfile.objects.get_or_create(
                user=user,
                defaults={'role': 'ADMIN' if (user.is_staff or user.is_superuser) else 'STUDENT'}
            )
            actual_role = 'ADMIN' if (profile.role == 'ADMIN' or user.is_superuser) else 'STUDENT'
            if actual_role != expected_role:
                messages.error(
                    request,
                    f"Access mismatch: '{user.username}' is registered as {actual_role}. Please use the {actual_role.title()} Login."
                )
                return render(request, 'accounts/login.html', {'portal_role': expected_role})

            login(request, user)
            messages.success(request, f"Welcome back, {user.username} ({actual_role})!")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password.")

    return render(request, 'accounts/login.html', {'portal_role': expected_role})


def student_login_view(request):
    return _role_login(request, 'STUDENT')


def admin_login_view(request):
    return _role_login(request, 'ADMIN')


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('portal_home')


def access_denied_view(request):
    return render(request, 'accounts/access_denied.html', status=403)