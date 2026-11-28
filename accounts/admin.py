from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser


class CustomUserAdmin(UserAdmin):
    model = CustomUser
    fieldsets = UserAdmin.fieldsets + (
        ('Student Info', {'fields': ('student_id', 'faculty')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Student Info', {'fields': ('student_id', 'faculty')}),
    )
    list_display = ('username', 'email', 'student_id', 'faculty', 'is_staff')


admin.site.register(CustomUser, CustomUserAdmin)