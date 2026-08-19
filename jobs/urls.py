from django.urls import path

from . import views

app_name = 'jobs'

urlpatterns = [
    path('', views.application_list_view, name='list'),
    path('add/', views.application_create_view, name='create'),
    path('<int:id>/', views.application_detail_view, name='detail'),
    path('<int:id>/edit/', views.application_update_view, name='update'),
    path('<int:id>/delete/', views.application_delete_view, name='delete'),
    path('<int:id>/analyze/', views.analyze_job_description_view, name='analyze'),
    path('<int:application_id>/interviews/add/', views.interview_create_view, name='interview_create'),
    path(
        '<int:application_id>/interviews/<int:interview_id>/edit/',
        views.interview_update_view,
        name='interview_update',
    ),
    path(
        '<int:application_id>/interviews/<int:interview_id>/delete/',
        views.interview_delete_view,
        name='interview_delete',
    ),
]
