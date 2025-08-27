from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from .models import Userprofile, Skill

INPUT_CLASSES = "w-full px-4 py-2 rounded-lg border border-gray-300 focus:border-indigo-500 focus:ring-2 focus:ring-indigo-400 focus:outline-none"

class loginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={
        'placeholder': 'Username or ID number',
        'class': INPUT_CLASSES,
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'id': 'password-input',
        'placeholder': 'Your password',
        'class': INPUT_CLASSES,
    }))
    error_messages = {
        'invalid_login': _("Invalid username or ID number, or password."),
    }

    def confirm_login_allowed(self, user):
        # If your UserProfile is linked via OneToOne
        if hasattr(user, "profile"):
            if not user.profile.is_active:
                raise ValidationError(
                    "Your account is inactive. Please contact the admin.",
                    code="inactive",
                )

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True,)
    bio = forms.CharField(widget=forms.Textarea, required=False,)
    course = forms.CharField(required=False,)
    year_of_study = forms.IntegerField(required=False,)

    username = forms.CharField(required=True, widget=forms.TextInput(attrs={
        'placeholder': 'Username',
        'class': INPUT_CLASSES,
    }))
    first_name = forms.CharField(required=True, widget=forms.TextInput(attrs={
        'placeholder': 'First name',
        'class': INPUT_CLASSES,
    }))
    last_name = forms.CharField(required=True, widget=forms.TextInput(attrs={
        'placeholder': 'Last name',
        'class': INPUT_CLASSES,
    }))

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2', 'bio', 'course', 'year_of_study']
        help_texts = {
            'username': 'Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.',
            'first_name': 'Required. Your first name.',
            'last_name': 'Required. Your last name.',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.fields['password1'].widget.attrs.update({
            'placeholder': 'Password',
            'class': INPUT_CLASSES,
        })
        self.fields['password2'].widget.attrs.update({
            'placeholder': 'Repeat password',
            'class': INPUT_CLASSES,
        })
        self.fields['email'].widget.attrs.update({
            'placeholder': 'Email',
            'class': INPUT_CLASSES,
        })
        self.fields['bio'].widget.attrs.update({
            'placeholder': 'A short description of yourself.',
            'rows': '4',
            'cols': '40',
            'style': 'resize: none',
            'class': INPUT_CLASSES
        })
        self.fields['course'].widget.attrs.update({
            'class': INPUT_CLASSES,
            'placeholder': 'Eg. Bachelor of Science in Computer Science'
        })
        self.fields['year_of_study'].widget.attrs.update({
            'class': INPUT_CLASSES,
            'placeholder': 'Select your year of study',
            'max': '6',
            'min': '1'
        })

        self.fields['email'].help_text = 'Required. Inform a valid email address.'
        self.fields['bio'].help_text = 'A short description of yourself.'
        self.fields['course'].help_text = 'Eg. Bachelor of Science in Computer Science'
        self.fields['year_of_study'].help_text = 'Select your year of study.'

        self.fields["password1"].help_text = (
            "Your password can't be too similar to your other personal information.<br>"
            "Your password must contain at least 8 characters.<br>"
            "Your password can't be a commonly used password.<br>"
            "Your password can't be entirely numeric."
        )
    


        error_messages = {
            'password_mismatch': _("The two password fields didn't match."),
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("A user with that email already exists.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']

        if commit:
            user.save()
            Userprofile.objects.create(
                user=user,
                bio=self.cleaned_data['bio'],
                year_of_study=self.cleaned_data['year_of_study'],
            )
        return user
    
class MultiSkillForm(forms.Form):
    skills = forms.MultipleChoiceField(
        choices=sorted(Skill.SKILL_CHOICES, key=lambda x: x[1]),
        widget=forms.CheckboxSelectMultiple
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['skills'].widget.attrs.update({
            'class': 'space-y-3',
        })