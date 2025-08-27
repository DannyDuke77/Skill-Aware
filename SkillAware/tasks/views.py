from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required

from .forms import TaskCreateForm, AssignTaskForm

from .models import Task
from groups.models import Group, GroupMembership
from accounts.models import Userprofile

# Create your views here.
@login_required
def create_task(request, group_uuid):
    group = get_object_or_404(Group, uuid=group_uuid)
    userprofile = request.user.profile  

    if request.method == "POST":
        form = TaskCreateForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.group = group
            task.created_by = userprofile
            task.save()
            form.save_m2m()
            return redirect("tasks:assign_task", group_uuid=group_uuid, task_slug=task.slug)
    else:
        form = TaskCreateForm()

    return render(request, "tasks/create_task.html", {"form": form, "group": group})

@login_required
def assign_task(request, group_uuid, task_slug):
    group = get_object_or_404(Group, uuid=group_uuid)
    task = get_object_or_404(Task, slug=task_slug, group=group)

    if request.method == "POST":
        form = AssignTaskForm(request.POST, instance=task, group=group, task=task)
        if form.is_valid():
            form.save()
            return redirect("groups:group_details", uuid=group_uuid)
    else:
        form = AssignTaskForm(instance=task, group=group, task=task)


    return render(request, "tasks/assign_task.html", {"form": form, "task": task, "group": group})

@login_required
def task_detail(request, group_uuid, task_slug):
    task = get_object_or_404(Task, slug=task_slug, group__uuid=group_uuid)

    # Already assigned users
    assigned_memberships = task.assigned_to.select_related("user", "group")

    # Recommended (based on required skills) but not assigned yet
    recommended_users = task.recommend_users().exclude(
        id__in=assigned_memberships.values_list("user_id", flat=True)
    )

    return render(request, "tasks/task_detail.html", {
        "task": task,
        "assigned_memberships": assigned_memberships,
        "recommended_users": recommended_users,
    })

@login_required
def my_tasks(request):
     # get the current user's group memberships
    memberships = GroupMembership.objects.filter(user=request.user.profile)

    # fetch tasks assigned to those memberships
    tasks = Task.objects.filter(assigned_to__in=memberships).distinct()
    
    return render(request, "tasks/my_tasks.html", {
        "tasks": tasks
    })