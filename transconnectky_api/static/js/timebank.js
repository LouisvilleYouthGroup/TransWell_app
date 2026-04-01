/**
 * TransWell — Time Bank Marketplace JS
 *
 * Shared utilities + Marketplace listing page logic.
 * Talks to the existing DRF API endpoints.
 */
(function () {
  'use strict';

  // ── Config ──────────────────────────────────────────────────────────
  var API = '/api/';

  // Token is expected in localStorage (set at login by the mobile/web client)
  function authHeaders() {
    var token = localStorage.getItem('tcky_token') || '';
    var headers = { 'Content-Type': 'application/json' };
    if (token) headers['Authorization'] = 'Token ' + token;
    return headers;
  }

  // ── Helpers ─────────────────────────────────────────────────────────

  /**
   * Return a timebank badge HTML string.
   *   balanceMinutes: integer (positive = surplus, negative = deficit, 0 = neutral)
   *   opts.size: 'sm' (default) | 'lg'
   */
  function timebankBadgeHTML(balanceMinutes, opts) {
    opts = opts || {};
    var cls, label;

    if (balanceMinutes > 0) {
      cls = 'tcky-tb-badge-surplus';
      label = '+' + formatMinutes(balanceMinutes);
    } else if (balanceMinutes < 0) {
      cls = 'tcky-tb-badge-deficit';
      label = formatMinutes(balanceMinutes);
    } else {
      cls = 'tcky-tb-badge-neutral';
      label = '0 min';
    }

    var clockSVG =
      '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' +
      '<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>';

    return '<span class="tcky-tb-badge ' + cls + '">' + clockSVG + ' ' + label + '</span>';
  }

  /** Format minutes into a human-readable string like "+2h 30m" or "-45 min" */
  function formatMinutes(m) {
    var abs = Math.abs(m);
    var sign = m < 0 ? '-' : '+';
    if (abs >= 60) {
      var h = Math.floor(abs / 60);
      var rem = abs % 60;
      return sign + h + 'h' + (rem ? ' ' + rem + 'm' : '');
    }
    return sign + abs + ' min';
  }

  /** Format minutes for display (no sign) */
  function formatMinutesUnsigned(m) {
    var abs = Math.abs(m);
    if (abs >= 60) {
      var h = Math.floor(abs / 60);
      var rem = abs % 60;
      return h + 'h' + (rem ? ' ' + rem + 'm' : '');
    }
    return abs + ' min';
  }

  function formatDate(iso) {
    if (!iso) return '';
    var d = new Date(iso);
    return d.toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric' });
  }

  function escapeHTML(str) {
    var div = document.createElement('div');
    div.textContent = str || '';
    return div.innerHTML;
  }

  // Avatar helper — returns <img> or placeholder initial
  function avatarHTML(picUrl, username, size) {
    size = size || 40;
    if (picUrl) {
      return '<img class="tcky-listing-avatar" src="' + escapeHTML(picUrl) +
             '" alt="' + escapeHTML(username) + '" width="' + size + '" height="' + size + '">';
    }
    var initial = (username || '?')[0].toUpperCase();
    return '<div class="tcky-listing-avatar-placeholder" style="width:' + size +
           'px;height:' + size + 'px;font-size:' + Math.round(size * 0.4) + 'px;">' +
           escapeHTML(initial) + '</div>';
  }

  // ── API helpers ─────────────────────────────────────────────────────

  function apiFetch(path, opts) {
    opts = opts || {};
    return fetch(API + path, {
      method: opts.method || 'GET',
      headers: authHeaders(),
      body: opts.body ? JSON.stringify(opts.body) : undefined,
    }).then(function (res) {
      if (!res.ok) throw new Error('API ' + res.status);
      return res.json();
    });
  }

  // ── Expose shared utils globally ────────────────────────────────────
  window.TCKY = {
    API: API,
    apiFetch: apiFetch,
    timebankBadgeHTML: timebankBadgeHTML,
    formatMinutes: formatMinutes,
    formatMinutesUnsigned: formatMinutesUnsigned,
    formatDate: formatDate,
    escapeHTML: escapeHTML,
    avatarHTML: avatarHTML,
    authHeaders: authHeaders,
  };

  // ── Load nav wallet badge ───────────────────────────────────────────
  function loadNavWallet() {
    apiFetch('timebank/wallet/')
      .then(function (w) {
        var el = document.getElementById('nav-wallet');
        var badge = document.getElementById('nav-wallet-badge');
        if (el && badge) {
          badge.innerHTML = timebankBadgeHTML(w.balance_minutes);
          el.style.display = 'flex';
        }
      })
      .catch(function () { /* not logged in or no wallet — hide badge */ });
  }

  // ── Marketplace page logic ──────────────────────────────────────────
  var grid = document.getElementById('listings-grid');
  if (!grid) { loadNavWallet(); return; } // Not on marketplace page

  var loading = document.getElementById('listings-loading');
  var noListings = document.getElementById('no-listings');

  function buildListingCard(l) {
    var card = document.createElement('div');
    card.className = 'tcky-listing-card';
    card.setAttribute('data-id', l.id);

    var typeClass = l.type === 'offer' ? 'offer' : 'request';
    var statusClass = (l.status || 'open').replace(' ', '_');

    card.innerHTML =
      '<div class="tcky-listing-header">' +
        avatarHTML(l.creator_profile_pic, l.creator_username) +
        '<div class="tcky-listing-user-info">' +
          '<p class="tcky-listing-username">' +
            '<a href="/profile/' + l.creator + '/" style="color:inherit;text-decoration:none;">' +
              escapeHTML(l.creator_username) +
            '</a> ' +
            timebankBadgeHTML(l.creator_timebank_balance || 0) +
          '</p>' +
        '</div>' +
        '<span class="tcky-listing-type-tag ' + typeClass + '">' + escapeHTML(l.type) + '</span>' +
      '</div>' +
      '<h3 class="tcky-listing-title">' + escapeHTML(l.title) + '</h3>' +
      '<p class="tcky-listing-description">' + escapeHTML(l.description) + '</p>' +
      '<div class="tcky-listing-footer">' +
        '<span class="tcky-listing-minutes">' +
          '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg> ' +
          formatMinutesUnsigned(l.estimated_minutes) +
          (l.rate_mode === 'hourly' ? '/hr' : ' fixed') +
        '</span>' +
        '<span class="tcky-listing-status ' + statusClass + '">' + escapeHTML(l.status) + '</span>' +
      '</div>';

    card.addEventListener('click', function () { openListingModal(l); });
    return card;
  }

  function loadListings() {
    loading.style.display = '';
    noListings.style.display = 'none';

    // Clear existing cards (keep loading indicator)
    var cards = grid.querySelectorAll('.tcky-listing-card');
    for (var i = 0; i < cards.length; i++) cards[i].remove();

    var params = [];
    var typeVal = document.getElementById('filter-type').value;
    var statusVal = document.getElementById('filter-status').value;
    var catVal = document.getElementById('filter-category').value.trim();
    if (typeVal) params.push('type=' + encodeURIComponent(typeVal));
    if (statusVal) params.push('status=' + encodeURIComponent(statusVal));
    if (catVal) params.push('category=' + encodeURIComponent(catVal));

    var url = 'listings/' + (params.length ? '?' + params.join('&') : '');

    apiFetch(url)
      .then(function (data) {
        loading.style.display = 'none';
        var results = Array.isArray(data) ? data : (data.results || []);
        if (!results.length) {
          noListings.style.display = '';
          return;
        }
        results.forEach(function (l) {
          grid.appendChild(buildListingCard(l));
        });
      })
      .catch(function (err) {
        loading.innerHTML = '<p>Failed to load listings. Please try again.</p>';
        console.error(err);
      });
  }

  // ── Listing Detail Modal ────────────────────────────────────────────
  var overlay = document.getElementById('listing-modal-overlay');
  var modal = document.getElementById('listing-modal');
  var modalContent = document.getElementById('modal-content');
  var modalCloseBtn = document.getElementById('modal-close');

  function openListingModal(l) {
    var typeClass = l.type === 'offer' ? 'offer' : 'request';

    modalContent.innerHTML =
      '<div class="tcky-modal-header">' +
        '<div class="tcky-listing-header">' +
          avatarHTML(l.creator_profile_pic, l.creator_username, 48) +
          '<div class="tcky-listing-user-info">' +
            '<p class="tcky-listing-username">' +
              '<a href="/profile/' + l.creator + '/" style="color:inherit;text-decoration:none;">' +
                escapeHTML(l.creator_username) +
              '</a> ' +
              timebankBadgeHTML(l.creator_timebank_balance || 0) +
            '</p>' +
          '</div>' +
          '<span class="tcky-listing-type-tag ' + typeClass + '">' + escapeHTML(l.type) + '</span>' +
        '</div>' +
        '<h2 class="tcky-modal-title">' + escapeHTML(l.title) + '</h2>' +
        '<p class="tcky-modal-description">' + escapeHTML(l.description) + '</p>' +
      '</div>' +
      '<div class="tcky-modal-meta">' +
        '<div class="tcky-modal-meta-item">' +
          '<div class="tcky-modal-meta-label">Estimated Time</div>' +
          '<div class="tcky-modal-meta-value">' + formatMinutesUnsigned(l.estimated_minutes) + '</div>' +
        '</div>' +
        '<div class="tcky-modal-meta-item">' +
          '<div class="tcky-modal-meta-label">Rate Mode</div>' +
          '<div class="tcky-modal-meta-value" style="text-transform:capitalize">' + escapeHTML(l.rate_mode) + '</div>' +
        '</div>' +
        '<div class="tcky-modal-meta-item">' +
          '<div class="tcky-modal-meta-label">Category</div>' +
          '<div class="tcky-modal-meta-value">' + escapeHTML(l.category || 'General') + '</div>' +
        '</div>' +
        '<div class="tcky-modal-meta-item">' +
          '<div class="tcky-modal-meta-label">Status</div>' +
          '<div class="tcky-modal-meta-value" style="text-transform:capitalize">' + escapeHTML(l.status) + '</div>' +
        '</div>' +
      '</div>' +
      '<p style="font-size:13px;color:var(--tcky-text-secondary);">Posted ' + formatDate(l.created_at) + '</p>';

    overlay.classList.add('active');
  }

  function closeModal() {
    overlay.classList.remove('active');
  }

  if (modalCloseBtn) modalCloseBtn.addEventListener('click', closeModal);
  if (overlay) overlay.addEventListener('click', function (e) {
    if (e.target === overlay) closeModal();
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && overlay.classList.contains('active')) closeModal();
  });

  // ── Filter controls ─────────────────────────────────────────────────
  var btnFilter = document.getElementById('btn-filter');
  if (btnFilter) btnFilter.addEventListener('click', loadListings);

  // ── Init ────────────────────────────────────────────────────────────
  loadNavWallet();
  loadListings();

})();
