from django.contrib import admin

from .models import Project


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    """Displays projects in the Django admin panel."""

    list_display  = ["name", "owner", "created_at", "updated_at"]
    search_fields = ["name", "owner__email"]
    list_filter   = ["created_at"]
    readonly_fields = ["created_at", "updated_at"]
