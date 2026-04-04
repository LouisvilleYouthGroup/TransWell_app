/* ===================================================================
   TransWell — Admin Notifications Portal JS
   =================================================================== */
(function () {
    'use strict';

    const API_BASE = '/api/admin/notifications/';
    const USER_SEARCH_API = '/api/users/';

    let selectedAudience = 'all';
    let selectedRecipientIds = [];
    let searchTimeout = null;

    // ── Helpers ──────────────────────────────────────────────────────
    function getCookie(name) {
        const v = document.cookie.match('(^|;)\\s*' + name + '\\s*=\\s*([^;]+)');
        return v ? v.pop() : '';
    }

    function getAuthHeaders() {
        const headers = { 'Content-Type': 'application/json' };
        const csrf = getCookie('csrftoken');
        if (csrf) headers['X-CSRFToken'] = csrf;
        // Try token auth from sessionStorage
        const token = sessionStorage.getItem('auth_token') || localStorage.getItem('auth_token');
        if (token) headers['Authorization'] = 'Token ' + token;
        return headers;
    }

    async function apiFetch(url, opts = {}) {
        opts.headers = { ...getAuthHeaders(), ...(opts.headers || {}) };
        opts.credentials = 'include';
        const resp = await fetch(url, opts);
        if (!resp.ok) {
            const text = await resp.text();
            throw new Error(text || resp.statusText);
        }
        return resp.json();
    }

    // ── Toast ────────────────────────────────────────────────────────
    function showToast(message, type) {
        const el = document.getElementById('toast');
        el.textContent = message;
        el.className = 'an-toast ' + type;
        el.style.display = 'block';
        setTimeout(() => { el.style.display = 'none'; }, 4000);
    }

    // ── Load Audience Cards ──────────────────────────────────────────
    async function loadAudienceCards() {
        const grid = document.getElementById('audience-grid');
        try {
            const types = await apiFetch(API_BASE + 'user-types/');
            let html = '';
            types.forEach(function (t) {
                html += '<div class="an-audience-card' + (t.value === 'all' ? ' selected' : '') + '" data-audience="' + t.value + '">'
                    + '<div class="an-audience-label">' + escapeHtml(t.label) + '</div>'
                    + '<div class="an-audience-count">' + t.count + '</div>'
                    + '<div class="an-audience-sub">user(s)</div>'
                    + '</div>';
            });
            // Add "Custom" card
            html += '<div class="an-audience-card" data-audience="custom">'
                + '<div class="an-audience-label">Custom List</div>'
                + '<div class="an-audience-count">&mdash;</div>'
                + '<div class="an-audience-sub">select individually</div>'
                + '</div>';
            grid.innerHTML = html;

            // Bind click
            grid.querySelectorAll('.an-audience-card').forEach(function (card) {
                card.addEventListener('click', function () {
                    grid.querySelectorAll('.an-audience-card').forEach(function (c) { c.classList.remove('selected'); });
                    card.classList.add('selected');
                    selectedAudience = card.dataset.audience;
                    document.getElementById('custom-recipients-field').style.display =
                        selectedAudience === 'custom' ? '' : 'none';
                    hidePreview();
                });
            });
        } catch (err) {
            grid.innerHTML = '<span style="color:#ef4444;">Failed to load user types.</span>';
        }
    }

    // ── Preview ──────────────────────────────────────────────────────
    function hidePreview() {
        document.getElementById('preview-banner').style.display = 'none';
    }

    async function previewRecipients() {
        const body = { audience: selectedAudience };
        if (selectedAudience === 'custom') {
            body.recipient_ids = selectedRecipientIds;
        }
        try {
            const data = await apiFetch(API_BASE + 'preview/', {
                method: 'POST',
                body: JSON.stringify(body),
            });
            document.getElementById('preview-count').textContent = data.count;
            document.getElementById('preview-banner').style.display = 'flex';
        } catch (err) {
            showToast('Preview failed: ' + err.message, 'error');
        }
    }

    // ── Custom User Search ───────────────────────────────────────────
    function setupCustomSearch() {
        const input = document.getElementById('custom-search');
        const resultsEl = document.getElementById('custom-search-results');

        input.addEventListener('input', function () {
            clearTimeout(searchTimeout);
            const q = input.value.trim();
            if (q.length < 2) {
                resultsEl.style.display = 'none';
                return;
            }
            searchTimeout = setTimeout(async function () {
                try {
                    const data = await apiFetch(USER_SEARCH_API + '?search=' + encodeURIComponent(q));
                    const users = Array.isArray(data) ? data : (data.results || []);
                    if (!users.length) {
                        resultsEl.innerHTML = '<div class="an-search-item" style="color:var(--tcky-text-secondary);">No users found</div>';
                    } else {
                        resultsEl.innerHTML = users.map(function (u) {
                            const already = selectedRecipientIds.includes(u.id);
                            return '<div class="an-search-item' + (already ? ' already' : '') + '" data-id="' + u.id + '" data-username="' + escapeAttr(u.username) + '">'
                                + '<span>' + escapeHtml(u.username) + '</span>'
                                + '<span class="an-search-item-type">' + escapeHtml(u.user_type || 'user') + '</span>'
                                + '</div>';
                        }).join('');

                        resultsEl.querySelectorAll('.an-search-item[data-id]').forEach(function (item) {
                            item.addEventListener('click', function () {
                                const id = parseInt(item.dataset.id, 10);
                                const username = item.dataset.username;
                                if (!selectedRecipientIds.includes(id)) {
                                    selectedRecipientIds.push(id);
                                    renderPills();
                                }
                                resultsEl.style.display = 'none';
                                input.value = '';
                            });
                        });
                    }
                    resultsEl.style.display = '';
                } catch (err) {
                    resultsEl.innerHTML = '<div class="an-search-item" style="color:#ef4444;">Search error</div>';
                    resultsEl.style.display = '';
                }
            }, 300);
        });

        // Close results on outside click
        document.addEventListener('click', function (e) {
            if (!e.target.closest('#custom-recipients-field')) {
                resultsEl.style.display = 'none';
            }
        });
    }

    function renderPills() {
        const el = document.getElementById('selected-recipients');
        el.innerHTML = selectedRecipientIds.map(function (id, i) {
            return '<span class="an-pill" data-index="' + i + '">'
                + 'User #' + id
                + '<span class="an-pill-remove" data-id="' + id + '">&times;</span>'
                + '</span>';
        }).join('');

        el.querySelectorAll('.an-pill-remove').forEach(function (btn) {
            btn.addEventListener('click', function () {
                const rid = parseInt(btn.dataset.id, 10);
                selectedRecipientIds = selectedRecipientIds.filter(function (x) { return x !== rid; });
                renderPills();
            });
        });
    }

    // ── Send Notification ────────────────────────────────────────────
    async function sendNotification(e) {
        e.preventDefault();

        const title = document.getElementById('notif-title').value.trim();
        const body = document.getElementById('notif-body').value.trim();
        const priority = document.querySelector('input[name="priority"]:checked').value;

        if (!title || !body) {
            showToast('Title and message are required.', 'error');
            return;
        }

        if (selectedAudience === 'custom' && selectedRecipientIds.length === 0) {
            showToast('Select at least one recipient for custom audience.', 'error');
            return;
        }

        const btn = document.getElementById('btn-send');
        btn.disabled = true;
        btn.textContent = 'Sending…';

        const payload = { title: title, body: body, priority: priority, audience: selectedAudience };
        if (selectedAudience === 'custom') {
            payload.recipient_ids = selectedRecipientIds;
        }

        try {
            await apiFetch(API_BASE, {
                method: 'POST',
                body: JSON.stringify(payload),
            });
            showToast('Notification sent successfully!', 'success');
            // Reset form
            document.getElementById('notification-form').reset();
            selectedRecipientIds = [];
            renderPills();
            hidePreview();
            loadHistory();
        } catch (err) {
            showToast('Send failed: ' + err.message, 'error');
        } finally {
            btn.disabled = false;
            btn.textContent = 'Send Notification';
        }
    }

    // ── Load History ─────────────────────────────────────────────────
    async function loadHistory() {
        const list = document.getElementById('history-list');
        const loading = document.getElementById('history-loading');
        const empty = document.getElementById('no-history');

        try {
            const data = await apiFetch(API_BASE);
            const items = Array.isArray(data) ? data : (data.results || []);
            if (loading) loading.style.display = 'none';

            if (!items.length) {
                list.innerHTML = '';
                empty.style.display = '';
                return;
            }
            empty.style.display = 'none';

            list.innerHTML = items.map(function (n) {
                const date = new Date(n.created_at).toLocaleString();
                return '<div class="an-history-card">'
                    + '<div class="an-history-header">'
                    + '  <span class="an-history-title">' + escapeHtml(n.title) + '</span>'
                    + '  <div class="an-history-meta">'
                    + '    <span class="an-badge an-badge-audience">' + escapeHtml(n.audience) + '</span>'
                    + '    <span class="an-badge an-badge-priority-' + n.priority + '">' + n.priority + '</span>'
                    + '  </div>'
                    + '</div>'
                    + '<div class="an-history-body">' + escapeHtml(truncate(n.body, 200)) + '</div>'
                    + '<div class="an-history-stats">'
                    + '  <span class="an-history-stat">Sent to <strong>' + (n.recipient_count || 0) + '</strong></span>'
                    + '  <span class="an-history-stat">Read by <strong>' + (n.read_count || 0) + '</strong></span>'
                    + '  <span class="an-history-stat">' + date + '</span>'
                    + '</div>'
                    + '</div>';
            }).join('');
        } catch (err) {
            if (loading) loading.style.display = 'none';
            list.innerHTML = '<span style="color:#ef4444;">Failed to load history.</span>';
        }
    }

    // ── Util ─────────────────────────────────────────────────────────
    function escapeHtml(str) {
        var div = document.createElement('div');
        div.appendChild(document.createTextNode(str || ''));
        return div.innerHTML;
    }

    function escapeAttr(str) {
        return (str || '').replace(/"/g, '&quot;').replace(/'/g, '&#39;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
    }

    function truncate(str, max) {
        if (!str) return '';
        return str.length > max ? str.substring(0, max) + '…' : str;
    }

    // ── Init ─────────────────────────────────────────────────────────
    document.addEventListener('DOMContentLoaded', function () {
        loadAudienceCards();
        loadHistory();
        setupCustomSearch();

        document.getElementById('btn-preview').addEventListener('click', previewRecipients);
        document.getElementById('notification-form').addEventListener('submit', sendNotification);
    });
})();
