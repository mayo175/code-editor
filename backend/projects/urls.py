from django.urls import path

from .views import ProjectDetailView, ProjectListCreateView

urlpatterns = [
    # GET  /api/projects/      → list all projects
    # POST /api/projects/      → create a new project
    path("", ProjectListCreateView.as_view(), name="project-list-create"),

    # GET    /api/projects/<pk>/  → retrieve project with code
    # PUT    /api/projects/<pk>/  → update project
    # DELETE /api/projects/<pk>/  → delete project
    path("<int:pk>/", ProjectDetailView.as_view(), name="project-detail"),
]
