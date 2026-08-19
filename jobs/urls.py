from django.urls import path
from . import views

app_name = 'jobs'

urlpatterns = [
    path('', views.application_list_view, name='list'),
    path('add/', views.application_create_view, name='create'),
    path('<int:id>/', views.application_detail_view, name='detail'),
    path('<int:id>/edit/', views.application_update_view, name='update'),
    path('<int:id>/delete/', views.application_delete_view, name='delete'),
]
