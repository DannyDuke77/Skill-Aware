from django.contrib import admin

from .models import Task, TaskSubmission, TaskComment

# Register your models here.
admin.site.register(Task)
admin.site.register(TaskSubmission)
admin.site.register(TaskComment)