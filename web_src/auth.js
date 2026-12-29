/* Clausedrift (License Drift Watch) — accounts and watchlist. Free and open source (MIT).
 *
 * Two modes, decided by /assets/config.js (source: supabase-config.js):
 *  - configured: Supabase Auth (email+password) via supabase-js CDN,
 *    watchlist/alert prefs in Postgres under RLS (supabase/schema.sql).
 *  - local-only (anon-key placeholder untouched): no sign-in; watchlist and
 *    alert signup live in localStorage on this device and merge into
 *    the account on first sign-in once Supabase is configured.
 */
(function () {
  'use strict';

  var CFG = window.LDW_CONFIG || {};
  var CONFIGURED = !!(CFG.SUPABASE_URL && CFG.SUPABASE_ANON_KEY &&
    CFG.SUPABASE_URL.indexOf('YOUR_') !== 0 &&
    CFG.SUPABASE_ANON_KEY.indexOf('YOUR_') !== 0);
  var LIMITS = { free: 1000, indie: 1000, team: 1000 };
  var PLAN_LABEL = { free: 'Free', indie: 'Free', team: 'Free' };
  var LS_WATCH = 'ldw_watchlist_v1';
  var LS_ALERT_EMAIL = 'ldw_alert_email_v1';
  var LS_PREFS = 'ldw_alert_prefs_v1';

  var sb = null;            // supabase client, when configured
  var user = null;          // auth user or null
  var profile = null;       // ldw_profiles row or null
  var watchlist = [];       // current rows (DB or localStorage)
  var readyResolve;
  var ready = new Promise(function (r) { readyResolve = r; });

  // ------------------------------------------------------------ utilities
  function $(sel, root) { return (root || document).querySelector(sel); }
  function $all(sel, root) {
    return Array.prototype.slice.call((root || document).querySelectorAll(sel));
  }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function toast(msg) {
    var t = $('#ldw-toast');
    if (!t) {
      t = document.createElement('div');
      t.id = 'ldw-toast'; t.className = 'toast'; t.setAttribute('role', 'status');
      document.body.appendChild(t);
    }
    t.textContent = msg;
    t.classList.add('show');
    clearTimeout(t._h);
    t._h = setTimeout(function () { t.classList.remove('show'); }, 4200);
  }
  function safeNext() {
    var n = new URLSearchParams(location.search).get('next') || '';
    return (n.charAt(0) === '/' && n.charAt(1) !== '/') ? n : '/account.html';
  }
  function effectivePlan() {
    if (!profile) return 'free';
    if (profile.plan !== 'free' && profile.plan_expires_at &&
        new Date(profile.plan_expires_at) < new Date()) return 'free';
    return profile.plan || 'free';
  }
  function planRank(p) { return { free: 0, indie: 1, team: 2 }[p] || 0; }
  function hasPlan(p) { return !!user && planRank(effectivePlan()) >= planRank(p); }

  // ------------------------------------------------------- local storage
  function localWatch() {
    try { return JSON.parse(localStorage.getItem(LS_WATCH) || '[]'); }
    catch (e) { return []; }
  }
  function saveLocalWatch(rows) {
    try { localStorage.setItem(LS_WATCH, JSON.stringify(rows)); } catch (e) {}
  }
  function localPrefs() {
    try {
      return JSON.parse(localStorage.getItem(LS_PREFS) || '{}');
    } catch (e) { return {}; }
  }

  // ------------------------------------------------------------- supabase
  function loadSupabase() {
    return new Promise(function (resolve, reject) {
      if (window.supabase && window.supabase.createClient) return resolve();
      var s = document.createElement('script');
      s.src = 'https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2/dist/umd/supabase.min.js';
      s.onload = resolve;
      s.onerror = function () { reject(new Error('Could not load the sign-in library. Check your connection and reload.')); };
      document.head.appendChild(s);
    });
  }

  function fetchProfileAndWatchlist() {
    if (!user) { profile = null; watchlist = localWatch(); return Promise.resolve(); }
    return Promise.all([
      sb.from('ldw_profiles').select('*').eq('id', user.id).maybeSingle(),
      sb.from('ldw_watchlist').select('*').eq('user_id', user.id).order('created_at')
    ]).then(function (res) {
      profile = res[0].data || null;
      watchlist = res[1].data || [];
      if (res[0].error) console.warn('profile fetch', res[0].error.message);
      if (res[1].error) console.warn('watchlist fetch', res[1].error.message);
    });
  }

  // Merge guest (localStorage) watchlist into the account after sign-in.
  function mergeLocalIntoAccount() {
    var local = localWatch();
    if (!user || !local.length) return Promise.resolve();
    var have = {};
    watchlist.forEach(function (w) { have[w.system + ':' + w.package_name] = true; });
    var todo = local.filter(function (w) { return !have[w.system + ':' + w.package_name]; });
    var chain = Promise.resolve(), kept = [], moved = 0;
    todo.forEach(function (w) {
      chain = chain.then(function () {
        return sb.from('ldw_watchlist').insert({
          user_id: user.id, system: w.system, package_name: w.package_name,
          display_name: w.display_name || null, package_url: w.package_url || null,
          alert_enabled: w.alert_enabled !== false
        }).then(function (r) {
          if (r.error) kept.push(w); else moved++;
        });
      });
    });
    return chain.then(function () {
      saveLocalWatch(kept);
      if (moved) toast(moved + ' package(s) from this device moved to your account watchlist.');
      if (kept.length) toast(kept.length + ' package(s) stayed on this device — your plan watchlist limit is full.');
      return fetchProfileAndWatchlist();
    });
  }

  // -------------------------------------------------------------- rendering
  function renderNav() {
    var nav = $('#auth-nav');
    if (!nav) return;
    if (user) {
      var plan = effectivePlan();
      nav.innerHTML =
        '<a href="/account.html">My page</a>' +
        '<span class="badge ' + (plan === 'free' ? 'b-sys' : 'b-weak-copyleft') + '">' +
          esc(PLAN_LABEL[plan]) + ' plan</span>' +
        '<button type="button" class="navbtn" id="nav-signout">Sign out</button>';
      $('#nav-signout').addEventListener('click', signOut);
    } else {
      nav.innerHTML =
        '<a href="/login.html">Sign in</a>' +
        '<a class="navcta" href="/signup.html">Create free account</a>';
    }
  }

  function isWatched(system, name) {
    return watchlist.some(function (w) {
      return w.system === system && w.package_name === name;
    });
  }

  function renderWatchButtons() {
    $all('[data-watch]').forEach(function (btn) {
      var on = isWatched(btn.dataset.system, btn.dataset.name);
      btn.classList.toggle('on', on);
      btn.setAttribute('aria-pressed', on ? 'true' : 'false');
      btn.textContent = on ? '★ Watching' : '☆ Watch';
      btn.title = on ? 'Remove from your watchlist'
                     : 'Save to your free watchlist (alert sending not live yet)';
    });
  }

  function renderPlanGates() {
    $all('[data-requires-plan]').forEach(function (el) {
      var need = el.dataset.requiresPlan;
      var unlocked = hasPlan(need);
      el.classList.toggle('locked', !unlocked);
      el.classList.toggle('unlocked', unlocked);
      var badge = $('[data-lock-badge]', el);
      if (badge) {
        badge.textContent = unlocked
          ? 'Included in your ' + PLAN_LABEL[effectivePlan()] + ' plan'
          : PLAN_LABEL[need] + ' plan';
      }
      $all('input,select,textarea,button', el).forEach(function (f) {
        if (f.dataset.alwaysEnabled) return;
        f.disabled = !unlocked;
      });
    });
    // Pricing CTAs
    $all('[data-plan-cta]').forEach(function (el) {
      var plan = el.dataset.planCta;
      if (plan === 'free') {
        if (user) { el.textContent = 'Go to my page'; el.href = '/account.html'; }
        return;
      }
      el.textContent = 'Create free account';
        el.href = '/signup.html'; el.classList.remove('is-disabled');
      }
    });
    var note = $('#plan-status-note');
    if (note) {
      note.textContent = user
        ? 'Signed in as ' + user.email + ' · current plan: ' + PLAN_LABEL[effectivePlan()] +
          (profile && profile.plan_expires_at && effectivePlan() !== 'free'
            ? ' (until ' + String(profile.plan_expires_at).slice(0, 10) + ')' : '')
        : '';
    }
  }

  function renderAll() {
    renderNav();
    renderWatchButtons();
    renderPlanGates();
    renderAccount();
  }

  // ------------------------------------------------------------ watchlist
  function toggleWatch(btn) {
    var item = {
      system: btn.dataset.system, package_name: btn.dataset.name,
      display_name: btn.dataset.display || btn.dataset.name,
      package_url: btn.dataset.url || null, alert_enabled: true
    };
    if (isWatched(item.system, item.package_name)) {
      removeWatch(item.system, item.package_name).then(function () {
        toast('Removed ' + item.display_name + ' from your watchlist.');
        renderAll();
      });
      return;
    }
    addWatch(item).then(function (ok) {
      if (!ok) return;
      toast(user
        ? 'Watching ' + item.display_name + ' — on the alert alert signup (sending is not live yet).'
        : 'Saved ' + item.display_name + ' on this device. Create a free account to sync it and join the alert alert signup.');
      renderAll();
    });
  }

  function addWatch(item) {
    var limit = LIMITS[effectivePlan()];
    if (watchlist.length >= limit) {
      toast('Your watchlist is full (' + limit + ' packages).');
      return Promise.resolve(false);
    }
    if (!user) {
      watchlist = watchlist.concat([item]);
      saveLocalWatch(watchlist);
      return Promise.resolve(true);
    }
    return sb.from('ldw_watchlist').insert({
      user_id: user.id, system: item.system, package_name: item.package_name,
      display_name: item.display_name, package_url: item.package_url,
      alert_enabled: item.alert_enabled !== false
    }).select().single().then(function (r) {
      if (r.error) {
        toast(/limit/i.test(r.error.message)
          ? 'Watchlist limit reached.'
          : 'Could not save: ' + r.error.message);
        return false;
      }
      watchlist = watchlist.concat([r.data]);
      return true;
    });
  }

  function removeWatch(system, name) {
    if (!user) {
      watchlist = watchlist.filter(function (w) {
        return !(w.system === system && w.package_name === name);
      });
      saveLocalWatch(watchlist);
      return Promise.resolve();
    }
    return sb.from('ldw_watchlist').delete()
      .eq('user_id', user.id).eq('system', system).eq('package_name', name)
      .then(function (r) {
        if (r.error) { toast('Could not remove: ' + r.error.message); return; }
        watchlist = watchlist.filter(function (w) {
          return !(w.system === system && w.package_name === name);
        });
      });
  }

  function setAlert(system, name, enabled) {
    watchlist.forEach(function (w) {
      if (w.system === system && w.package_name === name) w.alert_enabled = enabled;
    });
    if (!user) { saveLocalWatch(watchlist); return Promise.resolve(); }
    return sb.from('ldw_watchlist').update({ alert_enabled: enabled })
      .eq('user_id', user.id).eq('system', system).eq('package_name', name)
      .then(function (r) {
        if (r.error) toast('Could not update alert: ' + r.error.message);
      });
  }

  // ----------------------------------------------------------------- auth
  function signOut() {
    var done = function () {
      user = null; profile = null; watchlist = localWatch();
      renderAll();
      toast('Signed out.');
      if (/account\.html/.test(location.pathname)) location.href = '/';
    };
    if (sb) sb.auth.signOut().then(done); else done();
  }

  function setMsg(id, text, kind) {
    var el = document.getElementById(id);
    if (!el) return;
    el.textContent = text || '';
    el.className = 'formmsg' + (kind ? ' ' + kind : '');
    el.hidden = !text;
  }

  function wireAuthForms() {
    var login = $('#login-form'), signup = $('#signup-form');
    if (!CONFIGURED) {
      [login, signup].forEach(function (f) {
        if (!f) return;
        $all('input,button', f).forEach(function (x) { x.disabled = true; });
      });
      setMsg('login-msg', 'Accounts are not switched on yet — this site is still in local-only mode. Your watchlist is saved on this device; see My page.', 'note');
      setMsg('signup-msg', 'Accounts are not switched on yet — this site is still in local-only mode. Your watchlist is saved on this device; see My page.', 'note');
      return;
    }
    if (login) {
      login.addEventListener('submit', function (e) {
        e.preventDefault();
        var email = $('#login-email').value.trim();
        var pw = $('#login-password').value;
        setMsg('login-msg', 'Signing in…');
        sb.auth.signInWithPassword({ email: email, password: pw }).then(function (r) {
          if (r.error) {
            setMsg('login-msg', /confirm/i.test(r.error.message)
              ? 'Please confirm your email first — check your inbox for the confirmation link.'
              : 'Sign-in failed: ' + r.error.message, 'error');
            return;
          }
          location.href = safeNext();
        });
      });
      var forgot = $('#forgot-link');
      if (forgot) forgot.addEventListener('click', function (e) {
        e.preventDefault();
        var email = $('#login-email').value.trim();
        if (!email) { setMsg('login-msg', 'Enter your email above first, then click “Forgot password”.', 'error'); return; }
        sb.auth.resetPasswordForEmail(email, {
          redirectTo: location.origin + '/account.html'
        }).then(function (r) {
          setMsg('login-msg', r.error
            ? 'Could not send reset email: ' + r.error.message
            : 'Password reset email sent to ' + email + '. Open the link, then set a new password on My page.',
            r.error ? 'error' : 'ok');
        });
      });
    }
    if (signup) {
      signup.addEventListener('submit', function (e) {
        e.preventDefault();
        var email = $('#signup-email').value.trim();
        var pw = $('#signup-password').value;
        var pw2 = $('#signup-password2').value;
        if (pw.length < 8) { setMsg('signup-msg', 'Use a password of at least 8 characters.', 'error'); return; }
        if (pw !== pw2) { setMsg('signup-msg', 'The two passwords do not match.', 'error'); return; }
        setMsg('signup-msg', 'Creating your account…');
        sb.auth.signUp({
          email: email, password: pw,
          options: { emailRedirectTo: location.origin + '/account.html' }
        }).then(function (r) {
          if (r.error) { setMsg('signup-msg', 'Sign-up failed: ' + r.error.message, 'error'); return; }
          if (r.data.session) { location.href = safeNext(); return; }
          setMsg('signup-msg',
            'Account created. We sent a confirmation email to ' + email +
            ' — open the link in it, then sign in. (Check spam if it does not arrive in a few minutes.)', 'ok');
          signup.reset();
        });
      });
    }
  }

  // -------------------------------------------------------------- account
  function renderAccount() {
    var root = $('#account-root');
    if (!root) return;
    var plan = effectivePlan();
    var limit = LIMITS[plan];
    var banner = $('#acct-banner'), summary = $('#acct-summary'),
        list = $('#acct-watchlist'), prefs = $('#acct-prefs-form'),
        guest = $('#acct-guest'), member = $('#acct-member');

    if (!user) {
      if (member) member.hidden = true;
      if (guest) guest.hidden = false;
      banner.className = 'note';
      banner.innerHTML = CONFIGURED
        ? '<strong>You are browsing as a guest.</strong> Packages you watch are saved on this ' +
          'device only. <a href="/signup.html?next=/account.html">Create a free account</a> or ' +
          '<a href="/login.html?next=/account.html">sign in</a> to sync your watchlist and ' +
          'join the alert alert signup (alert sending is not live yet).'
        : '<strong>Local-only mode.</strong> Accounts are not switched on yet, so your watchlist ' +
          'and alert signup are saved in this browser only. Nothing is sent anywhere. ' +
          'When accounts launch, this list will move into your free account on first sign-in.';
      summary.innerHTML =
        '<div class="card"><b>Plan</b>Guest (this device)</div>' +
        '<div class="card"><b>Watchlist</b>' + watchlist.length + ' / ' + LIMITS.free + ' packages</div>' +
        '<div class="card"><b>Alert alert signup</b>' +
          (localStorage.getItem(LS_ALERT_EMAIL)
            ? 'Alert signuped for ' + esc(localStorage.getItem(LS_ALERT_EMAIL)) + ' (stored on this device; sending not live yet)'
            : 'Not joined yet') + '</div>';
    } else {
      if (member) member.hidden = false;
      if (guest) guest.hidden = true;
      var expired = profile && profile.plan !== 'free' && plan === 'free';
      banner.className = plan === 'free' ? 'note' : 'okbox';
      banner.innerHTML = expired
        ? '<strong>Your ' + esc(PLAN_LABEL[profile.plan]) + ' plan expired on ' +
          esc(String(profile.plan_expires_at).slice(0, 10)) + '.</strong> You are back on Free ' +
          'limits; your watchlist is kept, but new additions are capped at ' + LIMITS.free +
          ' '
        : plan === 'free'
          ? '<strong>Free and open source (MIT).</strong> Alert sending is not live yet.'
          : '<strong>' + esc(PLAN_LABEL[plan]) + ' plan active</strong>' +
            (profile && profile.plan_expires_at
              ? ' until ' + esc(String(profile.plan_expires_at).slice(0, 10)) : '') +
            '.';
      summary.innerHTML =
        '<div class="card"><b>Email</b>' + esc(user.email) + '</div>' +
        '<div class="card"><b>Plan</b><span class="badge ' +
          (plan === 'free' ? 'b-sys' : 'b-weak-copyleft') + '">' + esc(PLAN_LABEL[plan]) +
          '</span>' + (profile && profile.plan_expires_at && plan !== 'free'
            ? ' <span class="meta">until ' + esc(String(profile.plan_expires_at).slice(0, 10)) + '</span>' : '') + '</div>' +
        '<div class="card"><b>Watchlist usage</b>' + watchlist.length + ' / ' + limit +
          ' packages<div class="meter"><span style="width:' +
          Math.min(100, Math.round(watchlist.length / limit * 100)) + '%"></span></div></div>' +
        '<div class="card"><b>Member since</b>' +
          esc(profile && profile.created_at ? String(profile.created_at).slice(0, 10) : '—') + '</div>';
    }

    // watchlist rows
    if (!watchlist.length) {
      list.innerHTML = '<div class="card"><p style="margin:0">Nothing watched yet. ' +
        'Open any <a href="/packages/">package page</a> and press <strong>☆ Watch</strong>, ' +
        'or add a package by name below.</p></div>';
    } else {
      list.innerHTML = '<div class="tblwrap"><table><tr><th>Package</th><th>Ecosystem</th>' +
        '<th>Alert alert signup</th><th></th></tr>' + watchlist.map(function (w) {
          var name = w.display_name || w.package_name;
          var label = w.package_url
            ? '<a href="' + esc(w.package_url) + '">' + esc(name) + '</a>'
            : esc(name);
          return '<tr><td>' + label + '<br><span class="meta"><code>' +
            esc(w.system) + ':' + esc(w.package_name) + '</code></span></td>' +
            '<td><span class="badge b-sys">' + esc(w.system) + '</span></td>' +
            '<td><label class="switch"><input type="checkbox" data-alert-toggle ' +
              'data-system="' + esc(w.system) + '" data-name="' + esc(w.package_name) + '"' +
              (w.alert_enabled !== false ? ' checked' : '') + '> Alert signup me</label></td>' +
            '<td><button type="button" class="btn small ghost-dark" data-remove ' +
              'data-system="' + esc(w.system) + '" data-name="' + esc(w.package_name) +
              '">Remove</button></td></tr>';
        }).join('') + '</table></div>' +
        '<p class="meta">Alert sending is not live yet: these toggles record your alert signup ' +
        'preferences only and no email is sent today. When delivery ships, alerts will fire ' +
        'when a watched package\'s registry label changes, its risk class escalates, or it ' +
        'starts disagreeing with the curated registry.' +
        (user ? ' Delivery will use the email on this account.'
              : ' Create a free account with your alert signup email so the list carries over.') + '</p>';
    }
    $all('[data-remove]', list).forEach(function (b) {
      b.addEventListener('click', function () {
        removeWatch(b.dataset.system, b.dataset.name).then(renderAll);
      });
    });
    $all('[data-alert-toggle]', list).forEach(function (c) {
      c.addEventListener('change', function () {
        setAlert(c.dataset.system, c.dataset.name, c.checked).then(function () {
          toast(c.checked ? 'On the alert alert signup for this package (sending not live yet).' : 'Removed from the alert alert signup for this package.');
        });
      });
    });

    // alert preferences
    if (prefs) {
      var p = user && profile
        ? { alert_email: profile.alert_email !== false, webhook: profile.alert_webhook_url || '' }
        : localPrefs();
      var emailOn = $('#pref-alert-email'), hook = $('#pref-webhook');
      if (emailOn) emailOn.checked = p.alert_email !== false;
      if (hook && document.activeElement !== hook) hook.value = p.webhook || '';
    }
  }

  function wireAccount() {
    var root = $('#account-root');
    if (!root) return;

    var add = $('#acct-add-form');
    if (add) add.addEventListener('submit', function (e) {
      e.preventDefault();
      var system = $('#add-system').value;
      var name = $('#add-name').value.trim();
      if (!name) { setMsg('acct-add-msg', 'Enter a package name, e.g. react or github.com/hashicorp/terraform.', 'error'); return; }
      if (isWatched(system, name)) { setMsg('acct-add-msg', 'That package is already on your watchlist.', 'note'); return; }
      addWatch({ system: system, package_name: name, display_name: name,
                 package_url: null, alert_enabled: true }).then(function (ok) {
        if (ok) {
          setMsg('acct-add-msg', 'Added ' + system + ':' + name + ' to your watchlist.', 'ok');
          add.reset(); renderAll();
        }
      });
    });

    var guestForm = $('#guest-alert-form');
    if (guestForm) guestForm.addEventListener('submit', function (e) {
      e.preventDefault();
      var email = $('#guest-alert-email').value.trim();
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) {
        setMsg('guest-alert-msg', 'Enter a valid email address.', 'error'); return;
      }
      try { localStorage.setItem(LS_ALERT_EMAIL, email); } catch (err) {}
      setMsg('guest-alert-msg',
        'Alert signup email saved on this device only — no alert is sent yet. Create your free ' +
        'account with this email and your watchlist carries over.', 'ok');
      renderAccount();
    });

    var prefsForm = $('#acct-prefs-form');
    if (prefsForm) prefsForm.addEventListener('submit', function (e) {
      e.preventDefault();
      var emailOn = $('#pref-alert-email').checked;
      var webhook = $('#pref-webhook').value.trim();
      if (webhook && !/^https:\/\//.test(webhook)) {
        setMsg('acct-prefs-msg', 'Webhook URL must start with https://', 'error'); return;
      }
      if (!user) {
        try {
          localStorage.setItem(LS_PREFS, JSON.stringify(
            { alert_email: emailOn, webhook: webhook }));
        } catch (err) {}
        setMsg('acct-prefs-msg', 'Saved on this device.', 'ok');
        return;
      }
      var patch = { alert_email: emailOn };
      if (true) patch.alert_webhook_url = webhook || null;
      sb.from('ldw_profiles').update(patch).eq('id', user.id).then(function (r) {
        if (r.error) { setMsg('acct-prefs-msg', 'Could not save: ' + r.error.message, 'error'); return; }
        if (profile) { profile.alert_email = emailOn; if (true) profile.alert_webhook_url = webhook || null; }
        setMsg('acct-prefs-msg', 'Alert preferences saved.', 'ok');
      });
    });

    var pwForm = $('#acct-password-form');
    if (pwForm) pwForm.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!user || !sb) return;
      var pw = $('#acct-new-password').value;
      if (pw.length < 8) { setMsg('acct-password-msg', 'Use at least 8 characters.', 'error'); return; }
      sb.auth.updateUser({ password: pw }).then(function (r) {
        setMsg('acct-password-msg', r.error
          ? 'Could not update password: ' + r.error.message
          : 'Password updated.', r.error ? 'error' : 'ok');
        if (!r.error) pwForm.reset();
      });
    });

    var out = $('#acct-signout');
    if (out) out.addEventListener('click', signOut);
  }

  // ------------------------------------------------------------------ init
  function init() {
    $all('[data-watch]').forEach(function (btn) {
      btn.addEventListener('click', function () { ready.then(function () { toggleWatch(btn); }); });
    });
    watchlist = localWatch();
    renderAll();
    wireAccount();

    if (!CONFIGURED) { wireAuthForms(); readyResolve(); return; }

    loadSupabase().then(function () {
      sb = window.supabase.createClient(CFG.SUPABASE_URL, CFG.SUPABASE_ANON_KEY);
      wireAuthForms();
      return sb.auth.getSession();
    }).then(function (r) {
      user = (r && r.data && r.data.session) ? r.data.session.user : null;
      return fetchProfileAndWatchlist().then(mergeLocalIntoAccount);
    }).then(function () {
      renderAll();
      readyResolve();
      sb.auth.onAuthStateChange(function (_event, session) {
        var newUser = session ? session.user : null;
        if ((newUser && newUser.id) === (user && user.id)) return;
        user = newUser;
        fetchProfileAndWatchlist().then(mergeLocalIntoAccount).then(renderAll);
      });
    }).catch(function (err) {
      console.warn(err);
      toast('Sign-in is unavailable right now; watchlist is saved on this device.');
      wireAuthForms();
      readyResolve();
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else { init(); }

  // Small public surface (debugging / future pages).
  window.LDW = {
    configured: CONFIGURED,
    plan: effectivePlan,
    hasPlan: hasPlan,
    watchlist: function () { return watchlist.slice(); }
  };
})();
