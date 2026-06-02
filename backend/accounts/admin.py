from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User

#admin@codeeditor.com
#admin1234

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """
    Extends Django's built-in UserAdmin to include our custom fields
    (bio, avatar) in the admin panel display and edit forms.
    """

    # Columns shown in the list view (/admin/accounts/user/)
    list_display = ["email", "username", "is_staff", "is_active", "date_joined"]

    # Which field to search by in the search box
    search_fields = ["email", "username"]

    # Add our custom fields to the edit form (the "detail" page for each user)
    fieldsets = BaseUserAdmin.fieldsets + (
        ("Profile", {"fields": ("bio", "avatar")}),
    )
