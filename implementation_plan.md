# Add User Accounts & Saved Projects to Code Editor

Add a Django backend with email+password authentication and a database storage system so users can sign up, log in, save their code, and retrieve it later.

**Stack**: Existing HTML/CSS/JS frontend → Django + DRF backend (SQLite) → REST API

## Architecture Overview

```mermaid
graph LR
    A["Frontend<br/>(HTML/CSS/JS)"] -->|"fetch() API calls"| B["Django Backend<br/>(REST API)"]
    B --> C["SQLite Database"]
    B --> D["Django Auth<br/>(email + password)"]
    
    subgraph "Frontend Pages"
        E["login.html"]
        F["signup.html"]
        G["dashboard.html"]
        H["index.html (editor)"]
    end
    
    subgraph "Django Apps"
        I["accounts app"]
        J["projects app"]
    end
```

## User Flow

```mermaid
flowchart TD
    A["User visits site"] --> B{"Logged in?"}
    B -->|No| C["login.html / signup.html"]
    C --> D["Authenticate via API"]
    D --> E["dashboard.html"]
    B -->|Yes| E
    E --> F["See list of saved projects"]
    F --> G{"Action?"}
    G -->|"New Project"| H["Open editor with empty fields"]
    G -->|"Open Project"| I["Open editor with loaded code"]
    G -->|"Delete Project"| J["Delete from DB"]
    H --> K["Edit code in editor"]
    I --> K
    K --> L["Click Save → POST to API"]
    L --> M["Code stored in SQLite"]
```

---

## Proposed Changes

### Phase 1: Django Backend Setup

#### [NEW] `backend/` — Django project

Set up the Django project inside `m:\codeEditor\backend\`:

```
m:\codeEditor\
├── index.html, style.css, script.js     (existing, will be modified)
├── login.html                            (NEW)
├── signup.html                           (NEW)
├── dashboard.html                        (NEW)
├── auth.js                               (NEW)
├── projects.js                           (NEW)
│
└── backend/                              (NEW - entire Django project)
    ├── manage.py
    ├── requirements.txt
    ├── config/
    │   ├── __init__.py
    │   ├── settings.py
    │   ├── urls.py
    │   └── wsgi.py
    ├── accounts/
    │   ├── __init__.py
    │   ├── models.py
    │   ├── serializers.py
    │   ├── views.py
    │   └── urls.py
    └── projects/
        ├── __init__.py
        ├── models.py
        ├── serializers.py
        ├── views.py
        └── urls.py
```

**Dependencies** (`requirements.txt`):
- `django` — web framework
- `djangorestframework` — REST API
- `django-cors-headers` — allow frontend to call API from a different port

---

### Phase 2: Accounts App (Authentication)

#### [NEW] `backend/accounts/models.py`
- Use Django's built-in `User` model (no custom model needed for email+password)

#### [NEW] `backend/accounts/serializers.py`
- `RegisterSerializer` — validates email, password, creates user
- `LoginSerializer` — validates credentials, returns auth token
- `UserSerializer` — returns user info (id, email)

#### [NEW] `backend/accounts/views.py`
Three API endpoints:
| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/auth/register/` | POST | Create a new account |
| `/api/auth/login/` | POST | Log in, receive session cookie |
| `/api/auth/logout/` | POST | Log out, clear session |
| `/api/auth/user/` | GET | Get current logged-in user info |

We'll use **Django's session authentication** (cookie-based) — simplest approach, no need for JWT tokens.

---

### Phase 3: Projects App (Code Storage)

#### [NEW] `backend/projects/models.py`

```python
class Project(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='projects')
    name = models.CharField(max_length=200, default='Untitled')
    html_code = models.TextField(blank=True, default='')
    css_code = models.TextField(blank=True, default='')
    js_code = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
```

#### [NEW] `backend/projects/views.py`

