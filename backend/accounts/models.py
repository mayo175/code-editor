from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Custom User model for the code editor application.
    We extend Django's built-in AbstractUser so we get
    username, email, password, etc. for free, and we
    only add the extra fields we need.
    """

    # Override the email field to make it required and unique.
    # By default Django allows duplicate emails — we don't want that.
    email = models.EmailField(unique=True)

    # A short bio the user can write about themselves.
    # blank=True means the form won't require it.
    # null=True means the database column can store NULL (no value).
    bio = models.TextField(blank=True, null=True)

    # Profile picture stored as a file upload.
    # upload_to tells Django which sub-folder inside MEDIA_ROOT to use.
    # blank=True / null=True make it optional.
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)

    # We want users to log in with their email, not their username.
    USERNAME_FIELD = "email"

    # REQUIRED_FIELDS lists extra fields asked when creating a superuser
    # via `python manage.py createsuperuser`.
    # username is already handled by AbstractUser, so we just list it here.
    REQUIRED_FIELDS = ["username"]

    def __str__(self):
        # This controls how a User object is displayed,
        # e.g. in the Django admin panel.
        return self.email
