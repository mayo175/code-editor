/**
 * projects.js — Project list management helpers
 *
 * Depends on auth.js being loaded first (API_BASE, getCsrfToken).
 */

/* ────────────────────────────────────────────────
   loadProjects()
   Fetches all projects for the logged-in user and
   renders them into #projects-grid.
   ──────────────────────────────────────────────── */
async function loadProjects() {
    const grid    = document.getElementById('projects-grid');
    const empty   = document.getElementById('empty-state');
    const loading = document.getElementById('loading-state');

    loading.style.display = 'block';
    empty.style.display   = 'none';
    grid.innerHTML        = '';

    try {
        const res = await fetch(`${API_BASE}/api/projects/`, {
            method: 'GET',
            credentials: 'include',
        });

        if (!res.ok) throw new Error('Failed to fetch projects');

        const projects = await res.json();
        loading.style.display = 'none';

        if (projects.length === 0) {
            empty.style.display = 'flex';
            return;
        }

        projects.forEach(project => renderProjectCard(project));

    } catch (err) {
        loading.style.display = 'none';
        grid.innerHTML = `<p class="error-msg">Could not load projects. Is the backend running?</p>`;
    }
}

/* ────────────────────────────────────────────────
   renderProjectCard(project)
   Creates and appends a single project card to the grid.
   ──────────────────────────────────────────────── */
function renderProjectCard(project) {
    const grid = document.getElementById('projects-grid');

    const updated = new Date(project.updated_at).toLocaleDateString('en-US', {
        year: 'numeric', month: 'short', day: 'numeric'
    });

    const card = document.createElement('div');
    card.className = 'project-card';
    card.dataset.id = project.id;

    card.innerHTML = `
        <div class="card-body">
            <div class="card-icon">{ }</div>
            <div class="card-name">${escapeHtml(project.name)}</div>
            <div class="card-date">Updated ${updated}</div>
        </div>
        <div class="card-actions">
            <button class="btn-open"  onclick="openProject(${project.id})">Open</button>
            <button class="btn-delete" onclick="deleteProject(${project.id}, this)">Delete</button>
        </div>
    `;

    grid.appendChild(card);
}

/* ────────────────────────────────────────────────
   openProject(id)
   Navigates to the editor with the project ID in
   the URL query string.
   ──────────────────────────────────────────────── */
function openProject(id) {
    window.location.href = `index.html?id=${id}`;
}

/* ────────────────────────────────────────────────
   createProject()
   Navigates to the editor with no project ID —
   the editor will treat this as a new project.
   ──────────────────────────────────────────────── */
function createProject() {
    window.location.href = 'index.html';
}

/* ────────────────────────────────────────────────
   deleteProject(id, triggerEl)
   Shows an inline confirmation, then DELETEs the
   project via the API and removes its card.
   ──────────────────────────────────────────────── */
async function deleteProject(id, triggerEl) {
    // Replace button with confirm/cancel inline
    const card    = triggerEl.closest('.project-card');
    const actions = card.querySelector('.card-actions');

    actions.innerHTML = `
        <span class="confirm-text">Delete?</span>
        <button class="btn-confirm-delete" id="confirm-del-${id}">Yes</button>
        <button class="btn-cancel-delete"  id="cancel-del-${id}">No</button>
    `;

    document.getElementById(`confirm-del-${id}`).addEventListener('click', async () => {
        try {
            const csrfToken = await getCsrfToken();
            const res = await fetch(`${API_BASE}/api/projects/${id}/`, {
                method: 'DELETE',
                credentials: 'include',
                headers: { 'X-CSRFToken': csrfToken },
            });

            if (res.ok || res.status === 204) {
                card.classList.add('card-removing');
                card.addEventListener('animationend', () => {
                    card.remove();
                    // Show empty state if no cards remain
                    const grid  = document.getElementById('projects-grid');
                    const empty = document.getElementById('empty-state');
                    if (grid.children.length === 0) empty.style.display = 'flex';
                });
            } else {
                restoreDeleteButton(actions, id);
            }
        } catch (_) {
            restoreDeleteButton(actions, id);
        }
    });

    document.getElementById(`cancel-del-${id}`).addEventListener('click', () => {
        restoreDeleteButton(actions, id);
    });
}

function restoreDeleteButton(actions, id) {
    actions.innerHTML = `
        <button class="btn-open"   onclick="openProject(${id})">Open</button>
        <button class="btn-delete" onclick="deleteProject(${id}, this)">Delete</button>
    `;
}

/* ── Utility ── */
function escapeHtml(str) {
    const d = document.createElement('div');
    d.appendChild(document.createTextNode(str));
    return d.innerHTML;
}