REST API endpoints:
| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/projects/` | GET | List all projects for logged-in user |
| `/api/projects/` | POST | Create a new project |
| `/api/projects/{id}/` | GET | Get a specific project's code |
| `/api/projects/{id}/` | PUT | Update (save) a project |
| `/api/projects/{id}/` | DELETE | Delete a project |

All endpoints are **protected** — only accessible when logged in, and users can only see/edit their own projects.

---

### Phase 4: Frontend — Auth Pages

#### [NEW] [login.html](file:///m:/codeEditor/login.html)
- Clean, modern login form (email + password)
- "Don't have an account? Sign up" link
- Calls `POST /api/auth/login/` via fetch()
- On success → redirect to `dashboard.html`

#### [NEW] [signup.html](file:///m:/codeEditor/signup.html)
- Registration form (email + password + confirm password)
- "Already have an account? Log in" link
- Calls `POST /api/auth/register/` via fetch()
- On success → redirect to `login.html`

#### [NEW] [auth.js](file:///m:/codeEditor/auth.js)
- Shared authentication helper functions
- `checkAuth()` — check if user is logged in, redirect to login if not
- `logout()` — call logout API + redirect
- `getCsrfToken()` — get Django CSRF token for POST requests

---

### Phase 5: Frontend — Dashboard

#### [NEW] [dashboard.html](file:///m:/codeEditor/dashboard.html)
- Shows logged-in user's email + logout button
- "New Project" button → opens editor with empty fields
- List/grid of saved projects, each showing:
  - Project name
  - Last modified date
  - Open / Delete buttons
- Styled to match the existing dark theme (using same CSS variables)

#### [NEW] [projects.js](file:///m:/codeEditor/projects.js)
- `loadProjects()` — fetch and display project list
- `deleteProject(id)` — delete with confirmation
- `createProject()` — redirect to editor with no project ID

---

### Phase 6: Frontend — Editor Modifications

#### [MODIFY] [index.html](file:///m:/codeEditor/index.html)
- Add a **top bar** with: project name input, Save button, Back to Dashboard link, Logout button
- Add hidden field to track current project ID
- Include `auth.js` and updated `script.js`

#### [MODIFY] [script.js](file:///m:/codeEditor/script.js)
- Add `saveProject()` — sends HTML/CSS/JS code to API
- Add `loadProject(id)` — fetches code from API and fills textareas
- Read project ID from URL params (`?id=123`)
- On page load: if project ID exists, load it; otherwise start blank
- Keep existing `run()` function as-is

#### [MODIFY] [style.css](file:///m:/codeEditor/style.css)
- Add styles for login/signup forms
- Add styles for dashboard (project cards/list)
- Add styles for editor top bar (project name, save button)
- All using existing CSS variables for consistency

---

## User Review Required

> [!IMPORTANT]
> **Django will run on a separate port** (e.g., `localhost:8000`) while your frontend HTML files open directly in the browser or via a simple server (e.g., VS Code Live Server on `localhost:5500`). Django's CORS headers will allow this cross-origin setup.

> [!IMPORTANT]
> **Serving frontend files**: During development, you'll open your HTML files as usual (or via Live Server), and they'll call the Django API. For production, Django can also serve the frontend files directly — but we'll keep them separate for now.

## Open Questions

> [!IMPORTANT]
> **Auto-save**: Do you want the editor to auto-save periodically (e.g., every 30 seconds), or only save when the user clicks "Save"?

> [!IMPORTANT]
> **Project sharing**: For now, projects are private to each user. Do you want a "share" feature later (e.g., shareable public links)?

---

## Verification Plan

### Automated Tests
1. Run Django's built-in test server: `python manage.py runserver`
2. Test API endpoints using the browser or `curl`:
   - Register a new user
   - Log in
   - Create a project
   - List projects
   - Load a specific project
   - Update a project
   - Delete a project
   - Log out
3. Run `python manage.py test` for any Django unit tests

### Manual Verification
1. Open `signup.html` → create an account
2. Open `login.html` → log in
3. Verify redirect to `dashboard.html` → see empty project list
4. Click "New Project" → opens editor
5. Write some code → click Save → verify it saves
6. Go back to dashboard → see the project listed
7. Click the project → verify code loads correctly
8. Close browser → reopen → verify you're still logged in (session)
9. Log out → verify redirect to login page
