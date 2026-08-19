from django.contrib import admin

from .models import JobApplication, Tag


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ['position', 'company_name', 'user', 'status', 'application_date', 'deadline']
    list_filter = ['status', 'location']
    search_fields = ['position', 'company_name', 'location']


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    search_fields = ['name']
