/*
 * Clausedrift dependency paste checker.
 *
 * Privacy contract: parsing and matching happen entirely in this file, in
 * the visitor's browser, against the watchlist data embedded in the page.
 * The pasted text is never uploaded, stored, or sent anywhere by this code
 * (no fetch/XHR/beacon, no localStorage). It only reads the textarea.
 */
(function () {
  'use strict';

  function normName(system, name) {
    var n = String(name || '').trim().toLowerCase();
    if (system === 'pypi') n = n.replace(/[-_.]+/g, '-');
    return n;
  }

  function extractVersion(spec) {
    if (!spec) return null;
    var s = String(spec).trim();
    if (/^(file:|link:|workspace:|git\+|https?:|npm:)/i.test(s)) return null;
    if (s === '*' || s.toLowerCase() === 'latest' || s === '') return null;
    var m = s.match(/(\d+(?:\.\d+){0,3})/);
    return m ? m[1] : null;
  }

  function versionTuple(v) {
    if (!v) return null;
    var parts = String(v).replace(/^v/i, '').split(/[.\-+]/)
      .filter(function (p) { return /^\d+$/.test(p); })
      .map(function (p) { return parseInt(p, 10); });
    return parts.length ? parts : null;
  }

  function cmpVersion(a, b) {
    var ta = versionTuple(a), tb = versionTuple(b);
    if (!ta || !tb) return null;
    var len = Math.max(ta.length, tb.length);
    for (var i = 0; i < len; i++) {
      var x = ta[i] || 0, y = tb[i] || 0;
      if (x !== y) return x < y ? -1 : 1;
    }
    return 0;
  }

  function pushDep(deps, system, name, spec, source) {
    name = String(name || '').trim();
    if (!name) return;
    deps.push({ system: system, name: name, spec: spec ? String(spec).trim() : '',
                source: source || '' });
  }

  function parsePackageJson(text, deps, warnings) {
    var obj;
    try { obj = JSON.parse(text); }
    catch (e) { warnings.push('Could not parse as JSON: ' + e.message); return; }
    var sections = ['dependencies', 'devDependencies', 'peerDependencies',
                    'optionalDependencies'];
    var found = 0;
    sections.forEach(function (sec) {
      var map = obj[sec];
      if (!map || typeof map !== 'object') return;
      Object.keys(map).forEach(function (name) {
        pushDep(deps, 'npm', name, map[name], sec); found++;
      });
    });
    // composer.json shape (require / require-dev) — not in the watchlist,
    // parsed so the "not covered" count stays honest.
    ['require', 'require-dev'].forEach(function (sec) {
      var map = obj[sec];
      if (!map || typeof map !== 'object') return;
      Object.keys(map).forEach(function (name) {
        if (name === 'php' || name.indexOf('ext-') === 0) return;
        pushDep(deps, 'composer', name, map[name], sec); found++;
      });
    });
    if (!found) warnings.push('No dependencies/devDependencies/peerDependencies/' +
      'optionalDependencies (or composer require) entries found in this JSON.');
  }

  function parseRequirements(text, deps, warnings) {
    text.split(/\r?\n/).forEach(function (raw) {
      var line = raw.trim();
      if (!line || line.charAt(0) === '#') return;
      if (line.charAt(0) === '-') {
        warnings.push('Skipped option line (not resolved): ' + line.slice(0, 80));
        return;
      }
      line = line.split(' #')[0].split(';')[0].trim(); // comment / env marker
      var direct = line.match(/^([A-Za-z0-9_.\-]+)(\[[^\]]*\])?\s*@\s*(\S+)$/);
      if (direct) { pushDep(deps, 'pypi', direct[1], '', 'direct URL'); return; }
      var m = line.match(/^([A-Za-z0-9_.\-]+)(\[[^\]]*\])?\s*(.*)$/);
      if (m) pushDep(deps, 'pypi', m[1], m[3], 'requirements.txt');
      else warnings.push('Could not parse line: ' + raw.slice(0, 80));
    });
  }

  function parseGoMod(text, deps, warnings) {
    var inRequire = false;
    text.split(/\r?\n/).forEach(function (raw) {
      var line = raw.replace(/\/\/.*$/, '').trim();
      if (!line) return;
      if (/^replace\b/.test(line) || line === 'replace (') {
        warnings.push('replace directives are not resolved; the required ' +
          'module path/version is checked as written.');
        return;
      }
      if (line === 'require (') { inRequire = true; return; }
      if (inRequire && line === ')') { inRequire = false; return; }
      var m = line.match(/^(?:require\s+)?(\S+)\s+(v[^\s]+)$/);
      if (m && (inRequire || /^require\s/.test(line))) {
        var indirect = /\/\/\s*indirect/.test(raw);
        pushDep(deps, 'go', m[1], m[2], indirect ? 'require (indirect)' : 'require');
      }
    });
    if (!deps.length) warnings.push('No require entries found in this go.mod text.');
  }

  function parseCargoToml(text, deps, warnings) {
    var section = '';
    text.split(/\r?\n/).forEach(function (raw) {
      var line = raw.trim();
      if (!line || line.charAt(0) === '#') return;
      var sec = line.match(/^\[([^\]]+)\]$/);
      if (sec) { section = sec[1].trim(); return; }
      if (!/(^|\.)(dev-|build-)?dependencies$/.test(section)) return;
      var m = line.match(/^([A-Za-z0-9_\-]+)\s*=\s*(.+)$/);
      if (!m) return;
      var rest = m[2];
      var name = m[1], spec = '';
      var pkg = rest.match(/package\s*=\s*"([^"]+)"/);
      if (pkg) name = pkg[1];
      var ver = rest.match(/version\s*=\s*"([^"]+)"/) || rest.match(/^"([^"]+)"/);
      if (ver) spec = ver[1];
      else if (/workspace\s*=\s*true/.test(rest)) {
        warnings.push('Workspace-inherited version for ' + name + ' not resolved.');
      }
      pushDep(deps, 'cargo', name, spec, section);
    });
    if (!deps.length) warnings.push('No [dependencies] entries found in this Cargo.toml text.');
  }

  function parsePomXml(text, deps, warnings) {
    var blocks = text.match(/<dependency>[\s\S]*?<\/dependency>/g) || [];
    blocks.forEach(function (b) {
      function tag(t) {
        var m = b.match(new RegExp('<' + t + '>\\s*([^<]+?)\\s*</' + t + '>'));
        return m ? m[1].trim() : '';
      }
      var g = tag('groupId'), a = tag('artifactId'), v = tag('version');
      if (!g || !a) return;
      if (v.indexOf('${') === 0) {
        warnings.push('Unresolved Maven property version for ' + g + ':' + a + '.');
        v = '';
      }
      pushDep(deps, 'maven', g + ':' + a, v, 'pom.xml');
    });
    if (!deps.length) warnings.push('No <dependency> entries found in this pom.xml text.');
  }

  function parsePlain(text, deps) {
    text.split(/\r?\n/).forEach(function (raw) {
      var line = raw.trim().replace(/,$/, '');
      if (!line || line.charAt(0) === '#') return;
      var m = line.match(/^(npm|pypi|go|maven|cargo):(.+)$/i);
      if (m) {
        var system = m[1].toLowerCase(), rest = m[2].trim(), spec = '';
        var at = rest.lastIndexOf('@');
        if (system !== 'maven' && at > 0) { spec = rest.slice(at + 1); rest = rest.slice(0, at); }
        var eq = rest.match(/^(.+?)(==|>=|<=|~=|>|<|\^|~)\s*(\S+)$/);
        if (eq && !spec) { rest = eq[1]; spec = eq[2] + eq[3]; }
        if (system === 'maven') {
          var parts = rest.split(':');
          if (parts.length >= 3) { spec = parts.pop(); rest = parts.join(':'); }
        }
        pushDep(deps, system, rest, spec, 'plain list');
        return;
      }
      var bare = line.match(/^(@?[A-Za-z0-9_.\-\/]+)(?:@|==|>=|<=|~=|\^|~)?\s*(\S*)$/);
      if (bare) pushDep(deps, null, bare[1], bare[2] || '', 'plain list (no ecosystem)');
    });
  }

  function detectFormat(text) {
    var t = text.trim();
    if (!t) return 'plain';
    if (t.charAt(0) === '{') return 'package.json';
    if (/<dependency>|<project[\s>]/.test(t)) return 'pom.xml';
    if (/^module\s+\S+/m.test(t) || /^require\s*\(/m.test(t) ||
        /^require\s+\S+\s+v\d/m.test(t)) return 'go.mod';
    if (/^\[(package|dependencies|dev-dependencies|build-dependencies)\]/m.test(t)) {
      return 'Cargo.toml';
    }
    if (/^[A-Za-z0-9_.\-]+(\[[^\]]*\])?\s*(==|>=|<=|~=|!=|>|<|@)/m.test(t)) {
      return 'requirements.txt';
    }
    return 'plain';
  }

  function parse(text, format) {
    var deps = [], warnings = [];
    var fmt = (!format || format === 'auto') ? detectFormat(text) : format;
    if (fmt === 'package.json') parsePackageJson(text, deps, warnings);
    else if (fmt === 'requirements.txt') parseRequirements(text, deps, warnings);
    else if (fmt === 'go.mod') parseGoMod(text, deps, warnings);
    else if (fmt === 'Cargo.toml') parseCargoToml(text, deps, warnings);
    else if (fmt === 'pom.xml') parsePomXml(text, deps, warnings);
    else parsePlain(text, deps);
    // Dedupe identical system+name+spec, keeping every source section.
    var seen = {}, out = [];
    deps.forEach(function (d) {
      var k = (d.system || '?') + ':' + normName(d.system, d.name) + '@' + d.spec;
      if (seen[k]) {
        if (d.source && seen[k].source.indexOf(d.source) === -1) {
          seen[k].source += ', ' + d.source;
        }
        return;
      }
      seen[k] = d; out.push(d);
    });
    return { format: fmt, deps: out, warnings: warnings };
  }

  function buildIndex(packages) {
    var byKey = {}, byName = {};
    packages.forEach(function (p) {
      byKey[p.system + ':' + normName(p.system, p.name)] = p;
      var bare = normName(null, p.name.split('/').pop());
      (byName[bare] = byName[bare] || []).push(p);
      var full = normName(null, p.name);
      if (full !== bare) (byName[full] = byName[full] || []).push(p);
    });
    return { byKey: byKey, byName: byName };
  }

  function assess(dep, index) {
    var candidates = [];
    if (dep.system) {
      var hit = index.byKey[dep.system + ':' + normName(dep.system, dep.name)];
      if (hit) candidates = [hit];
    } else {
      candidates = index.byName[normName(null, dep.name)] || [];
    }
    if (!candidates.length) {
      return [{ dep: dep, pkg: null, status: 'not-covered',
                headline: 'Not in the 41-package watchlist',
                detail: 'No conclusion — this checker only knows the ' +
                        'watchlist below. Absence here is not a clean bill of health.' }];
    }
    var version = extractVersion(dep.spec);
    return candidates.map(function (pkg) {
      var events = pkg.events || [];
      var applicable = [], unknown = [], before = [];
      events.forEach(function (ev) {
        if (ev.thresholdAll) { applicable.push(ev); return; }
        if (!version || !ev.threshold) { unknown.push(ev); return; }
        var c = cmpVersion(version, ev.threshold);
        if (c === null) unknown.push(ev);
        else if (c >= 0) applicable.push(ev);
        else before.push(ev);
      });
      var exactMismatch = version && (pkg.mismatchVersions || []).some(function (v) {
        return cmpVersion(v, version) === 0;
      });
      var status, headline;
      if (pkg.mismatchCount > 0 && (applicable.length || exactMismatch)) {
        status = 'mismatch';
        headline = exactMismatch
          ? 'This exact version is mislabeled in the latest snapshot'
          : 'Known registry-label mismatch for this product';
      } else if (applicable.length) {
        status = 'curated';
        headline = 'Curated license change applies to this version';
      } else if (unknown.length) {
        status = 'curated-unknown';
        headline = 'Curated license change on record — version not pinned';
      } else if (pkg.serverNote) {
        status = 'server-note';
        headline = 'Watched client/SDK — check the server terms separately';
      } else if (before.length) {
        status = 'watched';
        headline = 'Watched — parsed version predates the curated change';
      } else {
        status = 'watched';
        headline = 'Watched — no curated relicensing event on record';
      }
      var detailParts = [];
      applicable.slice().sort(function (a, b) {
        return a.effectiveDate < b.effectiveDate ? 1 : -1;
      }).concat(unknown).forEach(function (ev) {
        detailParts.push(ev.product + ': ' + ev.oldLicense + ' → ' + ev.newLicense +
          ' (announced ' + ev.effectiveDate + ', first affected ' +
          ev.firstAffected + ', last old-terms line ' + ev.lastOpen + ')');
      });
      if (pkg.mismatchCount > 0) {
        detailParts.push(pkg.mismatchCount + ' probed version(s) of this product ' +
          'carry a registry label that disagrees with the curated record in the ' +
          'latest snapshot.');
      }
      if (!version && dep.spec) {
        detailParts.push('Version spec "' + dep.spec + '" has no machine-readable ' +
          'version here, so cutoffs could not be applied.');
      } else if (dep.spec && version && dep.spec.replace(/^v/, '') !== version) {
        detailParts.push('Checked against version ' + version + ' taken from the ' +
          'spec "' + dep.spec + '"; a range may resolve to a different version.');
      }
      if (candidates.length > 1) {
        detailParts.push('Bare name matched more than one ecosystem; ' +
          'prefix with npm:/pypi:/go:/maven:/cargo: to disambiguate.');
      }
      if (pkg.caution) detailParts.push(pkg.caution);
      return { dep: dep, pkg: pkg, status: status, headline: headline,
               detail: detailParts.join(' ') };
    });
  }

  function check(text, format, data) {
    var parsed = parse(text, format);
    var index = buildIndex(data.packages || []);
    var results = [];
    parsed.deps.forEach(function (dep) {
      assess(dep, index).forEach(function (r) { results.push(r); });
    });
    var order = { mismatch: 0, curated: 1, 'curated-unknown': 2,
                  'server-note': 3, watched: 4, 'not-covered': 5 };
    results.sort(function (a, b) { return order[a.status] - order[b.status]; });
    return { format: parsed.format, warnings: parsed.warnings,
             parsedCount: parsed.deps.length, results: results };
  }

  /* ------------------------------------------------------------ browser UI */
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  var SAMPLES = {
    'package.json': '{\n  "dependencies": {\n    "react": "^19.1.0",\n' +
      '    "mongodb": "^8.0.0",\n    "@sentry/node": "^11.0.0",\n' +
      '    "some-unwatched-lib": "^1.2.3"\n  }\n}',
    'requirements.txt': 'requests==2.34.2\npymongo==4.20.3\n' +
      'elasticsearch>=9.0\ndjango==5.2.0\nsome-unwatched-lib==0.9.1\n',
    'go.mod': 'module example.com/myapp\n\ngo 1.24\n\nrequire (\n' +
      '\tgithub.com/hashicorp/terraform v1.9.0\n' +
      '\tgithub.com/hashicorp/consul v1.16.0\n' +
      '\tgithub.com/opentofu/opentofu v1.10.0\n' +
      '\tgithub.com/some/unwatched v0.4.0\n)\n'
  };

  function init() {
    var form = document.getElementById('dep-check-form');
    if (!form) return;
    var dataEl = document.getElementById('ldw-check-data');
    var data = { packages: [] };
    try { data = JSON.parse(dataEl.textContent); } catch (e) { /* empty */ }
    var input = document.getElementById('dep-input');
    var format = document.getElementById('dep-format');
    var out = document.getElementById('dep-results');

    document.querySelectorAll('[data-sample]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        input.value = SAMPLES[btn.getAttribute('data-sample')] || '';
        format.value = btn.getAttribute('data-sample');
        input.focus();
      });
    });
    var clear = document.getElementById('dep-clear');
    if (clear) clear.addEventListener('click', function () {
      input.value = ''; out.innerHTML = ''; input.focus();
    });

    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var text = input.value;
      if (!text.trim()) {
        out.innerHTML = '<div class="note">Paste a dependency file first — ' +
          'or load one of the samples above.</div>';
        return;
      }
      var res = check(text, format.value, data);
      var counts = { mismatch: 0, curated: 0, 'curated-unknown': 0,
                     'server-note': 0, watched: 0, 'not-covered': 0 };
      res.results.forEach(function (r) { counts[r.status]++; });
      var matched = res.results.length - counts['not-covered'];
      var html = '<h3>Result</h3><p class="sub">Parsed <strong>' +
        res.parsedCount + '</strong> dependenc' +
        (res.parsedCount === 1 ? 'y' : 'ies') + ' as ' + esc(res.format) +
        '; <strong>' + matched + '</strong> matched the ' +
        (data.packages || []).length + '-package watchlist, <strong>' +
        counts['not-covered'] + '</strong> not covered (no conclusion for those). ' +
        'Snapshot: ' + esc(data.snapshot || '') + '.</p>';
      if (counts.mismatch) {
        html += '<div class="alert"><h3>' + counts.mismatch +
          ' known label mismatch' + (counts.mismatch === 1 ? '' : 'es') +
          '</h3><p>The registry label for these products disagrees with the ' +
          'vendor-announced license in the latest snapshot. Verify against the ' +
          'license file in the exact version you ship.</p></div>';
      }
      res.warnings.forEach(function (w) {
        html += '<div class="note">' + esc(w) + '</div>';
      });
      if (!res.results.length) {
        html += '<div class="note">Nothing could be parsed from that text. ' +
          'Try choosing the format explicitly.</div>';
      } else {
        html += '<div class="tblwrap" tabindex="0"><table class="check-table">' +
          '<tr><th>Dependency</th><th>Finding</th><th>Detail</th></tr>';
        res.results.forEach(function (r) {
          var depLabel = (r.dep.system ? r.dep.system + ':' : '') + r.dep.name +
            (r.dep.spec ? ' ' + r.dep.spec : '');
          var pkgCell = r.pkg
            ? '<a href="' + esc(r.pkg.url) + '">' + esc(r.pkg.display) + '</a>' +
              '<br><code>' + esc(r.pkg.system + ':' + r.pkg.name) + '</code>' +
              '<br><span class="meta">Latest probed ' + esc(r.pkg.latest.version) +
              ' · registry: ' + esc((r.pkg.latest.licenses || []).join(', ') || '—') +
              '</span>'
            : '<code>' + esc(depLabel) + '</code>';
          html += '<tr><td>' + pkgCell +
            (r.pkg ? '<br><span class="meta">You pasted: ' + esc(depLabel) + '</span>' : '') +
            '</td><td><span class="badge b-check-' + r.status + '">' +
            esc(r.headline) + '</span></td><td>' + esc(r.detail) + '</td></tr>';
        });
        html += '</table></div>';
      }
      html += '<p class="meta">This check ran entirely in your browser against ' +
        'the watchlist embedded in this page. Your pasted text was not uploaded ' +
        'or stored. Automated summary, not legal advice.</p>';
      out.innerHTML = html;
    });
  }

  if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', init);
    } else { init(); }
  }
  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { parse: parse, check: check, detectFormat: detectFormat,
                       cmpVersion: cmpVersion, extractVersion: extractVersion };
  }
})();
