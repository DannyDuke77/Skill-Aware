from django.contrib import admin
from django.urls import path

from . import views

app_name = 'accounts'

urlpatterns = [
    path('signup/', views.signup, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile_view'),
    path('add_user_skill/', views.new_user_skills, name='add_user_skills'),
    path('remove_user_skill/<str:skill>/', views.remove_user_skill, name='remove_user_skill'),
]