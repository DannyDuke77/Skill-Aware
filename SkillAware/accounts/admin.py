from django.contrib import admin

from .models import Userprofile, Skill

# Register your models here.
admin.site.register(Userprofile)
admin.site.register(Skill)