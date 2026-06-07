/**
 * auth.js — Shared authentication helpers
 *
 * Relies on DRF Token authentication.
 * Backend runs at http://localhost:8000
 * Token is stored in localStorage as "authToken".
 */

const API_BASE = 'http://localhost:8000';

/* ── Token helpers ──────────────────────────────── */
function getToken()          { return localStorage.getItem('authToken'); }
function setToken(token)     { localStorage.setItem('authToken', token); }
function clearToken()        { localStorage.removeItem('authToken'); }

/* ── Build auth header ──────────────────────────── */
function authHeaders(extra = {}) {
    const headers = { 'Content-Type': 'application/json', ...extra };
    const token = getToken();
    if (token) headers['Authorization'] = `Token ${token}`;
    return headers;
}

/* ────────────────────────────────────────────────
   getUser()
   Returns the logged-in user object from the API,
   or null if not authenticated.
   ──────────────────────────────────────────────── */
async function getUser() {
    const token = getToken();
    if (!token) return null;

    try {
        const res = await fetch(`${API_BASE}/api/accounts/profile/`, {
            method: 'GET',
            headers: authHeaders(),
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
   Clears the stored token and redirects to login.
   ──────────────────────────────────────────────── */
function logout() {
    clearToken();
    window.location.href = 'login.html';
}
