from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render

from .forms import JobApplicationForm, SignUpForm
from .models import JobApplication


def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Welcome! Your account has been created.')
            return redirect('home')
    else:
        form = SignUpForm()

    return render(request, 'registration/register.html', {'form': form})


@login_required
def home_view(request):
    applications = JobApplication.objects.filter(user=request.user)

    total_applications = applications.count()
    status_counts = applications.values('status').annotate(count=Count('status'))

    stats = {
        'Applied': 0,
        'Interview': 0,
        'Offer': 0,
        'Accepted': 0,
        'Rejected': 0,
    }

    for item in status_counts:
        stats[item['status']] = item['count']

    context = {
        'total_applications': total_applications,
        'stats': stats,
    }
    return render(request, 'home.html', context)


@login_required
def application_list_view(request):
    applications = JobApplication.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'jobs/list.html', {'applications': applications})


@login_required
def application_create_view(request):
    if request.method == 'POST':
        form = JobApplicationForm(request.POST)
        if form.is_valid():
            application = form.save(commit=False)
            application.user = request.user
            application.save()
            messages.success(request, 'Job application added successfully!')
            return redirect('jobs:list')
    else:
        form = JobApplicationForm()

    return render(request, 'jobs/create.html', {'form': form})


@login_required
def application_update_view(request, id):
    application = get_object_or_404(JobApplication, id=id, user=request.user)
    if request.method == 'POST':
        form = JobApplicationForm(request.POST, instance=application)
        if form.is_valid():
            form.save()
            messages.success(request, 'Job application updated successfully!')
            return redirect('jobs:list')
    else:
        form = JobApplicationForm(instance=application)

    return render(request, 'jobs/update.html', {'form': form, 'application': application})


@login_required
def application_delete_view(request, id):
    application = get_object_or_404(JobApplication, id=id, user=request.user)
    if request.method == 'POST':
        application.delete()
        messages.success(request, 'Job application deleted successfully!')
        return redirect('jobs:list')

    return render(request, 'jobs/delete.html', {'application': application})


@login_required
def application_detail_view(request, id):
    application = get_object_or_404(JobApplication, id=id, user=request.user)
    return render(request, 'jobs/detail.html', {'application': application})
