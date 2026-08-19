from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import JobApplicationForm, SignUpForm
from .models import JobApplication, Tag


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
    applications = JobApplication.objects.filter(user=request.user)

    query = request.GET.get('q', '').strip()
    status = request.GET.get('status', '').strip()
    location = request.GET.get('location', '').strip()
    tag = request.GET.get('tag', '').strip()

    if query:
        applications = applications.filter(
            Q(position__icontains=query) | Q(company_name__icontains=query)
        )
    if status:
        applications = applications.filter(status=status)
    if location:
        applications = applications.filter(location__icontains=location)
    if tag:
        applications = applications.filter(tags__name=tag)

    applications = applications.distinct().order_by('-created_at')

    context = {
        'applications': applications,
        'query': query,
        'selected_status': status,
        'location': location,
        'selected_tag': tag,
        'status_choices': JobApplication.STATUS_CHOICES,
        'all_tags': Tag.objects.filter(applications__user=request.user).distinct(),
    }
    return render(request, 'jobs/list.html', context)


def _save_tags(application, form):
    tag_names = form.get_tag_names()
    tags = [Tag.objects.get_or_create(name=name)[0] for name in tag_names]
    application.tags.set(tags)


@login_required
def application_create_view(request):
    if request.method == 'POST':
        form = JobApplicationForm(request.POST)
        if form.is_valid():
            application = form.save(commit=False)
            application.user = request.user
            application.save()
            _save_tags(application, form)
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
            application = form.save()
            _save_tags(application, form)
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
