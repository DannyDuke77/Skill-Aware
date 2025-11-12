from django.db import models
from django.core.exceptions import ValidationError
import os
from django.utils import timezone
from django.contrib.auth.models import User

from django.utils.text import slugify
import uuid, itertools
from groups.models import Group, GroupMembership
from accounts.models import Userprofile, Skill

# Create your models here.
class Task(models.Model):
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name="tasks")
    title = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    required_skills = models.ManyToManyField(Skill, blank=True)
    assigned_to = models.ManyToManyField(
        GroupMembership,  # ensures only group members can be assigned
        blank=True,
        related_name="assigned_tasks"
    )
    deadline = models.DateField(null=True, blank=True)
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(
        Userprofile, 
        on_delete=models.SET_NULL, 
        null=True, blank=True, 
        related_name="created_tasks"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} ({self.group.name})"

    def recommend_users(self):
        """Suggest group members who have required skills.
        If no required skills, return all group members instead.
        """
        required = self.required_skills.all()

        if required.exists():
            return Userprofile.objects.filter(
                skills__in=required,
                groupmembership__group=self.group
            ).distinct()
        else:
            # Return all group members
            return Userprofile.objects.filter(
                groupmembership__group=self.group
            ).distinct()
    
    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            slug = base_slug
            for i in itertools.count(1):
                if not Task.objects.filter(slug=slug).exists():
                    break
                slug = f"{base_slug}-{i}"
            self.slug = slug

        # Update completed_at if task is completed
        if self.is_completed and self.completed_at is None:
            from django.utils.timezone import now
            self.completed_at = now()

        super().save(*args, **kwargs)

    @property
    def progress(self):
        deliverables = self.deliverables.all()
        total = deliverables.count()
        if total == 0:
            return 0
        completed = deliverables.filter(is_done=True).count()
        return round((completed / total) * 100)

class TaskSubmission(models.Model):
    APPROVAL_STATUS = [
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
    ]
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="submissions")
    user = models.ForeignKey(Userprofile, on_delete=models.CASCADE, related_name="task_submissions")
    file = models.FileField(upload_to="task_submissions/", null=True, blank=True)
    notes = models.TextField(blank=True, null=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    approval_status = models.CharField(max_length=20, choices=APPROVAL_STATUS, default="pending")
    approved_at = models.DateTimeField(null=True, blank=True)
    rejected_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ("task", "user")

    def __str__(self):
        return f"{self.user} submission for {self.task}"
    
    @property
    def filename(self):
        return os.path.basename(self.file.name)
    
    def save(self, *args, **kwargs):
        if self.approval_status == "approved" and not self.approved_at:
            self.approved_at = timezone.now()
            self.rejected_at = None
        elif self.approval_status == "rejected" and not self.rejected_at:
            self.rejected_at = timezone.now()
            self.approved_at = None
        elif self.approval_status == "pending":
            self.approved_at = None
            self.rejected_at = None

        super().save(*args, **kwargs)

class TaskComment(models.Model):
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="comments")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="task_comments")
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"Comment by {self.user} on {self.task}"
    
class Deliverable(models.Model):
    task = models.ForeignKey('tasks.Task', on_delete=models.CASCADE, related_name='deliverables')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    assigned_to = models.ForeignKey(
        GroupMembership, 
        on_delete=models.SET_NULL, 
        null=True, blank=True, 
        related_name='deliverables'
    )
    is_done = models.BooleanField(default=False)
    deadline = models.DateField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - ({'Done' if self.is_done else 'Pending'})"