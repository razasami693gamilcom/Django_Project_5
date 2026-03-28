from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = [
        'email',
        'name',
        'role',
        'is_staff',
        'is_active',
    ]
    list_filter = ['role', 'is_staff', 'is_active']
    ordering = ['email']

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal info', {'fields': ('name', 'phone', 'role', 'profile_image', 'address')}),
        ('Provider info', {'fields': ('experience', 'skills', 'location', 'availability', 'cnic_upload', 'certificate_upload', 'rating')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'created_at')}),
    )

    readonly_fields = ['created_at']

    add_fieldsets = (
        (
            None,
            {
                'classes': ('wide',),
                'fields': ('email', 'name', 'phone', 'role', 'password1', 'password2'),
            },
        ),
    )

    search_fields = ('email', 'name', 'phone')
