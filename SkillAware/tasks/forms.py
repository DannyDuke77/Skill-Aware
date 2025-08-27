from django import forms
from .models import Task, GroupMembership

from accounts.models import Skill

INPUT_CLASSES = "w-full px-4 py-2 rounded-lg border border-gray-300 focus:border-indigo-500 focus:ring-2 focus:ring-indigo-400 focus:outline-none"

class TaskCreateForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'required_skills', 'deadline']
        widgets = {
            'title': forms.TextInput(attrs={'class': INPUT_CLASSES}),
            'description': forms.Textarea(attrs={'class': INPUT_CLASSES}),
            'required_skills': forms.CheckboxSelectMultiple(attrs={'class': 'space-y-3'}),
            'deadline': forms.DateInput(attrs={'type': 'date', 'class': INPUT_CLASSES}),
        }

class AssignTaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['assigned_to']
        widgets = {
            'assigned_to': forms.CheckboxSelectMultiple(attrs={'class': 'space-y-3'}),
        }

    def __init__(self, *args, **kwargs):
        group = kwargs.pop("group", None)
        task = kwargs.pop("task", None)
        super().__init__(*args, **kwargs)

        if group:
            qs = GroupMembership.objects.filter(group=group)

            if task:
                # Only keep group members that are recommended by task
                recommended_users = task.recommend_users()
                qs = qs.filter(user__in=recommended_users)  # ✅ FIXED

            self.fields['assigned_to'].queryset = qs

            # ✅ Make labels show the user’s first name (or full name)
            self.fields['assigned_to'].label_from_instance = (
                lambda obj: f"{obj.user.user.first_name} {obj.user.user.last_name} - {obj.role.capitalize().replace('_', ' ')}"
            )

            

            



