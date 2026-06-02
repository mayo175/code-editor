# Django Accounts App — Learning Notes

A running explanation of every concept used as we build this app,
written for someone learning Django for the first time.

---

## Table of Contents

1. [models.py](#1-modelspy)
2. [serializers.py](#2-serializerspy)
3. [views.py](#3-viewspy) ← coming soon
4. [urls.py](#4-urlspy) ← coming soon

---

## 1. models.py

### What is a Model?

In Django, **one Python class = one database table**.
You never write raw SQL. Django's ORM (Object-Relational Mapper)
translates your Python classes into SQL for you.

```
Python class  →  Django ORM  →  SQL table in the database
```

---

### Why `AbstractUser` instead of starting from scratch?

```python
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    ...
```

Django ships with a built-in `User` model that already has:
`username`, `email`, `password`, `first_name`, `last_name`,
`is_staff`, `is_active`, `date_joined`, and more.

`AbstractUser` is the **base class** for all of that.
By inheriting from it (`class User(AbstractUser)`) we get
all those fields for free and only need to add what's extra.

---

### Fields — the columns of your table

#### `EmailField`
```python
email = models.EmailField(unique=True)
```
- A text field that also validates the email format.
- `unique=True` → adds a database constraint: no two rows can share
  the same email. This is what lets us log in by email.

#### `TextField`
```python
bio = models.TextField(blank=True, null=True)
```
- For long, unbounded text (no character limit).
  Compare with `CharField` which needs a `max_length`.
- `blank=True` → the **form / serializer** won't complain if empty.
- `null=True` → the **database column** can store `NULL` (nothing).
- You need **both** for a truly optional text field.

#### `ImageField`
```python
avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
```
- Stores the **path** to an image file in the database,
  and handles the actual file upload to disk.
- `upload_to="avatars/"` → files land in `MEDIA_ROOT/avatars/`.
- Requires the `Pillow` library to be installed.

---

### Changing the login field

```python
USERNAME_FIELD = "email"
REQUIRED_FIELDS = ["username"]
```

By default Django logs users in by `username`.
`USERNAME_FIELD = "email"` tells Django to use `email` instead.
`REQUIRED_FIELDS` is a list of extra fields that `createsuperuser`
prompts for (email is automatic since it's the `USERNAME_FIELD`).

---

### `__str__` — the "display name" of an object

```python
def __str__(self):
    return self.email
```

A standard Python "dunder" (double-underscore) method.
Whenever Django needs to turn a `User` object into a string
(e.g. in the admin panel, or `print(user)`), it calls `__str__`.
Without it you'd see something useless like `<User object (3)>`.

---

### The settings.py connection

After creating a custom User model you **must** add this to `settings.py`:

```python
AUTH_USER_MODEL = "accounts.User"
```

This must be done **before** your first migration.
If you run migrations without it, Django creates the default User table
and it becomes very painful to switch later.

You also need `accounts` in `INSTALLED_APPS` or Django won't
even know the app exists:

```python
INSTALLED_APPS = [
    ...
    'rest_framework',
    'accounts',        # ← our app
]
```

---

## 2. serializers.py

### What is a Serializer?

A **translator** that sits between your database and the outside world.

```
HTTP Request (JSON)  →  Serializer  →  Python object  →  Database
Database             →  Python object  →  Serializer  →  HTTP Response (JSON)
```

Django models deal in Python objects. The internet speaks JSON.
Serializers convert between them — and also **validate** incoming data.

---

### `get_user_model()` — the right way to reference User

```python
from django.contrib.auth import get_user_model
User = get_user_model()
```

Why not `from accounts.models import User`?
Because `get_user_model()` reads the `AUTH_USER_MODEL` setting.
It's the **Django-approved way** to reference the active User model,
and it prevents circular import problems.

---

### `ModelSerializer` — the magic base class

```python
class RegisterSerializer(serializers.ModelSerializer):
```

`ModelSerializer` automatically:
- Reads your model's fields and generates serializer fields for you.
- Knows how to call `.save()` to create/update database records.

You just configure it via the inner `Meta` class.

---

### The `Meta` inner class

```python
class Meta:
    model = User
    fields = ["id", "email", "username", "password", "password2"]
```

Every `ModelSerializer` needs a `Meta` class — it's the configuration.
- `model` → which database table to work with.
- `fields` → a whitelist of what's exposed. Only these fields are
  accepted as input or included in responses.
- Avoid `fields = "__all__"` in production — it exposes everything.

---

### `write_only` vs `read_only`

| Option | Meaning |
|--------|---------|
| `write_only=True` | Accepted **in** (request body), **never** sent **out** (response). Use for passwords. |
| `read_only=True` | Sent **out** (response), **never** accepted **in** (request). Use for `id`, timestamps. |
| neither | Goes both directions. |

```python
password = serializers.CharField(write_only=True, min_length=8)
```

---

### `validate()` — cross-field validation

```python
def validate(self, data):
    if data["password"] != data["password2"]:
        raise serializers.ValidationError({"password": "Passwords do not match."})
    return data
```

DRF runs validation in layers:
1. **Field-level** — is this a valid email? is the string long enough?
2. **Object-level (`validate()`)** — checks involving multiple fields together.

Always `return data` at the end — that dict continues to `create()`.
A `ValidationError` automatically becomes a `400 Bad Request` response.

---

### `create()` — why not just `.save()`?

```python
user = User.objects.create_user(
    email=..., username=..., password=...
)
```

`User.objects.create()` would store the password as **plain text** — a
security disaster. `create_user()` calls Django's password hasher,
turning `"mypassword"` into something like `pbkdf2_sha256$720000$...`
in the database.

**Rule: Never store plain-text passwords. Always use `create_user()`.**

`validated_data.pop("password2")` removes the confirmation field
before passing data to the model — it's not a real model field.

---

### `read_only_fields` in Meta

```python
class Meta:
    model = User
    fields = ["id", "email", "username", "bio", "avatar"]
    read_only_fields = ["id", "email"]
```

A shortcut to make multiple fields read-only at once.
Here we prevent users from changing their `email` or `id` through
the profile update endpoint.

---

## 3. views.py

### What is a View?

A **view** is the function (or class) that receives an HTTP request and returns an HTTP response.
It's the brain of your API — it decides what to do with the data.

```
Request → urls.py → View → Serializer → Model → Database
                  ↑
           (you write this)
```

---

### `APIView` — the DRF base class

```python
from rest_framework.views import APIView

class RegisterView(APIView):
    def post(self, request):
        ...
```

DRF's `APIView` is the foundation for all class-based views. Compared to Django's
plain `View`, it automatically:
- Parses the incoming JSON body into `request.data` (no manual parsing needed)
- Returns `Response` objects that get serialized to JSON
- Enforces authentication and permissions **before** your code even runs
- Handles method routing: `def get()`, `def post()`, `def put()` etc.

---

### `permission_classes` — who can access the endpoint?

```python
from rest_framework.permissions import AllowAny, IsAuthenticated

class RegisterView(APIView):
    permission_classes = [AllowAny]   # public

class ProfileView(APIView):
    permission_classes = [IsAuthenticated]  # token required
```

| Permission | Meaning |
|---|---|
| `AllowAny` | Anyone can call this — no token needed (used for register, login) |
| `IsAuthenticated` | Must send a valid token — otherwise DRF returns 401 automatically |

By default (because of `REST_FRAMEWORK` settings in `settings.py`) every view
requires authentication. We override this per-view with `permission_classes`.

---

### `serializer.is_valid(raise_exception=True)`

```python
serializer = RegisterSerializer(data=request.data)
serializer.is_valid(raise_exception=True)
```

- Runs all field-level and object-level validation we defined in the serializer.
- `raise_exception=True` is a shortcut: if validation fails, DRF automatically
  returns a `400 Bad Request` response with the error details.
- Without it, you'd have to manually check `if not serializer.is_valid(): return Response(...)`.

---

### `authenticate()` — Django's credential checker

```python
from django.contrib.auth import authenticate

user = authenticate(request, username=email, password=password)
```

- Looks up the user by `email` (because we set `USERNAME_FIELD = "email"` in our model).
- Hashes the provided password and compares it to the stored hash in the database.
- Returns the `User` object if the credentials are correct, or `None` if they are wrong.
- **Never compare passwords manually** — always use `authenticate()`.

---

### `Token.objects.get_or_create(user=user)`

```python
from rest_framework.authtoken.models import Token

token, created = Token.objects.get_or_create(user=user)
```

- Creates a unique random token string for the user and saves it to the `authtoken_token` table.
- If a token already exists for this user, it just returns it (`get_or_create` never duplicates).
- The `_` in `token, _ = ...` discards the `created` boolean since we don't need it.
- The client stores this token and sends it with every future request in the header:
  ```
  Authorization: Token 9944b09199c62bcf9418ad846dd0e4bbdfc6ee4f
  ```

---

### `request.user` — automatically set by DRF

```python
def get(self, request):
    serializer = UserProfileSerializer(request.user)
```

For protected endpoints (those with `IsAuthenticated`), DRF reads the
`Authorization: Token <key>` header automatically, looks up the matching row
in the token table, and sets `request.user` to the corresponding `User` object.
You never look up the user manually.

---

### Reading vs. Writing with a Serializer

```python
# READING (GET) — convert a User object → JSON
serializer = UserProfileSerializer(request.user)
return Response(serializer.data)

# WRITING (PUT) — validate incoming JSON → update User object
serializer = UserProfileSerializer(
    instance=request.user,   # the object to update
    data=request.data,       # the new values from the client
    partial=True,            # allow updating only some fields
)
serializer.is_valid(raise_exception=True)
serializer.save()
```

`partial=True` is critical for profile updates — without it, every non-read-only
field would be required in the request body. With it, the client can send just
`{ "bio": "Hello" }` without touching `username` or `avatar`.

---

### HTTP Status Codes used

| Code | Constant | Meaning |
|---|---|---|
| `200` | `HTTP_200_OK` | Success (login, profile get/update) |
| `201` | `HTTP_201_CREATED` | New resource created (register) |
| `400` | (auto) | Validation failed |
| `401` | `HTTP_401_UNAUTHORIZED` | Wrong credentials or missing token |

---

## 4. urls.py

### Two Layers of URL Configuration

Django uses a **two-layer URL system**:

```
core/urls.py          ← Project root: decides which APP handles the request
accounts/urls.py      ← App level: decides which VIEW inside that app handles it
```

This keeps each app self-contained. The `accounts` app owns its own URL definitions
and doesn't need to know about the overall project structure.

---

### `core/urls.py` — the root router

```python
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/accounts/", include("accounts.urls")),
]
```

- `include("accounts.urls")` delegates everything starting with `api/accounts/`
  to the `accounts` app's own `urls.py`.
- The prefix `api/accounts/` is prepended to all account URLs.

---

### `accounts/urls.py` — the app router

```python
from django.urls import path
from .views import LoginView, ProfileView, RegisterView

urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("login/",    LoginView.as_view(),    name="login"),
    path("profile/",  ProfileView.as_view(),  name="profile"),
]
```

- `.as_view()` converts a class-based view into a callable function Django can use.
  You never call view classes directly — always `.as_view()`.
- `name="register"` is optional but useful — it lets you reference this URL by name
  instead of hardcoding the path string everywhere (e.g. `reverse("register")`).

---

### Final URL Map

Combining both layers:

| Method | Full URL | View | Auth required? |
|---|---|---|---|
| `POST` | `/api/accounts/register/` | `RegisterView` | ❌ No |
| `POST` | `/api/accounts/login/`    | `LoginView`    | ❌ No |
| `GET`  | `/api/accounts/profile/`  | `ProfileView`  | ✅ Yes |
| `PUT`  | `/api/accounts/profile/`  | `ProfileView`  | ✅ Yes |

---

### `REST_FRAMEWORK` settings (in `settings.py`)

```python
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.TokenAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
}
```

- `DEFAULT_AUTHENTICATION_CLASSES` → how DRF reads identity from the request.
  `TokenAuthentication` reads the `Authorization: Token <key>` header.
  `SessionAuthentication` lets the Django browsable API work in the browser.
- `DEFAULT_PERMISSION_CLASSES` → the global default. Every view requires a token
  unless it explicitly sets `permission_classes = [AllowAny]`.
- `rest_framework.authtoken` must be in `INSTALLED_APPS` because it owns the
  `Token` database table (run `migrate` after adding it).
