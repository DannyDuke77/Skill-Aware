from django.shortcuts import render
from django.contrib import messages
from django.shortcuts import redirect
from django.contrib.auth import login, logout

from .forms import CustomUserCreationForm, loginForm, MultiSkillForm

from .models import Userprofile, Skill

from groups.models import Group

# Create your views here.
def signup(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f"User {user.first_name + ' ' + user.last_name} created successfully. Please add your skills.")

            login(request, user)
            return redirect('accounts:add_user_skills')
    else:
        form = CustomUserCreationForm()

    return render(request, 'accounts/signup.html', 
                  {'form': form},

            )

def login_view(request):
    if request.method == 'POST':
        form = loginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.first_name or user.username}!")
            return redirect('/')
    else:
        form = loginForm()
    
    return render(request, 'accounts/login.html', 
                  {'form': form}
                )

def logout_view(request):
    logout(request)
    return redirect('/')

def profile_view(request):
    my_groups = request.user.profile.groups.all()
    profile = request.user.profile
    created_groups = Group.objects.filter(created_by=profile)
    member_groups = Group.objects.filter(members=profile).exclude(created_by=profile)
    
    return render(request, 'accounts/profile_view.html', {
        'groups': my_groups,
        'created_groups': created_groups,
        'member_groups': member_groups
    })

def new_user_skills(request):
    user_skills = list(request.user.profile.skills.values_list("skill", flat=True))

    if request.method == 'POST':
        form = MultiSkillForm(request.POST)
        if form.is_valid():
            selected_skills = form.cleaned_data['skills']
            profile = request.user.profile

            for skill_code in selected_skills:
                skill_obj, created = Skill.objects.get_or_create(skill=skill_code)
                profile.skills.add(skill_obj)

            messages.success(request, "Skills added successfully.")

            return redirect('accounts:profile_view')
    else:
        form = MultiSkillForm()

    return render(request, 'accounts/add_user_skill.html', {
        'form': form,
        'user_skills': user_skills
    })

def remove_user_skill(request, skill):
    skill = Skill.objects.get(skill=skill)
    request.user.profile.skills.remove(skill)

    messages.success(request, "Skill removed successfully.")

    return redirect('accounts:profile_view')