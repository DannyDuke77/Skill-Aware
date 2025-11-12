from django import forms

from .models import Task, GroupMembership, TaskSubmission, TaskComment, Deliverable

from accounts.models import Skill, Userprofile

INPUT_CLASSES = "w-full px-4 py-2 rounded-lg border border-gray-300 focus:border-indigo-500 focus:ring-2 focus:ring-indigo-400 focus:outline-none"

class TaskCreateForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'required_skills', 'deadline', 'is_completed']
        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'Task title',
                'class': INPUT_CLASSES
                }),
            'description': forms.Textarea(attrs={
                'placeholder': 'Describe your task in a few words. Max 2000 characters.',
                'class': INPUT_CLASSES,
                'rows': '8',
                'cols': '40',
                'style': 'resize: none',
                'max': '2000',
                }),
            'required_skills': forms.CheckboxSelectMultiple(attrs={'class': 'space-y-3'}),
            'deadline': forms.DateInput(attrs={'type': 'date', 'class': INPUT_CLASSES}),
            'is_completed': forms.CheckboxInput(attrs={
                'class': 'w-4 h-4',
                }),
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
                qs = qs.filter(user__in=recommended_users)

            self.fields['assigned_to'].queryset = qs

            # Make labels show the user’s first name (or full name)
            self.fields['assigned_to'].label_from_instance = (
                lambda obj: f"{obj.user.user.first_name} {obj.user.user.last_name} - {obj.role.capitalize().replace('_', ' ')}"
            )

class TaskSubmissionForm(forms.ModelForm):
    class Meta:
        model = TaskSubmission
        fields = ['file', 'notes']
        widgets = {
            'file': forms.FileInput(attrs={
                'class': INPUT_CLASSES
                }),
            'notes': forms.Textarea(attrs={
                'class': INPUT_CLASSES, 
                'rows': '4', 
                'cols': '40', 
                'style': 'resize: none'
                }),
        }

    def clean(self):
        cleaned_data = super().clean()
        file = cleaned_data.get("file")
        notes = cleaned_data.get("notes")

        if not file and not notes:
            raise forms.ValidationError("You must provide either a file or a note.")

        if file and file.size > 5 * 1024 * 1024:
            self.add_error("file", "File size must be less than 5MB.")

        return cleaned_data


class SubmissionStatusForm(forms.ModelForm):
    class Meta:
        model = TaskSubmission
        fields = ["approval_status"]
        widgets = {
            "approval_status": forms.Select(attrs={"class": INPUT_CLASSES}),
        }
    

class TaskCommentForm(forms.ModelForm):
    class Meta:
        model = TaskComment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Write a comment... Max 500 characters', 'class': INPUT_CLASSES, 'max': '500', 'style': 'resize: none'}),
        }

class DeliverableForm(forms.ModelForm):
    class Meta:
        model = Deliverable
        fields = ["title", "description", "assigned_to", "deadline"]
        widgets = {
            "title": forms.TextInput(attrs={
                "class": INPUT_CLASSES, 
                "placeholder": "Enter deliverable title..."
                }),
            "description": forms.Textarea(attrs={
                "rows": 2, 
                "class": INPUT_CLASSES, 
                "placeholder": "Optional description..."
                }),
            "assigned_to": forms.Select(attrs={
                "class": INPUT_CLASSES
                }),
            "deadline": forms.DateInput(attrs={
                "type": "date", 
                "class": INPUT_CLASSES
                }),
        }

    def __init__(self, *args, **kwargs):
        task = kwargs.pop("task", None)
        super().__init__(*args, **kwargs)

        if task:
            # Only keep group members that are recommended by task
            qs = task.assigned_to.all()
            self.fields["assigned_to"].queryset = qs

            # Customize labels for better readability
            self.fields["assigned_to"].label_from_instance = (
                lambda obj: f"{obj.user.user.first_name} {obj.user.user.last_name} - {obj.role.capitalize().replace('_', ' ')}"
            )