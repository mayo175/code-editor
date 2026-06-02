from django.contrib.auth import get_user_model
from rest_framework import serializers

# Always use get_user_model() instead of importing User directly.
# This respects the AUTH_USER_MODEL setting we set in settings.py.
User = get_user_model()


# ─────────────────────────────────────────────
# 1. Registration Serializer
# ─────────────────────────────────────────────

class RegisterSerializer(serializers.ModelSerializer):
    """
    Handles creating a brand-new user account.
    We need a write-only password field with confirmation.
    """

    # `write_only=True` means this field is accepted as INPUT but
    # never included in the OUTPUT (response). You never send
    # passwords back to the client.
    password = serializers.CharField(write_only=True, min_length=8)
    password2 = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        # `model` tells the serializer which database model to work with.
        model = User

        # `fields` lists exactly which columns/fields to include.
        # Only these fields will be read from the request or sent in the response.
        fields = ["id", "email", "username", "password", "password2"]

    def validate(self, data):
        """
        `validate()` is called after individual field validation.
        It receives `data` — a dict of all the cleaned (validated) values.
        Here we cross-check that both passwords match.
        If they don't, we raise a ValidationError, which DRF automatically
        turns into a 400 Bad Request response with a helpful error message.
        """
        if data["password"] != data["password2"]:
            raise serializers.ValidationError({"password": "Passwords do not match."})
        return data

    def create(self, validated_data):
        """
        `create()` is called when you call serializer.save() in the view.
        `validated_data` is the clean dict that passed all validation.

        We must pop password2 because it's not a real model field.
        We use `create_user()` (not `User.objects.create()`) so Django
        properly hashes the password — never store plain-text passwords!
        """
        validated_data.pop("password2")
        user = User.objects.create_user(
            email=validated_data["email"],
            username=validated_data["username"],
            password=validated_data["password"],
        )
        return user


# ─────────────────────────────────────────────
# 2. User Profile Serializer
# ─────────────────────────────────────────────

class UserProfileSerializer(serializers.ModelSerializer):
    """
    Used for reading and updating a user's own profile.
    Password is intentionally excluded — there will be a
    separate endpoint for changing passwords.
    """

    class Meta:
        model = User
        fields = ["id", "email", "username", "bio", "avatar"]

        # `read_only_fields` means these fields are shown in responses
        # but cannot be changed via this serializer.
        # We don't want users changing their email through the profile endpoint.
        read_only_fields = ["id", "email"]


# ─────────────────────────────────────────────
# 3. Login Serializer
# ─────────────────────────────────────────────

class LoginSerializer(serializers.Serializer):
    # Note: plain Serializer, NOT ModelSerializer
    # We're not reading from or writing to the DB here.
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)