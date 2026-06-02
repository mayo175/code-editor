from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    # Django admin panel
    path("admin/", admin.site.urls),

    # All accounts endpoints: /api/accounts/register/, /login/, /profile/
    # `include()` delegates any URL starting with this prefix to accounts/urls.py.
    path("api/accounts/", include("accounts.urls")),

    # All project endpoints: /api/projects/, /api/projects/<id>/
    path("api/projects/", include("projects.urls")),
]
