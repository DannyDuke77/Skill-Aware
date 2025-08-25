from django.shortcuts import render
from django.contrib import messages
from django.shortcuts import redirect
from django.contrib.auth import login, logout

from .forms import CustomUserCreationForm, loginForm

from groups.models import GroupMembership

# Create your views here.
def signup(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f"User {user.first_name + ' ' + user.last_name} created successfully. You can now log in.")
            return redirect('accounts:login')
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
    
    return render(request, 'accounts/profile_view.html', {
        'groups': my_groups
    })

def add_your_skills(request):
    
    return render(request, 'accounts/profile_view.html')