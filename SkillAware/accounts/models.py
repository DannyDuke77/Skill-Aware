from django.db import models

from django.contrib.auth.models import User
import uuid

# Create your models here.
class Userprofile(models.Model):
    USER_ROLES = [
        ('student', 'Student'),
        ('group_leader', 'Group Leader'),
        ('lecturer', 'Lecturer'),
        ('admin', 'Admin'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    bio = models.TextField(blank=True, null=True)
    course = models.CharField(max_length=100, blank=True, null=True)
    year_of_study = models.IntegerField(blank=True, null=True)
    role = models.CharField(max_length=20, choices=USER_ROLES, default='student')
    skills = models.ManyToManyField('Skill', blank=True)  # Linked to Skill model

    date_joined = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.user.username} - ({self.role})"
    
class Skill(models.Model):
    SKILL_CHOICES = [
        # Technical / IT
        ("python", "Python"),
        ("django", "Django"),
        ("javascript", "JavaScript"),
        ("html_css", "HTML & CSS"),
        ("sql", "SQL"),
        ("machine_learning", "Machine Learning"),
        ("data_analysis", "Data Analysis"),
        ("ai", "Artificial Intelligence"),
        ("web_design", "Web Design"),
        
        # Design & Creative
        ("graphic_design", "Graphic Design"),
        ("ui_ux", "UI/UX Design"),
        ("video_editing", "Video Editing"),
        ("photography", "Photography"),
        ("animation", "Animation"),
        
        # Business / Soft Skills
        ("project_management", "Project Management"),
        ("team_leadership", "Team Leadership"),
        ("communication", "Communication"),
        ("research", "Research"),
        ("report_writing", "Report Writing"),
        ("presentation", "Presentation"),
        ("marketing", "Marketing"),
        ("sales", "Sales"),
        
        # Academic / Domain-specific
        ("biology", "Biology"),
        ("chemistry", "Chemistry"),
        ("mathematics", "Mathematics"),
        ("physics", "Physics"),
        ("economics", "Economics"),
        ("history", "History"),
        ("literature", "Literature"),
    ]
    
    skill = models.CharField(max_length=100, choices=SKILL_CHOICES, unique=True, blank=True)

    def __str__(self):
        return self.get_skill_display()