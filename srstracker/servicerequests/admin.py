from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import ServiceRequest

admin.site.site_header = "Welcome To SR Administration"
admin.site.index_title = ""
admin.site.site_title = "SR Tracker Admini Portal"

@admin.register(ServiceRequest)
class ServiceRequestAdmin(admin.ModelAdmin):
    list_display = (
        "sr_number", "summary", "sr_assigned_date",
        "scheduled_date", "expected_complete_date",
        "assigned_to", "priority", "status",
    )
    search_fields = ("sr_number", "summary", "expected_complete_date")  # ✅ only text/char/date fields here
    
    # search_fields = ('sr_number', 'summary', 'assigned_to', 'crq')
    # list_filter = ('priority', 'status', 'status_of_schedule', 'assigned_to')
# Extend the default UserAdmin
class CustomUserAdmin(BaseUserAdmin):
    # Fields shown when creating a user
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'first_name', 'last_name', 'email', 'password1', 'password2'),
        }),
    )

    # Fields shown when editing a user
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'email')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )

# Unregister the old User admin
admin.site.unregister(User)

# Register the new one
admin.site.register(User, CustomUserAdmin)