from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Count
from .models import JobApplication
from .forms import JobApplicationForm

def home_view(request):
    total_applications = JobApplication.objects.count()
    status_counts = JobApplication.objects.values('status').annotate(count=Count('status'))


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

def application_list_view(request):
    applications = JobApplication.objects.all().order_by('-created_at')
    return render(request, 'jobs/list.html', {'applications': applications})

def application_create_view(request):
    if request.method == 'POST':
        form = JobApplicationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Job application added successfully!')
            return redirect('jobs:list')
    else:
        form = JobApplicationForm()

    return render(request, 'jobs/create.html', {'form': form})

def application_update_view(request, id):
    application = get_object_or_404(JobApplication, id=id)
    if request.method == 'POST':
        form = JobApplicationForm(request.POST, instance=application)
        if form.is_valid():
            form.save()
            messages.success(request, 'Job application updated successfully!')
            return redirect('jobs:list')
    else:
        form = JobApplicationForm(instance=application)

    return render(request, 'jobs/update.html', {'form': form, 'application': application})

def application_delete_view(request, id):
    application = get_object_or_404(JobApplication, id=id)
    if request.method == 'POST':
        application.delete()
        messages.success(request, 'Job application deleted successfully!')
        return redirect('jobs:list')

    return render(request, 'jobs/delete.html', {'application': application})

def application_detail_view(request, id):
    application = get_object_or_404(JobApplication, id=id)
    return render(request, 'jobs/detail.html', {'application': application})
