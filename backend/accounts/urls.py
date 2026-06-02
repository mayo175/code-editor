from django.urls import path

from .views import LoginView, ProfileView, RegisterView

# These URL patterns belong to the `accounts` app.
# They will be mounted under a prefix in the root urls.py (e.g. /api/accounts/).
urlpatterns = [
    # POST /api/accounts/register/
    path("register/", RegisterView.as_view(), name="register"),

    # POST /api/accounts/login/
    path("login/", LoginView.as_view(), name="login"),

    # GET  /api/accounts/profile/
    # PUT  /api/accounts/profile/
    path("profile/", ProfileView.as_view(), name="profile"),
]
