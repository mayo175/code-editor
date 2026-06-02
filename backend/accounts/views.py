from django.contrib.auth import authenticate, get_user_model
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import LoginSerializer, RegisterSerializer, UserProfileSerializer

User = get_user_model()


# ─────────────────────────────────────────────
# 1. Register View
# ─────────────────────────────────────────────

class RegisterView(APIView):
    """
    POST /api/accounts/register/
    Creates a new user account.
    No authentication required — the user doesn't have an account yet.
    """

    # AllowAny → this endpoint is public (no token needed).
    # By default DRF requires authentication, so we must explicitly open it up.
    permission_classes = [AllowAny]

    def post(self, request):
        # 1. Feed the incoming JSON body into our serializer.
        #    `data=request.data` means "validate this incoming data".
        serializer = RegisterSerializer(data=request.data)

        # 2. Run all validation (field checks + our custom validate() method).
        #    `raise_exception=True` means if validation fails, DRF automatically
        #    returns a 400 Bad Request with the error details — no extra code needed.
        serializer.is_valid(raise_exception=True)

        # 3. Call serializer.save() → this triggers our custom create() method,
        #    which calls User.objects.create_user() to hash the password and save.
        user = serializer.save()

        # 4. Create an auth token for the new user so they're immediately logged in.
        #    Token.objects.get_or_create() returns (token_object, created_bool).
        token, _ = Token.objects.get_or_create(user=user)

        # 5. Return 201 Created with the token and basic user info.
        return Response(
            {
                "token": token.key,
                "user": {
                    "id": user.id,
                    "email": user.email,
                    "username": user.username,
                },
            },
            status=status.HTTP_201_CREATED,
        )


# ─────────────────────────────────────────────
# 2. Login View
# ─────────────────────────────────────────────

class LoginView(APIView):
    """
    POST /api/accounts/login/
    Validates credentials and returns an auth token.
    No authentication required — the user is proving who they are.
    """

    permission_classes = [AllowAny]

    def post(self, request):
        # 1. Validate the incoming email + password fields.
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]
        password = serializer.validated_data["password"]

        # 2. `authenticate()` is Django's built-in credential checker.
        #    It looks up the user by email, hashes the provided password,
        #    and compares it to the stored hash.
        #    Returns the User object on success, or None on failure.
        user = authenticate(request, username=email, password=password)

        # 3. If credentials are wrong, return 401 Unauthorized.
        if user is None:
            return Response(
                {"detail": "Invalid email or password."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        # 4. Credentials are correct — get or create a token for this user.
        token, _ = Token.objects.get_or_create(user=user)

        # 5. Return the token and basic user info.
        return Response(
            {
                "token": token.key,
                "user": {
                    "id": user.id,
                    "email": user.email,
                    "username": user.username,
                },
            },
            status=status.HTTP_200_OK,
        )


# ─────────────────────────────────────────────
# 3. Profile View
# ─────────────────────────────────────────────

class ProfileView(APIView):
    """
    GET  /api/accounts/profile/  → returns the logged-in user's profile
    PUT  /api/accounts/profile/  → updates bio or avatar
    IsAuthenticated → only users with a valid token can access this.
    """

    # IsAuthenticated → DRF checks the Authorization header for a valid token.
    # If no token (or an invalid one) is sent, DRF returns 401 automatically.
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # `request.user` is automatically populated by DRF's authentication
        # system. It reads the token from the Authorization header and finds
        # the matching User from the database.
        serializer = UserProfileSerializer(request.user)

        # No `data=` here — we're reading, not writing.
        # Serializer converts the User object → Python dict → JSON response.
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request):
        # `instance=request.user` → the object we want to UPDATE.
        # `data=request.data`     → the new values coming from the client.
        # `partial=True`          → allows updating only some fields (PATCH-style).
        #                           Without this, all non-read-only fields would
        #                           be required in every request.
        serializer = UserProfileSerializer(
            instance=request.user,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(serializer.data, status=status.HTTP_200_OK)
