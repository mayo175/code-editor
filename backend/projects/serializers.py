from rest_framework import serializers

from .models import Project


class ProjectSerializer(serializers.ModelSerializer):
    """
    Handles both reading and writing projects.

    Used for:
      - Listing all projects (GET /api/projects/)
      - Creating a new project (POST /api/projects/)
      - Retrieving a single project (GET /api/projects/<id>/)
      - Updating a project (PUT /api/projects/<id>/)
      - Deleting a project (DELETE /api/projects/<id>/)
    """

    # `read_only=True` → the owner is shown in responses but the client
    # never sends it. We set it automatically in the view from `request.user`.
    owner = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Project
        fields = [
            "id",
            "owner",
            "name",
            "description",
            "html_code",
            "css_code",
            "js_code",
            "created_at",
            "updated_at",
        ]
        # Timestamps are auto-managed by Django — clients can't set them.
        read_only_fields = ["id", "owner", "created_at", "updated_at"]


class ProjectListSerializer(serializers.ModelSerializer):
    """
    A lighter serializer for the project list view.
    Omits the code fields — we don't need to send thousands of lines
    of code just to show a list of project names.
    """

    owner = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Project
        fields = ["id", "owner", "name", "description", "created_at", "updated_at"]
        read_only_fields = ["id", "owner", "created_at", "updated_at"]
