from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User, Profile, University, Follow

@admin.register(University)
class UniversityAdmin(admin.ModelAdmin):
    list_display = ("name", "short_name", "state")
    search_fields  = ("name", "short_name")

admin.site.register(User, UserAdmin)
admin.site.register(Profile)
admin.site.register(Follow)