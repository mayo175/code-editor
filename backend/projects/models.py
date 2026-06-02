from django.conf import settings
from django.db import models


class Project(models.Model):
    """
    A single code editor project owned by one user.
    Stores all three layers of a web project — HTML, CSS, JS —
    as separate text fields so each can be edited independently.
    """

    # The user who owns this project.
    # ForeignKey = many projects → one user.
    # on_delete=CASCADE → if the user is deleted, their projects are deleted too.
    # related_name="projects" → lets us do `user.projects.all()` from the User side.
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="projects",
    )

    # Short display name for the project (e.g. "My Portfolio")
    name = models.CharField(max_length=100)

    # Optional longer description of what the project does.
    description = models.TextField(blank=True, null=True)

    # The three code files — all optional so a new project starts empty.
    # blank=True → form/serializer won't require them.
    # default=""  → the database column defaults to an empty string (not NULL).
    html_code = models.TextField(blank=True, default="")
    css_code  = models.TextField(blank=True, default="")
    js_code   = models.TextField(blank=True, default="")

    # auto_now_add=True → set once when the row is first created, never changed.
    # auto_now=True      → updated every time the row is saved.
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        # Default ordering: newest projects appear first.
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.name} ({self.owner.email})"
