from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from . import ai
from .forms import InterviewForm, JobApplicationForm, SignUpForm
from .models import Interview, JobApplication, Tag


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

    stats = {choice: 0 for choice, _ in JobApplication.STATUS_CHOICES}
    for item in status_counts:
        stats[item['status']] = item['count']

    recent_applications = applications.order_by('-created_at')[:5]

    now = timezone.now()
    upcoming_interviews = Interview.objects.filter(
        application__user=request.user,
        interview_date__gte=now,
        interview_date__lte=now + timezone.timedelta(days=7),
    ).select_related('application').order_by('interview_date')

    context = {
        'total_applications': total_applications,
        'stats': stats,
        'recent_applications': recent_applications,
        'upcoming_interviews': upcoming_interviews,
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


@login_required
def interview_create_view(request, application_id):
    application = get_object_or_404(JobApplication, id=application_id, user=request.user)
    if request.method == 'POST':
        form = InterviewForm(request.POST)
        if form.is_valid():
            interview = form.save(commit=False)
            interview.application = application
            interview.save()
            messages.success(request, 'Interview added successfully!')
            return redirect('jobs:detail', id=application.id)
    else:
        form = InterviewForm()

    return render(request, 'jobs/interview_form.html', {'form': form, 'application': application})


@login_required
def interview_update_view(request, application_id, interview_id):
    application = get_object_or_404(JobApplication, id=application_id, user=request.user)
    interview = get_object_or_404(Interview, id=interview_id, application=application)
    if request.method == 'POST':
        form = InterviewForm(request.POST, instance=interview)
        if form.is_valid():
            form.save()
            messages.success(request, 'Interview updated successfully!')
            return redirect('jobs:detail', id=application.id)
    else:
        form = InterviewForm(instance=interview)

    return render(request, 'jobs/interview_form.html', {'form': form, 'application': application})


@login_required
def interview_delete_view(request, application_id, interview_id):
    application = get_object_or_404(JobApplication, id=application_id, user=request.user)
    interview = get_object_or_404(Interview, id=interview_id, application=application)
    if request.method == 'POST':
        interview.delete()
        messages.success(request, 'Interview deleted successfully!')
        return redirect('jobs:detail', id=application.id)

    return render(request, 'jobs/interview_confirm_delete.html', {'interview': interview, 'application': application})


@login_required
def analyze_job_description_view(request, id):
    application = get_object_or_404(JobApplication, id=id, user=request.user)
    if request.method == 'POST':
        if not application.job_description.strip():
            messages.error(request, 'Add a job description before running the AI analysis.')
        else:
            result = ai.analyze_job_description(application.job_description)
            if 'error' in result:
                messages.error(request, result['error'])
            else:
                application.ai_analysis = result
                application.save(update_fields=['ai_analysis', 'updated_at'])
                messages.success(request, 'AI analysis complete.')

    return redirect('jobs:detail', id=application.id)
