from django.urls import path

from . import views

app_name = 'groups'

urlpatterns = [
    path('', views.groups_view, name='groups_view'),
    path('create-group/', views.create_group, name='create_group'),
    path('edit-group/<uuid:uuid>/', views.edit_group, name='edit_group'),
    path('group-details/<uuid:uuid>/', views.group_details, name='group_details'),
    path('join-group/<uuid:uuid>/', views.join_group, name='join_group'),
    path('leave-group/<uuid:uuid>/', views.leave_group, name='leave_group'),
    path('remove-member/<uuid:group_uuid>/<uuid:user_uuid>/', views.remove_member, name='remove_member'),
    path('search-groups/', views.search_groups, name='search_groups'),
    path('regenerate-link/<uuid:uuid>/', views.regenerate_link, name='regenerate_link'),
    path('discussion-board/<uuid:group_uuid>/', views.discussion_board, name='discussion_board'),
    path('thread-detail/<uuid:group_uuid>/<uuid:thread_uuid>/', views.thread_detail, name='thread_detail'),
    path("<uuid:uuid>/report/", views.generate_group_report, name="generate_report"),
]