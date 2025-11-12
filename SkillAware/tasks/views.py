from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .forms import TaskCreateForm, AssignTaskForm, TaskSubmissionForm, SubmissionStatusForm, TaskCommentForm, DeliverableForm

from .models import Task, TaskSubmission, Deliverable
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
def edit_task(request, group_uuid, task_slug):
    group = get_object_or_404(Group, uuid=group_uuid)
    task = get_object_or_404(Task, slug=task_slug, group=group)

    if request.method == "POST":
        form = TaskCreateForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            return redirect("groups:group_details", uuid=group_uuid)
    else:
        form = TaskCreateForm(instance=task)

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
    task_submissions = TaskSubmission.objects.filter(task=task)
    assigned_memberships = task.assigned_to.select_related("user", "group")
    recommended_users = task.recommend_users().exclude(
        id__in=assigned_memberships.values_list("user_id", flat=True)
    )
    comments = task.comments.all()
    deliverables = task.deliverables.all()

    is_leader = task.group.created_by == request.user.profile
    is_assigned = assigned_memberships.filter(user=request.user.profile).exists()

    comment_form = TaskCommentForm()
    deliverable_form = DeliverableForm(task=task)

    if request.method == "POST":
        # Add Deliverable
        if 'add_deliverable' in request.POST:
            deliverable_form = DeliverableForm(request.POST, task=task)
            if deliverable_form.is_valid():
                deliverable = deliverable_form.save(commit=False)
                deliverable.task = task
                deliverable.save()
                messages.success(request, "Deliverable added successfully.")
                return redirect('tasks:task_detail', group_uuid=group_uuid, task_slug=task_slug)

        # Toggle Deliverable Done
        elif 'toggle_done' in request.POST:
            deliverable_id = request.POST.get('deliverable_id')
            deliverable = get_object_or_404(Deliverable, id=deliverable_id, task=task)
            if deliverable.is_done:
                messages.error(request, "Cannot mark a deliverable as done more than once.")
                return redirect('tasks:task_detail', group_uuid=group_uuid, task_slug=task_slug)
            
            deliverable.is_done = not deliverable.is_done
            deliverable.completed_by = request.user.profile if deliverable.is_done else None
            deliverable.save()
            messages.success(request, f"Deliverable marked as {'done' if deliverable.is_done else 'not done'}.")
            return redirect('tasks:task_detail', group_uuid=group_uuid, task_slug=task_slug)

        # Add Comment
        elif 'add_comment' in request.POST:
            comment_form = TaskCommentForm(request.POST)
            if comment_form.is_valid():
                comment = comment_form.save(commit=False)
                comment.task = task
                comment.user = request.user.profile
                comment.save()
                messages.success(request, "Comment added successfully.")
                return redirect('tasks:task_detail', group_uuid=group_uuid, task_slug=task_slug)

    return render(request, "tasks/task_detail.html", {
        "task": task,
        "assigned_memberships": assigned_memberships,
        "recommended_users": recommended_users,
        "task_submissions": task_submissions,
        "comments": comments,
        "comment_form": comment_form,
        "deliverables": deliverables,
        "is_leader": is_leader,
        "is_assigned": is_assigned,
        "deliverable_form": deliverable_form,
    })

@login_required
def my_deliverables(request):
    """
    Show all deliverables assigned to the logged-in user's group memberships.
    """
    user_profile = request.user.profile  # assuming you use Userprofile for extended user data
    deliverables = Deliverable.objects.filter(assigned_to__user=user_profile).select_related(
        "task", "task__group", "assigned_to"
    ).order_by("-created_at")

    pending = deliverables.filter(is_done=False)
    completed = deliverables.filter(is_done=True)

    return render(request, "tasks/my_deliverables.html", {
        "deliverables": deliverables,
        "pending": pending,
        "completed": completed,
    })


@login_required
def my_tasks(request):
     # get the current user's group memberships
    memberships = GroupMembership.objects.filter(user=request.user.profile)

    is_leader = GroupMembership.objects.filter(user=request.user.profile, role="group_leader").exists()

    # fetch tasks assigned to those memberships
    tasks = Task.objects.filter(assigned_to__in=memberships).distinct()
    
    return render(request, "tasks/my_tasks.html", {
        "tasks": tasks,
        "is_leader": is_leader
    })

@login_required
def submit_task(request, group_uuid, task_slug):
    task = get_object_or_404(Task, slug=task_slug, group__uuid=group_uuid)

    # Prevent submissions if task is completed
    if task.is_completed:
        messages.error(request, "This task is already completed.")
        return redirect("tasks:task_detail", group_uuid=group_uuid, task_slug=task_slug)

    # Ensure only assigned users can submit
    if not task.assigned_to.filter(user=request.user.profile).exists():
        messages.error(request, "Oops! Only assigned users can make submissions.")
        return redirect("tasks:task_detail", group_uuid=group_uuid, task_slug=task_slug)

    try:
        submission = TaskSubmission.objects.get(task=task, user=request.user.profile)
    except TaskSubmission.DoesNotExist:
        submission = None

    if request.method == "POST":
        form = TaskSubmissionForm(request.POST, request.FILES, instance=submission)
        if form.is_valid():
            submission = form.save(commit=False)
            submission.task = task
            submission.user = request.user.profile
            submission.save()
            messages.success(request, "Submission saved successfully.")
            return redirect("tasks:task_detail", group_uuid=group_uuid, task_slug=task_slug)
    else:
        form = TaskSubmissionForm(instance=submission)

    return render(request, "tasks/submit_task.html", {
        "task": task,
        "form": form,
        "submission": submission,
    })

@login_required
def update_submission_status(request, submission_uuid):
    submission = get_object_or_404(TaskSubmission, uuid=submission_uuid)

    if submission.task.group.created_by != request.user.profile:
        messages.error(request, "You are not allowed to change this submission's status.")
        return redirect("tasks:task_detail", group_uuid=submission.task.group.uuid, task_slug=submission.task.slug)

    if request.method == "POST":
        form = SubmissionStatusForm(request.POST, instance=submission)
        if form.is_valid():
            form.save()
            messages.success(request, f"Submission status has been updated successfully to {submission.approval_status.upper()}.")
            return redirect("tasks:task_detail", group_uuid=submission.task.group.uuid, task_slug=submission.task.slug)
    else:
        form = SubmissionStatusForm(instance=submission)

    return render(request, "tasks/update_submission_status.html", {"form": form, "submission": submission})