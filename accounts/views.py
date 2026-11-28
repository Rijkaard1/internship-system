from django.contrib.auth.models import Group
from .forms import CustomUserCreationForm
from django.core.exceptions import PermissionDenied
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages


def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})


def user_logout(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')


@login_required
def dashboard(request):
    user = request.user
    group_names = set(user.groups.values_list('name', flat=True))
    context = {
        'user': user,
        'is_admin': user.is_superuser or 'Admin' in group_names,
        'is_lecturer': 'Lecturer' in group_names,
        'is_student': 'Student' in group_names,
    }
    return render(request, 'accounts/dashboard.html', context)

@login_required
def lecturer_dashboard(request):
    # Check if user belongs to 'Lecturer' group or is superuser
    if not (request.user.groups.filter(name='Lecturer').exists() or request.user.is_superuser):
        raise PermissionDenied  # Triggers 403 Forbidden Response
    return render(request, 'accounts/lecturer_dashboard.html')

@login_required
def profile(request):
    user = request.user
    groups = list(user.groups.values_list('name', flat=True))
    if user.is_superuser:
        groups.append('Superuser')
    role = ', '.join(groups) if groups else 'No role assigned'
    return render(request, 'accounts/profile.html', {'user': user, 'role': role})

def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            student_group, _ = Group.objects.get_or_create(name='Student')
            user.groups.add(student_group)
            messages.success(request, "Account created! Please log in.")
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})