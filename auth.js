/**
 * auth.js — Shared authentication helpers
 *
 * Relies on Django's session-based (cookie) auth.
 * Backend runs at http://localhost:8000
 */

const API_BASE = 'http://localhost:8000';

/* ────────────────────────────────────────────────
   getCsrfToken()
   Fetches a CSRF cookie from Django's /api/auth/csrf/
   endpoint and returns the token string.
   ──────────────────────────────────────────────── */
async function getCsrfToken() {
    try {
        await fetch(`${API_BASE}/api/auth/csrf/`, {
            method: 'GET',
            credentials: 'include',
        });
    } catch (_) {
        // Ignore — the cookie may already exist
    }

    // Read the csrftoken cookie Django sets
    const match = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
    return match ? match[1] : '';
}

/* ────────────────────────────────────────────────
   getUser()
   Returns the logged-in user object from the API,
   or null if not authenticated.
   ──────────────────────────────────────────────── */
async function getUser() {
    try {
        const res = await fetch(`${API_BASE}/api/auth/user/`, {
            method: 'GET',
            credentials: 'include',
        });
        if (res.ok) return await res.json();
    } catch (_) {}
    return null;
}

/* ────────────────────────────────────────────────
   checkAuth(options)
   Checks whether the user is logged in.

   Options:
     redirectIfAuthenticated: boolean
       — If true, redirects to dashboard.html when
         already logged in (used on login/signup pages).
       — If false/omitted, redirects to login.html when
         NOT logged in (used on protected pages).

   Returns the user object when authenticated, or null.
   ──────────────────────────────────────────────── */
async function checkAuth(options = {}) {
    const user = await getUser();

    if (options.redirectIfAuthenticated) {
        // Called from login/signup — redirect away if already authed
        if (user) {
            window.location.href = 'dashboard.html';
        }
        return user;
    }

    // Called from a protected page — redirect to login if not authed
    if (!user) {
        window.location.href = 'login.html';
        return null;
    }

    return user;
}

/* ────────────────────────────────────────────────
   logout()
   Calls the logout API endpoint and redirects the
   user to login.html.
   ──────────────────────────────────────────────── */
async function logout() {
    try {
        const csrfToken = await getCsrfToken();
        await fetch(`${API_BASE}/api/auth/logout/`, {
            method: 'POST',
            credentials: 'include',
            headers: {
                'X-CSRFToken': csrfToken,
            },
        });
    } catch (_) {
        // Always redirect regardless of errors
    }
    window.location.href = 'login.html';
}
