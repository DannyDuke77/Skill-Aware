from django.db import models
import uuid
import secrets

from django.utils.text import slugify
import itertools

from accounts.models import Userprofile

# Create your models here.
class Group(models.Model):
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    link = models.CharField(max_length=255, blank=True, null=True, unique=True)
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    is_private = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(Userprofile, on_delete=models.SET_NULL, null=True, blank=True, related_name="created_groups")

    members = models.ManyToManyField(Userprofile, through="GroupMembership", related_name="groups")

    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        # Only generate link if private and link is empty
        if self.is_private and not self.link:
            self.link = self._generate_unique_link()
        elif not self.is_private and self.link:
            self.link = None
        super().save(*args, **kwargs)

    def _generate_unique_link(self):
        """Generate a new unique link for invites."""
        while True:
            new_link = secrets.token_urlsafe(6)  # ~8-10 chars, safe
            if not Group.objects.filter(link=new_link).exists():
                return new_link

    def regenerate_link(self):
        """Force a new link to be generated and saved."""
        self.link = self._generate_unique_link()
        self.save(update_fields=['link'])

class GroupMembership(models.Model):
    ROLE_CHOICES = [
        ("group_leader", "Group Leader"),
        ("member", "Member"),
    ]

    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(Userprofile, on_delete=models.CASCADE)
    group = models.ForeignKey(Group, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="member")
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "group")  # prevents duplicates

    def __str__(self):
        return f"{self.user} in {self.group} as {self.role}"
    
class Task(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name="tasks")
    title = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    required_skills = models.ManyToManyField("accounts.Skill", blank=True)  # skills needed
    assigned_to = models.ForeignKey(
        "accounts.Userprofile", 
        on_delete=models.SET_NULL, 
        null=True, blank=True, 
        related_name="tasks"
    )
    deadline = models.DateField(null=True, blank=True)
    is_completed = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.title} ({self.group.name})"
    
    def recommend_users(self):
        required = self.required_skills.all()
        return (
            Userprofile.objects.filter(
                skills__in=required,
                groups=self.group
            ).distinct()
        )
    
    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            slug = base_slug
            for i in itertools.count(1):
                if not Task.objects.filter(slug=slug).exists():
                    break
                slug = f"{base_slug}-{i}"
            self.slug = slug
        super().save(*args, **kwargs)