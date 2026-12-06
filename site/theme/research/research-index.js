/* Research index: search, facets and views over rows that are already in the page, the first results under the hero's search,
   the tabs on the hero's sheet, and the bar that follows the reader down the page.
   Replaces the library script that is live. State lives in the address, so any view can be shared:
   ?q=&kind=&topic=a,b&status=&result=&built=&thread=&impact=&year=&view=&sort=
   Needs window.RX_DATA, which the build writes from research/index.json and the site's search index. */
(function () {
  var D = window.RX_DATA, list = document.getElementById('rs-list');
  if (!D || !list) return;
  var PAGE = 60, ONE = ['kind', 'status', 'result', 'built', 'thread', 'impact', 'year'];
  var E = D.entries, byN = {};
  E.forEach(function (e) { byN[e.n] = e; });
  var $ = function (id) { return document.getElementById(id); };
  var all = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var rows = all('.rx-row', list), rowOf = {};
  rows.forEach(function (r) { rowOf[r.dataset.n] = r; });
  var q = $('rs-q'), hq = $('rx-hq'), sort = $('rs-sort'), count = $('rs-count'), chips = $('rs-chips'), clear = $('rs-clear');
  var none = $('rx-none'), fix = $('rx-fix'), more = $('rs-more');
  var buttons = all('[data-facet]'), views = all('.rx-view button');
  var state = { q: '', kind: '', topic: [], status: '', result: '', built: '', thread: '', impact: '', year: '', view: 'list', sort: '' }, shown = PAGE;

  /* ---------- What an entry can be found by, and how much each place counts ---------- */
  function low(s) { return String(s || '').toLowerCase(); }
  E.forEach(function (e) {
    var no = ('00' + e.n).slice(-3);
    e.f = [
      [8, low(e.title)],
      [6, low(e.built.join(' '))],
      [5, low([D.kinds[e.kind], no, e.n, D.statuses[e.status], e.outcome ? D.outcomes[e.outcome] : '', D.kinds[e.kind] + ' ' + no].join(' | '))],
      [4, low(e.topics.map(function (t) { return D.topics[t]; }).join(' | '))],
      [3, low(e.heads.map(function (h) { return h[1]; }).join(' | '))],
      [2, low(e.sum)]
    ];
    e.all = e.f.map(function (x) { return x[1]; }).join(' \n ');
  });
  var vocab = {};
  E.forEach(function (e) { (e.all.match(/[a-z][a-z0-9_:-]{3,}/g) || []).forEach(function (w) { vocab[w] = (vocab[w] || 0) + 1; }); });
  var words = Object.keys(vocab);

  // A phrase in quotes is one term. Everything else is split on spaces.
  function terms(s) {
    var out = [], m, re = /"([^"]+)"|(\S+)/g;
    while ((m = re.exec(low(s)))) { var t = (m[1] || m[2]).replace(/^"|"$/g, '').trim(); if (t) out.push(t); }
    return out;
  }
  // Distance between two words, counting a swap of neighbors as one step. Stops early past the limit.
  function dist(a, b, max) {
    if (Math.abs(a.length - b.length) > max) return max + 1;
    var p2 = null, p = [], c, i, j;
    for (j = 0; j <= b.length; j++) p[j] = j;
    for (i = 1; i <= a.length; i++) {
      c = [i]; var best = c[0];
      for (j = 1; j <= b.length; j++) {
        var cost = a[i - 1] === b[j - 1] ? 0 : 1;
        c[j] = Math.min(p[j] + 1, c[j - 1] + 1, p[j - 1] + cost);
        if (p2 && i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) c[j] = Math.min(c[j], p2[j - 2] + 1);
        if (c[j] < best) best = c[j];
      }
      if (best > max) return max + 1;
      p2 = p; p = c;
    }
    return p[b.length];
  }
  // A term no entry has is swapped for the nearest word some entry does have, and the page says so.
  function repair(ts) {
    var fixed = [];
    var out = ts.map(function (t) {
      if (t.length < 4 || / /.test(t) || E.some(function (e) { return e.all.indexOf(t) >= 0; })) return t;
      var max = t.length >= 8 ? 2 : 1, best = null, bd = max + 1;
      words.forEach(function (w) {
        var d = dist(t, w, max);
        if (d < bd || (d === bd && best && vocab[w] > vocab[best])) { bd = d; best = w; }
      });
      if (best && bd <= max) { fixed.push([t, best]); return best; }
      return t;
    });
    return { terms: out, fixed: fixed };
  }
  function score(e, ts) {
    var s = 0;
    for (var i = 0; i < ts.length; i++) {
      var t = ts[i], best = 0;
      for (var k = 0; k < e.f.length; k++) {
        var at = e.f[k][1].indexOf(t);
        if (at >= 0) { var w = e.f[k][0] + (at === 0 || /[\s|(]/.test(e.f[k][1][at - 1]) ? 1 : 0); if (w > best) best = w; }
      }
      if (!best) return 0;
      s += best;
    }
    return s || 1;
  }

  /* ---------- Filters ---------- */
  function has(e, f, v) {
    if (f === 'topic') return v.every(function (t) { return e.topics.indexOf(t) >= 0; });
    if (!v) return true;
    if (f === 'kind') return e.kind === v;
    if (f === 'status') return e.status === v;
    if (f === 'result') return e.outcome === v;
    if (f === 'built') return e.built.indexOf(v) >= 0;
    if (f === 'thread') return String(e.thread) === String(v);
    if (f === 'impact') return e.impact === v;
    if (f === 'year') return e.date.slice(0, 4) === v;
    return true;
  }
  var cur = { terms: [], fixed: [] }, last = [];
  function matches(e, skip, plus) {
    if (cur.terms.length && !score(e, cur.terms)) return false;
    for (var i = 0; i < ONE.length; i++) if (ONE[i] !== skip && !has(e, ONE[i], state[ONE[i]])) return false;
    var tp = plus ? state.topic.concat(state.topic.indexOf(plus) < 0 ? [plus] : []) : state.topic;
    return has(e, 'topic', tp);
  }
  var order = {
    best: function (a, b) { return b.s - a.s || b.date.localeCompare(a.date) || b.n - a.n; },
    'new': function (a, b) { return b.date.localeCompare(a.date) || b.n - a.n; },
    old: function (a, b) { return a.date.localeCompare(b.date) || a.n - b.n; },
    az: function (a, b) { return a.title.localeCompare(b.title); },
    no: function (a, b) { return a.n - b.n; }
  };

  /* ---------- Showing where a search matched ---------- */
  function esc(s) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
  function spans(text, ts) {
    var l = low(text), r = [];
    ts.forEach(function (t) { var i = -1; while ((i = l.indexOf(t, i + 1)) >= 0) r.push([i, i + t.length]); });
    r.sort(function (a, b) { return a[0] - b[0]; });
    var m = [];
    r.forEach(function (x) { if (m.length && x[0] <= m[m.length - 1][1]) m[m.length - 1][1] = Math.max(m[m.length - 1][1], x[1]); else m.push(x); });
    return m;
  }
  function marked(text, ts, from) {
    var m = spans(text, ts), out = '', at = from || 0;
    m.forEach(function (x) { if (x[1] <= at) return; out += esc(text.slice(at, Math.max(at, x[0]))) + '<mark>' + esc(text.slice(Math.max(at, x[0]), x[1])) + '</mark>'; at = x[1]; });
    return out + esc(text.slice(at));
  }
  // The summary shows two lines. If the first match is past them, start a little before the match.
  function summary(e, ts) {
    var m = spans(e.sum, ts);
    if (!m.length || m[0][0] < 150) return marked(e.sum, ts);
    var from = e.sum.lastIndexOf(' ', Math.max(0, m[0][0] - 70)) + 1;
    return '… ' + marked(e.sum, ts, from);
  }
  function paint(e, ts) {
    var r = rowOf[e.n];
    r.querySelector('.rx-link').innerHTML = ts.length ? marked(e.title, ts) : esc(e.title);
    r.querySelector('.rs-sum').innerHTML = ts.length ? summary(e, ts) : esc(e.sum);
    var hit = r.querySelector('.rx-hit'), html = '';
    if (ts.length) {
      var hs = e.heads.filter(function (h) { var l = low(h[1]); return ts.some(function (t) { return l.indexOf(t) >= 0; }); }).slice(0, 2);
      if (hs.length) html = '<span>In this entry</span>' + hs.map(function (h) { return '<a href="' + e.url + '#' + h[0] + '">' + marked(h[1], ts) + '</a>'; }).join('');
    }
    hit.innerHTML = html; hit.hidden = !html;
  }

  /* ---------- Draw ---------- */
  function label(f, v) {
    if (f === 'topic') return D.topics[v];
    if (f === 'kind') return D.plurals[v];
    if (f === 'status') return D.statuses[v];
    if (f === 'result') return D.outcomes[v];
    if (f === 'built') return 'Built on ' + v;
    if (f === 'impact') return D.impacts[v] || v;
    if (f === 'thread') return v === 'none' ? 'On their own' : 'Thread ' + ('00' + v).slice(-3);
    return v;
  }
  function render() {
    cur = repair(terms(state.q));
    var ts = cur.terms;
    var hit = E.filter(function (e) { e.s = ts.length ? score(e, ts) : 1; return matches(e); });
    var key = state.sort || (ts.length ? 'best' : 'new');
    hit.sort(order[key] || order['new']);
    var inHit = {};
    hit.forEach(function (e) { inHit[e.n] = 1; });
    last = hit;

    all('.rs-year, .rx-thead', list).forEach(function (x) { x.remove(); });
    rows.forEach(function (r) { r.hidden = true; r.removeAttribute('style'); });
    function head(cls, html) { var li = document.createElement('li'); li.className = cls; li.innerHTML = html; li.setAttribute('aria-hidden', cls === 'rs-year'); list.appendChild(li); }
    if (state.view === 'threads') {
      // A thread is a note and everything that came out of it, in the order it was written.
      D.threads.forEach(function (t) {
        var mine = E.filter(function (e) { return String(e.thread) === String(t.id) && inHit[e.n]; }).sort(function (a, b) { return a.path.localeCompare(b.path); });
        if (!mine.length) return;
        head('rx-thead', '<b>' + esc(t.name) + '</b><span>' + mine.length + (mine.length < t.count ? ' of ' + t.count : '') + (t.count === 1 ? ' entry' : ' entries') + '</span>');
        mine.forEach(function (e) { var r = rowOf[e.n]; r.hidden = false; if (e.depth) r.style.setProperty('--d', e.depth); paint(e, ts); list.appendChild(r); });
      });
    } else {
      var year = '', byDate = key === 'new' || key === 'old';
      hit.forEach(function (e, i) {
        var r = rowOf[e.n];
        if (i < shown) {
          if (byDate && e.date.slice(0, 4) !== year && D.years > 1) { year = e.date.slice(0, 4); head('rs-year', year); }
          r.hidden = false; paint(e, ts);
        }
        list.appendChild(r);
      });
    }

    // Each count says how many entries would be left if that one filter were set, with the others as they are.
    buttons.forEach(function (b) {
      var f = b.dataset.facet, v = b.dataset.value, on = f === 'topic' ? state.topic.indexOf(v) >= 0 : state[f] === v;
      b.setAttribute(b.getAttribute('role') === 'checkbox' ? 'aria-checked' : 'aria-pressed', on);
      var i = b.querySelector('i');
      if (!i) return;
      var n = f === 'topic' ? E.filter(function (e) { return matches(e, null, v); }).length
                            : E.filter(function (e) { return matches(e, f) && has(e, f, v); }).length;
      i.textContent = n;
      b.disabled = n === 0 && !on;
    });
    views.forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.view === state.view); });
    sort.disabled = state.view === 'threads';
    sort.value = order[key] && key !== 'best' ? key : (ts.length ? 'best' : 'new');

    count.textContent = hit.length + (hit.length === 1 ? ' entry' : ' entries') + (hit.length < E.length ? ' of ' + E.length : '');
    chips.innerHTML = '';
    function chip(f, v) {
      var c = document.createElement('button');
      c.type = 'button'; c.className = 'rs-chip'; c.dataset.f = f; c.textContent = label(f, v);
      c.setAttribute('aria-label', 'Remove filter: ' + c.textContent);
      c.addEventListener('click', function () { if (f === 'topic') state.topic = state.topic.filter(function (t) { return t !== v; }); else state[f] = ''; go(); });
      chips.appendChild(c);
    }
    ONE.forEach(function (f) { if (state[f]) chip(f, state[f]); });
    state.topic.forEach(function (t) { chip('topic', t); });
    var filtered = ONE.some(function (f) { return state[f]; }) || state.topic.length;
    clear.hidden = !(filtered || state.q);
    fix.hidden = !cur.fixed.length;
    fix.innerHTML = cur.fixed.map(function (x) { return 'No entry has <b>' + esc(x[0]) + '</b>. Showing <b>' + esc(x[1]) + '</b>.'; }).join(' ');

    // Nothing found: say which single change would bring entries back.
    none.hidden = hit.length > 0;
    if (!hit.length) {
      var ways = [];
      var nf = ONE.filter(function (f) { return state[f]; }).length + state.topic.length;
      if (nf > 1 && ts.length) { var a = E.filter(function (e) { return score(e, ts); }).length; if (a) ways.push(['filters', 'Search all ' + E.length + ' entries (' + a + ')']); }
      ONE.forEach(function (f) { if (!state[f]) return; var n = E.filter(function (e) { return matches(e, f); }).length; if (n) ways.push([f, 'Remove ' + label(f, state[f]) + ' (' + n + ')']); });
      if (ts.length && filtered) { var keep = cur; cur = { terms: [], fixed: [] }; var b = E.filter(function (e) { return matches(e); }).length; cur = keep; if (b) ways.push(['q', 'Clear the search (' + b + ')']); }
      none.innerHTML = '<p>Nothing matches.</p>' + (ways.length ? '<ul>' + ways.map(function (w) { return '<li><button type="button" data-undo="' + w[0] + '">' + esc(w[1]) + '</button></li>'; }).join('') + '</ul>' : '');
    }
    more.hidden = state.view === 'threads' || hit.length <= shown;
    more.textContent = 'Show ' + Math.min(PAGE, hit.length - shown) + ' more';
    // A row is a title and a result. Its summary and codes show while a search is on, where the match is.
    var lib = $('library'), fb = $('rx-fbtn');
    if (lib) lib.classList.toggle('rx-q', !!state.q);
    if (fb) { var nset = ONE.filter(function (f) { return state[f]; }).length + state.topic.length; fb.querySelector('i').textContent = nset || ''; fb.setAttribute('aria-label', nset ? 'Filters, ' + nset + ' set' : 'Filters'); }
    if (!state.q) focusMode(false);
    drawQuick(); drawBar();
  }

  /* ---------- On a phone, a search from the hero puts its results first: the search moves up under the header and the
     figure, counts, Start here and Evidence fold away until the search is cleared, so the library sits right under it. ---------- */
  var phone = window.matchMedia('(max-width: 640px)'), mainEl = document.getElementById('main');
  function focusMode(on) {
    if (!mainEl || !hq || mainEl.classList.contains('rx-focus') === on) return;
    var ask = hq.closest('.rx-ask'), lib = $('library');
    var anchor = !on && lib && lib.contains(document.activeElement) ? lib : ask, y0 = anchor.getBoundingClientRect().top;
    mainEl.classList.toggle('rx-focus', on);
    if (on) {
      var top = head ? head.offsetHeight : 0;  // the header sticks at the top once the notice above it has scrolled away
      window.scrollTo({ top: window.pageYOffset + ask.getBoundingClientRect().top - top - 12, behavior: 'instant' });
    } else window.scrollTo({ top: window.pageYOffset + anchor.getBoundingClientRect().top - y0, behavior: 'instant' });
  }

  /* ---------- The first results, right under the hero's search, so an answer does not need a scroll ---------- */
  var quick = $('rx-quick'), barq = $('rx-bar-q'), qopen = false, QUICK = 5;
  function pad(n) { return ('00' + n).slice(-3); }
  function drawQuick() {
    if (!quick || !hq) return;
    var on = qopen && !!state.q;
    quick.hidden = !on; hq.setAttribute('aria-expanded', on);
    if (!on) return;
    var ts = cur.terms, n = last.length, filtered = ONE.some(function (f) { return state[f]; }) || state.topic.length;
    var h = '<p class="rx-quick-h"><b>' + n + '</b> ' + (n === 1 ? 'entry' : 'entries') + ' for <b>' + esc(state.q) + '</b>' + (filtered ? ', inside the filters that are set' : '') + '</p>';
    if (cur.fixed.length) h += '<p class="rx-quick-fix">' + cur.fixed.map(function (x) { return 'No entry has <b>' + esc(x[0]) + '</b>. Showing <b>' + esc(x[1]) + '</b>.'; }).join(' ') + '</p>';
    if (n) {
      h += '<ol>' + last.slice(0, QUICK).map(function (e) {
        return '<li><a href="' + e.url + '"><span class="k-' + e.kind + '">' + esc(D.kinds[e.kind]) + ' ' + pad(e.n) + '</span><b>' + marked(e.title, ts) + '</b><i>' + esc(e.outcome ? D.outcomes[e.outcome] : D.statuses[e.status]) + '</i></a></li>';
      }).join('') + '</ol>';
      h += '<button type="button" class="rx-quick-all">' + (n > QUICK ? 'See all ' + n + ' in the library' : 'See ' + (n === 1 ? 'it' : 'them') + ' in the library') + '<kbd>Enter</kbd></button>';
    } else h += '<p class="rx-quick-none">Nothing matches. Try a Term, a rule such as A9, or a word from a title.</p>';
    quick.innerHTML = h;
  }
  if (quick && hq) {
    var ask = hq.closest('.rx-ask');
    hq.addEventListener('focus', function () { qopen = true; drawQuick(); });
    hq.addEventListener('input', function () { qopen = true; });
    ask.addEventListener('focusout', function (e) { if (!ask.contains(e.relatedTarget)) { qopen = false; drawQuick(); } });
    quick.addEventListener('mousedown', function (e) { if (!e.target.closest('a, button')) e.preventDefault(); });
    quick.addEventListener('click', function (e) { if (e.target.closest('.rx-quick-all')) { qopen = false; drawQuick(); toLibrary(); } });
    ask.addEventListener('keydown', function (e) {
      var ls = all('a, .rx-quick-all', quick), i = ls.indexOf(document.activeElement);
      if (e.key === 'Escape' && !quick.hidden && i >= 0) { e.preventDefault(); hq.focus(); return; }
      if (quick.hidden || (e.key !== 'ArrowDown' && e.key !== 'ArrowUp')) return;
      e.preventDefault(); e.stopPropagation();
      if (e.key === 'ArrowUp' && i <= 0) hq.focus(); else (ls[i + (e.key === 'ArrowDown' ? 1 : -1)] || ls[ls.length - 1]).focus();
    }, true);
  }

  /* ---------- The bar: once the hero is out of view it stays under the site's header, names the sections and marks the one in view ---------- */
  var bar = $('rx-bar'), panel = document.querySelector('.rx-hero'), head = document.querySelector('header.nav');
  var spots = bar ? all('a[href^="#"]', bar).map(function (a) { return [a, $(a.getAttribute('href').slice(1))]; }).filter(function (x) { return x[1]; }) : [];
  function drawBar() {
    if (!barq) return;
    var n = ONE.filter(function (f) { return state[f]; }).length + state.topic.length;
    barq.querySelector('span').textContent = state.q ? state.q : n ? n + (n === 1 ? ' filter set' : ' filters set') : 'Search ' + E.length + ' entries';
  }
  function place() {
    if (!bar || !panel) return;
    var top = head ? Math.max(0, head.getBoundingClientRect().bottom) : 0;
    bar.style.top = top + 'px';
    var on = panel.getBoundingClientRect().bottom < top;
    bar.classList.toggle('on', on);
    var line = top + bar.offsetHeight + 24, now = null;
    spots.forEach(function (x) { if (x[1].getBoundingClientRect().top <= line) now = x[0]; });
    spots.forEach(function (x) { if (x[0] === now) x[0].setAttribute('aria-current', 'true'); else x[0].removeAttribute('aria-current'); });
  }
  if (bar) {
    var tick = 0;
    function later() { if (!tick) tick = requestAnimationFrame(function () { tick = 0; place(); }); }
    addEventListener('scroll', later, { passive: true }); addEventListener('resize', later); place();
    if (barq) barq.addEventListener('click', function () { toLibrary(); q.focus({ preventScroll: true }); });
  }

  /* ---------- The address ---------- */
  function push() {
    var p = new URLSearchParams();
    if (state.q) p.set('q', state.q);
    ONE.forEach(function (f) { if (state[f]) p.set(f, state[f]); });
    if (state.topic.length) p.set('topic', state.topic.join(','));
    if (state.view !== 'list') p.set('view', state.view);
    if (state.sort) p.set('sort', state.sort);
    var s = p.toString();
    // The whole address is given, so a <base> on the page cannot send it elsewhere. A view that cannot be saved still shows.
    try { history.replaceState(null, '', location.href.replace(/[?#].*$/, '') + (s ? '?' + s : '') + location.hash); } catch (e) {}
  }
  function pull() {
    var p = new URLSearchParams(location.search);
    state.q = p.get('q') || '';
    ONE.forEach(function (f) { state[f] = p.get(f) || ''; });
    state.topic = (p.get('topic') || '').split(',').filter(function (t) { return D.topics[t]; });
    state.view = p.get('view') === 'threads' ? 'threads' : 'list';
    state.sort = order[p.get('sort')] ? p.get('sort') : '';
    q.value = state.q; if (hq) hq.value = state.q;
  }
  function go() { shown = PAGE; push(); render(); }
  function toLibrary() {
    var l = $('library'); if (!l) return;
    if (mainEl && mainEl.classList.contains('rx-focus')) {  // a phone search: the results' controls go right under the header
      var c = l.querySelector('.rs-bar') || l;
      window.scrollTo({ top: window.pageYOffset + c.getBoundingClientRect().top - (head ? head.offsetHeight : 0) - (bar ? bar.offsetHeight : 0) - 12, behavior: 'instant' });
      return;
    }
    l.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
  }
  function set(f, v, toggle) {
    if (f === 'topic') { var i = state.topic.indexOf(v); if (i >= 0) { if (toggle) state.topic.splice(i, 1); } else state.topic.push(v); }
    else if (f === 'q') { state.q = v; q.value = v; if (hq) hq.value = v; }
    else state[f] = toggle && state[f] === v ? '' : v;
  }

  /* ---------- Controls ---------- */
  buttons.forEach(function (b) { b.addEventListener('click', function () { set(b.dataset.facet, b.dataset.value, true); go(); }); });
  views.forEach(function (b) { b.addEventListener('click', function () { state.view = b.dataset.view; go(); }); });
  [q, hq].forEach(function (inp) {
    if (!inp) return;
    inp.addEventListener('input', function () { state.q = inp.value.trim(); if (inp === q && hq) hq.value = inp.value; if (inp === hq) q.value = inp.value; go(); if (inp === hq && state.q && phone.matches) focusMode(true); });
    inp.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && inp.value) { e.preventDefault(); set('q', ''); go(); }
      if (e.key === 'Enter' && inp === hq) { e.preventDefault(); qopen = false; drawQuick(); toLibrary(); }
      if (e.key === 'ArrowDown' && !(inp === hq && quick && !quick.hidden)) { var f = list.querySelector('.rx-row:not([hidden]) .rx-link'); if (f) { e.preventDefault(); f.focus(); } }
    });
  });
  sort.addEventListener('change', function () { state.sort = sort.value === 'best' ? '' : sort.value; go(); });
  more.addEventListener('click', function () { shown += PAGE; render(); });
  clear.addEventListener('click', function () { ONE.forEach(function (f) { state[f] = ''; }); state.topic = []; set('q', ''); go(); });
  none.addEventListener('click', function (e) {
    var b = e.target.closest('button[data-undo]'); if (!b) return;
    var u = b.dataset.undo;
    if (u === 'filters') { ONE.forEach(function (f) { state[f] = ''; }); state.topic = []; } else if (u === 'q') set('q', ''); else state[u] = '';
    go();
  });
  // Links that set a view: the counts and suggestions in the hero, the note in Start here, and the kinds and topics lower down.
  all('[data-set]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault();
      if (a.dataset.reset !== undefined) { ONE.forEach(function (f) { state[f] = ''; }); state.topic = []; state.view = 'list'; set('q', ''); }
      a.dataset.set.split(' ').forEach(function (f, i) { set(f, a.dataset.value.split('|')[i]); });
      go(); toLibrary();
    });
  });
  // Up and down move through the rows. The slash key goes to the search.
  list.addEventListener('keydown', function (e) {
    if (e.key !== 'ArrowDown' && e.key !== 'ArrowUp') return;
    var ls = all('.rx-row:not([hidden]) .rx-link', list), i = ls.indexOf(document.activeElement);
    if (i < 0) return;
    e.preventDefault();
    if (e.key === 'ArrowUp' && i === 0) q.focus(); else (ls[i + (e.key === 'ArrowDown' ? 1 : -1)] || ls[i]).focus();
  });
  document.addEventListener('keydown', function (e) {
    var t = e.target.tagName;
    if (e.key === '/' && !e.metaKey && !e.ctrlKey && t !== 'INPUT' && t !== 'TEXTAREA' && t !== 'SELECT') { e.preventDefault(); q.focus(); }
  });
  // The sheet in the hero: one experiment at a time. Left and right move between the tabs.
  var tabs = all('.rx-tabs [role="tab"]');
  function show(tab, focus) {
    tabs.forEach(function (x) {
      var on = x === tab;
      x.setAttribute('aria-selected', on); x.tabIndex = on ? 0 : -1;
      var panel = $(x.getAttribute('aria-controls')); if (panel) panel.hidden = !on;
    });
    if (focus) tab.focus();
  }
  tabs.forEach(function (x, i) {
    x.addEventListener('click', function () { show(x); });
    x.addEventListener('keydown', function (e) {
      if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
      e.preventDefault(); show(tabs[(i + (e.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length], true);
    });
  });
  // The filters stay out of the way until asked for. The button says how many are set.
  var fbtn = $('rx-fbtn'), facets = $('rx-facets');
  if (fbtn && facets) fbtn.addEventListener('click', function () { var on = facets.hidden; facets.hidden = !on; fbtn.setAttribute('aria-expanded', on); });
  // A definition that is folded away opens when a link or the address points into it.
  function reveal(id) { var t = id && $(id), d = t && t.closest('details'); while (d) { d.open = true; d = d.parentElement && d.parentElement.closest('details'); } }
  document.addEventListener('click', function (e) { var a = e.target.closest('a[href^="#"]'); if (a) reveal(a.getAttribute('href').slice(1)); }, true);
  addEventListener('hashchange', function () { reveal(location.hash.slice(1)); });
  reveal(location.hash.slice(1));
  // The picture in Start here: the site's own field of lines (site.js), in this page's colors. Lilac lines on navy, coral in one corner.
  var art = document.querySelector('canvas[data-rx-field]');
  if (art && window.UPField) window.UPField(art, { palette: ['#CDBEFF', '#CDBEFF', '#CDBEFF', '#CDBEFF', '#FF6A4A', '#CDBEFF'], base: ['#19173F', '#1D1A49', '#262258'], glows: [], twist: .9, density: .3 });
  pull(); render();
})();
