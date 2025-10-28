from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from .models import Group, GroupMembership, DiscussionThread, DiscussionReply

INPUT_CLASSES = "w-full px-4 py-2 rounded-lg border border-gray-300 focus:border-indigo-500 focus:ring-2 focus:ring-indigo-400 focus:outline-none"

class GroupForm(forms.ModelForm):
    class Meta:
        model = Group
        fields = ['name', 'description', 'is_private']
        widgets = {
            'name': forms.TextInput(attrs={
                'placeholder': 'Group name',
                'class': INPUT_CLASSES,
            }),
            'description': forms.Textarea(attrs={
                'placeholder': 'Describe your group in a few words.',
                'rows': '4',
                'cols': '40',
                'style': 'resize: none',
                'class': INPUT_CLASSES
            }),
            'is_private': forms.CheckboxInput(attrs={
                'class': 'w-4 h-4',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['name'].help_text = 'Required. 100 characters or fewer. Letters, digits and @/./+/-/_ only.'
        self.fields['description'].help_text = '300 characters or fewer. Letters, digits and @/./+/-/_ only.'
        self.fields['is_private'].help_text = 'Private groups are only visible to their members.'

class DiscussionThreadForm(forms.ModelForm):
    class Meta:
        model = DiscussionThread
        fields = ['title', 'content']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': INPUT_CLASSES,
                'placeholder': 'Enter a discussion title...'
            }),
            'content': forms.Textarea(attrs={
                'rows': 4,
                'class': INPUT_CLASSES,
                'placeholder': 'Start the discussion... Max 2000 characters',
                'style': 'resize: none',
                'max': '2000',
            }),
        }

class DiscussionReplyForm(forms.ModelForm):
    class Meta:
        model = DiscussionReply
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'rows': 2,
                'class': INPUT_CLASSES,
                'placeholder': 'Write a reply... Max 2000 characters',
                'style': 'resize: none',
                'max': '2000',
            }),
        }