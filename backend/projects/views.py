from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Project
from .serializers import ProjectListSerializer, ProjectSerializer


# ─────────────────────────────────────────────
# 1. Project List + Create
# ─────────────────────────────────────────────

class ProjectListCreateView(APIView):
    """
    GET  /api/projects/  → list all projects owned by the logged-in user
    POST /api/projects/  → create a new project
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        # Filter by owner — users only ever see their own projects.
        # `request.user` is set automatically from the token by DRF.
        projects = Project.objects.filter(owner=request.user)

        # Use the lightweight serializer — no need to send code in a list.
        # `many=True` tells the serializer to handle a queryset, not a single object.
        serializer = ProjectListSerializer(projects, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = ProjectSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # `serializer.save(owner=request.user)` passes extra keyword arguments
        # directly to `create()`. This is how we set the owner automatically
        # without exposing it as a writable field.
        serializer.save(owner=request.user)

        return Response(serializer.data, status=status.HTTP_201_CREATED)


# ─────────────────────────────────────────────
# 2. Project Detail — Retrieve, Update, Delete
# ─────────────────────────────────────────────

class ProjectDetailView(APIView):
    """
    GET    /api/projects/<pk>/  → retrieve a single project (with code)
    PUT    /api/projects/<pk>/  → update the project (name, description, or code)
    DELETE /api/projects/<pk>/  → delete the project
    """

    permission_classes = [IsAuthenticated]

    def get_object(self, pk, user):
        """
        Helper to fetch a project by primary key AND verify ownership.
        Returning None instead of raising Http404 lets us return a clean
        404 JSON response instead of an HTML error page.
        """
        try:
            return Project.objects.get(pk=pk, owner=user)
        except Project.DoesNotExist:
            return None

    def get(self, request, pk):
        project = self.get_object(pk, request.user)
        if project is None:
            return Response(
                {"detail": "Project not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = ProjectSerializer(project)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request, pk):
        project = self.get_object(pk, request.user)
        if project is None:
            return Response(
                {"detail": "Project not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        # `partial=True` → client can update any single field without sending all.
        # E.g. saving just the HTML code doesn't require sending CSS and JS too.
        serializer = ProjectSerializer(project, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

    def delete(self, request, pk):
        project = self.get_object(pk, request.user)
        if project is None:
            return Response(
                {"detail": "Project not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        project.delete()
        # 204 No Content — success but nothing to return.
        return Response(status=status.HTTP_204_NO_CONTENT)
