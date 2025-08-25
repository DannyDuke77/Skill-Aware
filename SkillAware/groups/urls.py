from django.contrib import admin
from django.urls import path

from . import views

app_name = 'groups'

urlpatterns = [
    path('', views.groups_view, name='groups_view'),
    path('create_group/', views.create_group, name='create_group'),
    path('edit_group/<uuid:uuid>/', views.edit_group, name='edit_group'),
    path('group_details/<uuid:uuid>/', views.group_details, name='group_details'),
    path('join_group/<uuid:uuid>/', views.join_group, name='join_group'),
    path('leave_group/<uuid:uuid>/', views.leave_group, name='leave_group'),
    path('remove_member/<uuid:group_uuid>/<int:user_uuid>/', views.remove_member, name='remove_member'),
    path('search_groups/', views.search_groups, name='search_groups'),
    path('regenerate_link/<uuid:uuid>/', views.regenerate_link, name='regenerate_link'),
]