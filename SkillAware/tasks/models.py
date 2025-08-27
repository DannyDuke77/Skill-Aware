from django.db import models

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
        """Suggest group members who have required skills."""
        required = self.required_skills.all()

        return Userprofile.objects.filter(
            skills__in=required,
            groupmembership__group=self.group   # ✅ match via GroupMembership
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
