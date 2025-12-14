"""
URL configuration for mysite project.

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
from django.urls import path

from .views import (
    AboutView,
    RegisterView,
    EditAvatarView,
    ProfileUpdateView,
    MyLogoutView,
    MyLoginView,
    UserDeactivateView,
    UserDetailView,
    UsersListView,
    TestForbiddenView,
)


app_name = 'myauth'

urlpatterns = [
    path('login/', MyLoginView.as_view(), name='login'),
    path("logout/", MyLogoutView.as_view(), name="logout"),

    path('about-me/', AboutView.as_view(), name='about-me'),
    path('register/', RegisterView.as_view(), name='register'),

    path("users/", UsersListView.as_view(), name="profile_list"),
    path("users/edit-avatar/", EditAvatarView.as_view(), name="edit-avatar"),
    path("users/<int:pk>/", UserDetailView.as_view(), name="profile_detail"),
    path("users/<int:pk>/edit/", ProfileUpdateView.as_view(), name="edit-profile"),
    path("users/user-deactivate/", UserDeactivateView.as_view(), name="user-deactivate"),

    path("test-forbidden/", TestForbiddenView.as_view(), name="test-forbidden"),
]
