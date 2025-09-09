"""
URL configuration for srstracker project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from servicerequests import views
from servicerequests import views as sr_views
from django.contrib.auth import views as auth_views
from django.shortcuts import redirect


urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Auth
    path('', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    # path('logout/', auth_views.LogoutView.as_view(template_name='registration/login.html'), name='login'),
    path('login/', auth_views.LogoutView.as_view(), name='logout'),
    path('logout/', sr_views.custom_logout, name='logout'),
    path('register/', sr_views.register, name='register'),

    # Service Requests
    path('requests/', sr_views.request_list, name='request_list'),
    path("new/", sr_views.create_request, name="create_request"),
    path('edit/<int:pk>/', sr_views.edit_request, name='edit_request'),
    path('delete/<int:pk>/', sr_views.delete_request, name='delete_request'),
    path('export/csv/', sr_views.export_csv, name='export_csv'),
    path('export/excel/', sr_views.export_excel, name='export_excel'),
    path('register/', sr_views.register, name='register'),
    path("requests/", views.request_list, name="request_list"),
    path("requests/<int:pk>/edit/", views.edit_request, name="edit_request"),
    path("requests/<int:pk>/delete/", views.delete_request, name="delete_request"),
    path('upload_excel/', views.upload_excel, name='upload_excel'),
    path("upload/excel/", views.upload_excel, name="upload_excel"),

]
