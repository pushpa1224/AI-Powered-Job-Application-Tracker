from django.contrib import admin

from .models import Interview, JobApplication, Tag


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ['position', 'company_name', 'user', 'status', 'application_date', 'deadline']
    list_filter = ['status', 'location']
    search_fields = ['position', 'company_name', 'location']


@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = ['application', 'interview_type', 'interview_date']
    list_filter = ['interview_type']


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    search_fields = ['name']
