/**
 * script.js — Code editor logic
 *
 * Handles:
 *   - run()         : render HTML/CSS/JS into the preview iframe
 *   - loadProject() : fetch a saved project from the API and fill the textareas
 *   - saveProject() : POST/PUT the current code to the API
 *   - On-load       : check auth, read ?id= param, load or start fresh
 */

/* ── Live preview ───────────────────────────────── */
function run() {
    const html   = document.getElementById('html-code').value;
    const css    = document.getElementById('css-code').value;
    const js     = document.getElementById('js-code').value;
    const output = document.getElementById('output');

    output.contentDocument.body.innerHTML = html + '<style>' + css + '</style>';
    output.contentWindow.eval(js);
}

/* ── Save status helper ─────────────────────────── */
function setSaveStatus(msg, type) {
    const el = document.getElementById('save-status');
    el.textContent = msg;
    el.className   = 'save-status ' + (type || '');
}

/* ── Load a project from the API ────────────────── */
async function loadProject(id) {
    try {
        const res = await fetch(`${API_BASE}/api/projects/${id}/`, {
            method: 'GET',
            headers: authHeaders(),
        });

        if (!res.ok) {
            // Project not found or not owned by this user — start blank
            console.warn('Project not found, starting blank.');
            return;
        }

        const project = await res.json();

        document.getElementById('project-id').value   = project.id;
        document.getElementById('project-name').value = project.name || '';
        document.getElementById('html-code').value    = project.html_code || '';
        document.getElementById('css-code').value     = project.css_code  || '';
        document.getElementById('js-code').value      = project.js_code   || '';

        run(); // render immediately after loading
        setSaveStatus('');

    } catch (err) {
        console.error('Failed to load project:', err);
    }
}

/* ── Save (create or update) ────────────────────── */
async function saveProject() {
    const saveBtn = document.getElementById('save-btn');
    const id      = document.getElementById('project-id').value;
    const name    = document.getElementById('project-name').value.trim() || 'Untitled';
    const html    = document.getElementById('html-code').value;
    const css     = document.getElementById('css-code').value;
    const js      = document.getElementById('js-code').value;

    saveBtn.disabled = true;
    setSaveStatus('Saving…', 'saving');

    const payload = {
        name:      name,
        html_code: html,
        css_code:  css,
        js_code:   js,
    };

    try {
        const csrfToken = ''; // not needed with Token auth

        let res;
        if (id) {
            // Update existing project
            res = await fetch(`${API_BASE}/api/projects/${id}/`, {
                method: 'PUT',
                headers: authHeaders(),
                body: JSON.stringify(payload),
            });
        } else {
            // Create new project
            res = await fetch(`${API_BASE}/api/projects/`, {
                method: 'POST',
                headers: authHeaders(),
                body: JSON.stringify(payload),
            });
        }

        if (res.ok) {
            const data = await res.json();
            // Store the ID so subsequent saves use PUT
            document.getElementById('project-id').value   = data.id;
            document.getElementById('project-name').value = data.name;
            // Update URL to include the project ID without reloading
            const url = new URL(window.location.href);
            url.searchParams.set('id', data.id);
            window.history.replaceState(null, '', url.toString());

            setSaveStatus('Saved ✓', 'saved');
            setTimeout(() => setSaveStatus(''), 2500);
        } else {
            setSaveStatus('Save failed', 'error');
        }

    } catch (err) {
        setSaveStatus('No connection', 'error');
    } finally {
        saveBtn.disabled = false;
    }
}

/* ── On page load ───────────────────────────────── */
(async () => {
    // Redirect to login if not authenticated
    const user = await checkAuth();
    if (!user) return;

    // Check for ?id=<projectId> in URL
    const params = new URLSearchParams(window.location.search);
    const id     = params.get('id');

    if (id) {
        await loadProject(id);
    }
    // else: blank editor, ready for a new project
})();