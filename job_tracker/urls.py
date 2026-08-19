from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

from jobs.views import home_view, register_view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home_view, name='home'),
    path('accounts/register/', register_view, name='register'),
    path('accounts/login/', auth_views.LoginView.as_view(), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('jobs/', include('jobs.urls')),
]
