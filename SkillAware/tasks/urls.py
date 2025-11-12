from django.urls import path

from . import views

app_name = 'tasks'

urlpatterns = [
    path('create-task/<uuid:group_uuid>/', views.create_task, name='create_task'),
    path('edit-task/<uuid:group_uuid>/<slug:task_slug>/', views.edit_task, name='edit_task'),
    path('assign-task/<uuid:group_uuid>/<slug:task_slug>/', views.assign_task, name='assign_task'),
    path('task-detail/<uuid:group_uuid>/<slug:task_slug>/', views.task_detail, name='task_detail'),
    path("my-deliverables/", views.my_deliverables, name="my_deliverables"),
    path('my-tasks/', views.my_tasks, name='my_tasks'),
    path('submit-task/<uuid:group_uuid>/<slug:task_slug>/', views.submit_task, name='submit_task'),
    path("submission/<uuid:submission_uuid>/status/", views.update_submission_status, name="update_submission_status"),

]
