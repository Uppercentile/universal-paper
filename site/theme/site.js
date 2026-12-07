/* Universal Paper site script (v7 design): art fields, nav, search, TOC, copy buttons, tabs, rails, reveals. */
(() => {
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];

/* seeded random, shared with the Term thumbnails on the home page */
function seeded(str) { let h = 2166136261; for (const ch of str) { h ^= ch.charCodeAt(0); h = Math.imul(h, 16777619); } return () => ((h = Math.imul(h ^ (h >>> 15), 2246822507) ^ Math.imul(h ^ (h >>> 13), 3266489909)) >>> 0) / 4294967296; }
const PAL = ['#FF6A4A','#CDBEFF','#FFD873','#BDEFD6','#A9D7FF','#8C7CF0','#FF9C7A','#5B4FD9'];
function thumb(id) {
  const r = seeded(id), c = () => PAL[Math.floor(r() * PAL.length)];
  const blobs = Array.from({ length: 4 }, () => `radial-gradient(${40 + r() * 50}% ${40 + r() * 50}% at ${r() * 100}% ${r() * 100}%, ${c()} 0%, transparent 70%)`);
  return `${blobs.join(',')}, conic-gradient(from ${r() * 360}deg at ${30 + r() * 40}% ${30 + r() * 40}%, ${c()}, ${c()}, ${c()}, ${c()})`;
}
$$('[data-thumb]').forEach(el => { el.style.background = thumb(el.dataset.thumb); });

/* ── Generative field (same engine as the home page) ── */
const GLOWSETS = [
  [[.92,.3,.55,'rgba(227,169,72,.85)'],[.1,.92,.55,'rgba(157,197,165,.8)']],
  [[.85,.85,.6,'rgba(239,111,79,.9)'],[.3,.1,.5,'rgba(201,189,245,.7)']],
  [[.95,.15,.5,'rgba(239,111,79,.85)'],[.6,.95,.55,'rgba(227,169,72,.8)']],
  [[.15,.85,.55,'rgba(201,189,245,.75)'],[.9,.5,.5,'rgba(157,197,165,.8)']],
  [[.8,.2,.55,'rgba(157,197,165,.85)'],[.4,.95,.55,'rgba(239,111,79,.8)']]
];
const TONES = {
  warm:  { pal: ['#19173F', '#E3A948', '#EF6F4F', '#9DC5A5', '#C9BDF5', '#F1E6D0'] },
  coral: { pal: ['#19173F', '#EF6F4F', '#FF9C7A', '#F1E6D0', '#E3A948', '#6B3A4E'], base: ['#19173F', '#6B3A4E', '#E0785A'], glows: [[.88,.85,.6,'rgba(255,106,74,.9)'],[.2,.15,.45,'rgba(255,216,115,.55)']] },
  mint:  { pal: ['#14233A', '#9DC5A5', '#BDEFD6', '#F1E6D0', '#A9D7FF', '#E3A948'], base: ['#14233A', '#3F5E5A', '#9DC5A5'], glows: [[.85,.25,.55,'rgba(189,239,214,.8)'],[.15,.9,.5,'rgba(169,215,255,.6)']] },
  lilac: { pal: ['#19173F', '#C9BDF5', '#8C7CF0', '#F1E6D0', '#A9D7FF', '#EF6F4F'], base: ['#19173F', '#4B3F86', '#9C8CE0'], glows: [[.9,.3,.55,'rgba(205,190,255,.85)'],[.2,.9,.45,'rgba(255,106,74,.45)']] }
};
function Field(canvas, opts = {}) {
  const ctx = canvas.getContext('2d');
  const pal = opts.palette || ['#19173F', '#E3A948', '#EF6F4F', '#9DC5A5', '#C9BDF5', '#F1E6D0'];
  let w, h, dpr, parts = [], t = Math.random() * 100, running = false, raf, visible = true, paused = false;
  const pointer = { x: -1e4, y: -1e4 };
  const base = document.createElement('canvas');
  function paintBase() {
    base.width = Math.max(1, Math.round(w / 2)); base.height = Math.max(1, Math.round(h / 2));
    const b = base.getContext('2d'), W = base.width, H = base.height, R = Math.max(W, H);
    const bs = opts.base || ['#19173F', '#5A4A6E', '#B98A6A']; const lg = b.createLinearGradient(0, 0, W, H); lg.addColorStop(0, bs[0]); lg.addColorStop(.45, bs[1]); lg.addColorStop(1, bs[2]); b.fillStyle = lg; b.fillRect(0, 0, W, H);
    for (const [x, y, r, c] of (opts.glows || GLOWSETS[0])) { const g = b.createRadialGradient(x * W, y * H, 0, x * W, y * H, r * R); g.addColorStop(0, c); g.addColorStop(1, 'rgba(20,18,58,0)'); b.fillStyle = g; b.fillRect(0, 0, W, H); }
  }
  function colorAt(x, y) { const v = (Math.sin(x * .0013 + y * .0007) + Math.cos(y * .0017 - x * .0005) + 2) / 4; return Math.min(pal.length - 1, Math.floor(v * pal.length)); }
  function spawn() { const x = Math.random() * w, y = Math.random() * h; return { x, y, life: 80 + Math.random() * 200, ci: colorAt(x, y) }; }
  function angle(x, y) {
    let a = Math.sin(x * .0026 + t * .12) * 1.7 + Math.cos(y * .0031 - t * .08) * 1.5 + Math.sin((x + y) * .0012 + t * .05) + (opts.twist || 0);
    const dx = x - pointer.x, dy = y - pointer.y, d2 = dx * dx + dy * dy;
    if (d2 < 52000) a += Math.atan2(dy, dx) + Math.PI / 2 * (1 - d2 / 52000);
    return a;
  }
  function step() {
    ctx.globalAlpha = .01; ctx.drawImage(base, 0, 0, w, h);
    ctx.lineWidth = 2.6; ctx.globalAlpha = .8;
    for (let ci = 0; ci < pal.length; ci++) {
      ctx.strokeStyle = pal[ci]; ctx.beginPath();
      for (const p of parts) {
        if (p.ci !== ci) continue;
        const a = angle(p.x, p.y), nx = p.x + Math.cos(a) * 2.4, ny = p.y + Math.sin(a) * 2.4;
        ctx.moveTo(p.x, p.y); ctx.lineTo(nx, ny); p.x = nx; p.y = ny; p.life--;
        if (p.life < 0 || nx < 0 || nx > w || ny < 0 || ny > h) Object.assign(p, spawn());
      }
      ctx.stroke();
    }
    ctx.globalAlpha = 1; t += .016;
  }
  function resize() {
    dpr = Math.min(devicePixelRatio || 1, 1.5);
    const r = canvas.getBoundingClientRect(); w = r.width; h = r.height; if (!w || !h) return;
    canvas.width = w * dpr; canvas.height = h * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    paintBase(); ctx.globalAlpha = 1; ctx.drawImage(base, 0, 0, w, h);
    parts = Array.from({ length: Math.round(Math.min(5200, w * h / 120) * (opts.density || 1)) }, spawn);
    if (!running) for (let i = 0; i < (reduce ? 320 : 170); i++) step();
  }
  function loop() { if (!running) return; step(); raf = requestAnimationFrame(loop); }
  function sync() { const want = visible && !paused && !reduce && !document.hidden; if (want && !running) { running = true; loop(); } else if (!want && running) { running = false; cancelAnimationFrame(raf); } }
  new ResizeObserver(resize).observe(canvas);
  new IntersectionObserver(([e]) => { visible = e.isIntersecting; sync(); }).observe(canvas);
  document.addEventListener('visibilitychange', sync);
  const host = canvas.parentElement;
  host.addEventListener('pointermove', e => { const r = canvas.getBoundingClientRect(); pointer.x = e.clientX - r.left; pointer.y = e.clientY - r.top; });
  host.addEventListener('pointerleave', () => { pointer.x = pointer.y = -1e4; });
  return { setPaused(v) { paused = v; sync(); } };
}
window.UPField = Field;
$$('canvas[data-field]').forEach(c => {
  const r = seeded(c.dataset.field || 'up');
const T = TONES[c.dataset.tone] || TONES.warm;
Field(c, { palette: T.pal, base: T.base, glows: T.glows || GLOWSETS[Math.floor(r() * GLOWSETS.length)], twist: r() * 2, density: +(c.dataset.density || 1) });
});

/* ── Search (⌘K) ── */
const sd = $('#search'), si = $('#searchInput'), sl = $('#searchList');
if (sd && si && sl && window.UP_SEARCH) {
  const KIND = { spec: ['SPEC', '#EEE9FF', '#2F2275'], term: ['TERM', '#FFE1D8', '#7A1E0C'], page: ['PAGE', '#DDF5E8', '#0F4D33'], integration: ['INT', '#FFF1C7', '#5C3D00'], research: ['RES', '#EEE9FF', '#2F2275'] };
  const docs = []; for (const p of window.UP_SEARCH) { docs.push({ t: p.t, sub: p.s, u: p.u, k: p.k, w: 3 }); for (const [hid, ht] of p.h || []) docs.push({ t: ht, sub: p.t, u: p.u + '#' + hid, k: p.k, w: 1 }); }
  let sel = 0, results = [];
  const esc = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  function render() {
    const q = si.value.trim().toLowerCase();
    if (!q) results = window.UP_SEARCH.slice(0, 8).map(p => ({ t: p.t, sub: p.s, u: p.u, k: p.k }));
    else {
      const terms = q.split(/\s+/);
      results = docs.map(d => { const hay = (d.t + ' ' + d.sub).toLowerCase(); if (!terms.every(x => hay.includes(x))) return null; const s = d.w * 10 + (d.t.toLowerCase().startsWith(q) ? 20 : 0) + (d.t.toLowerCase().includes(q) ? 8 : 0) - d.t.length / 40; return { ...d, s }; }).filter(Boolean).sort((a, b) => b.s - a.s).slice(0, 12);
    }
    sel = 0;
    sl.innerHTML = results.length ? results.map((r, i) => { const [lab, bg, fg] = KIND[r.k] || KIND.page; return `<li role="option" id="sr${i}"><a href="${r.u}" aria-selected="${i === sel}"><span class="k" style="background:${bg};color:${fg}">${lab}</span><span style="min-width:0"><b>${esc(r.t)}</b><small>${esc(r.sub)}</small></span><em>↵</em></a></li>`; }).join('') : `<li class="empty">No pages match “${esc(si.value)}”.</li>`;
  }
  function move(d) { const as = $$('a', sl); if (!as.length) return; as[sel]?.setAttribute('aria-selected', 'false'); sel = (sel + d + as.length) % as.length; as[sel].setAttribute('aria-selected', 'true'); as[sel].scrollIntoView({ block: 'nearest' }); }
  function open() { if (sd.open) return; sd.showModal(); si.value = ''; render(); si.focus(); }
  $$('[data-search]').forEach(b => b.addEventListener('click', open));
  addEventListener('keydown', e => { if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); open(); } else if (e.key === '/' && !/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName) && !sd.open) { e.preventDefault(); open(); } });
  si.addEventListener('input', render);
  si.addEventListener('keydown', e => { if (e.key === 'ArrowDown') { e.preventDefault(); move(1); } else if (e.key === 'ArrowUp') { e.preventDefault(); move(-1); } else if (e.key === 'Enter') { e.preventDefault(); const a = $$('a', sl)[sel]; if (a) { sd.close(); location.href = a.href; } } });
  sd.addEventListener('click', e => { if (e.target === sd) sd.close(); });
}

/* ── TOC scrollspy ── */
const toc = $$('.toc a');
if (toc.length) {
  const map = new Map(toc.map(a => [decodeURIComponent(a.hash.slice(1)), a]));
  const heads = [...map.keys()].map(id => document.getElementById(id)).filter(Boolean);
  const spy = () => { let cur = heads[0]; for (const h of heads) if (h.getBoundingClientRect().top < 140) cur = h; toc.forEach(a => a.classList.remove('on')); if (cur) map.get(cur.id)?.classList.add('on'); };
  addEventListener('scroll', spy, { passive: true }); spy();
}

/* ── Copy buttons ── */
$$('[data-copy]').forEach(b => b.addEventListener('click', async () => {
  const src = b.dataset.copy.startsWith('#') ? $(b.dataset.copy)?.innerText : b.dataset.copy;
  try { await navigator.clipboard.writeText(src || ''); const t = b.innerHTML; b.classList.add('done'); b.textContent = 'Copied'; setTimeout(() => { b.classList.remove('done'); b.innerHTML = t; }, 1600); } catch { b.textContent = 'Press ⌘C'; }
}));

/* ── Tabs ── */
$$('[role=tablist]').forEach(list => {
  const tabs = $$('[role=tab]', list);
  const pick = t => { tabs.forEach(x => { const on = x === t; x.setAttribute('aria-selected', on); x.tabIndex = on ? 0 : -1; const p = document.getElementById(x.getAttribute('aria-controls')); if (p) p.hidden = !on; }); };
  tabs.forEach((t, i) => { t.addEventListener('click', () => pick(t)); t.addEventListener('keydown', e => { const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0; if (d) { const n = tabs[(i + d + tabs.length) % tabs.length]; pick(n); n.focus(); } }); });
});

/* ── Rails ── */
$$('[data-rail]').forEach(ctl => { const rail = document.getElementById(ctl.dataset.rail); if (!rail) return; const by = d => rail.scrollBy({ left: d * rail.clientWidth * .8, behavior: reduce ? 'auto' : 'smooth' }); $('[data-prev]', ctl)?.addEventListener('click', () => by(-1)); $('[data-next]', ctl)?.addEventListener('click', () => by(1)); });

/* ── Reveal + counters ── */
const io = new IntersectionObserver(es => es.forEach(e => {
  if (!e.isIntersecting) return; e.target.classList.add('in'); io.unobserve(e.target);
  e.target.querySelectorAll('[data-count]').forEach(n => { const to = +n.dataset.count; if (reduce) { n.textContent = to; return; } const t0 = performance.now(); const tick = now => { const k = Math.min(1, (now - t0) / 1400); n.textContent = Math.round(to * (1 - Math.pow(1 - k, 3))); if (k < 1) requestAnimationFrame(tick); }; requestAnimationFrame(tick); });
}), { threshold: .12 });
$$('.rv').forEach(n => io.observe(n));
})();

/* Site header (hx) and footer (fx): menus, the small-screen sheet, the traveling highlights and Back to top.
   Comes after the art fields (it uses window.UPField). Search (data-search) and copy buttons (data-copy) are handled above. */
(function () {
  var hx = document.getElementById('hx');
  if (!hx) return;
  hx.classList.add('js');
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fine = window.matchMedia && matchMedia('(hover: hover) and (pointer: fine)').matches;
  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };
  var nav = hx.querySelector('.hx-nav'), glide = hx.querySelector('.hx-glide');
  var trigs = Array.prototype.slice.call(hx.querySelectorAll('.hx-nav .hx-t'));
  var btns = trigs.filter(function (t) { return t.hasAttribute('aria-controls'); });
  var drop = hx.querySelector('.hx-drop'), frame = hx.querySelector('.hx-frame');
  var open = null, timer = 0, closing = 0, byHover = false;

  /* The bar becomes a sheet of its own once the page has moved. */
  function scrolled() { hx.classList.toggle('is-scrolled', window.scrollY > 8); }
  window.addEventListener('scroll', scrolled, { passive: true });
  scrolled();

  /* One pill behind the groups: it goes to the pointer or the focus, and rests on the open group. */
  function rest(t) {
    if (!glide) return;
    if (!t) { glide.style.opacity = 0; return; }
    var a = t.getBoundingClientRect(), b = nav.getBoundingClientRect();
    glide.style.width = a.width + 'px';
    glide.style.transform = 'translateX(' + (a.left - b.left) + 'px)';
    glide.style.opacity = 1;
  }
  trigs.forEach(function (t) {
    t.addEventListener('mouseenter', function () { rest(t); });
    t.addEventListener('focus', function () { rest(t); });
    t.addEventListener('blur', function () { rest(open); });
  });
  if (nav) nav.addEventListener('mouseleave', function () { rest(open); });

  function panel(b) { return document.getElementById(b.getAttribute('aria-controls')); }
  function links(p) { return Array.prototype.slice.call(p.querySelectorAll('a[href], button:not([disabled])')); }

  /* The highlight inside a panel travels to the link under the pointer or holding the focus. */
  function light(p, a) {
    var hl = p.querySelector('.hx-hl');
    if (!hl) return;
    if (!a) { hl.style.opacity = 0; return; }
    var r = a.getBoundingClientRect(), o = p.getBoundingClientRect();
    hl.style.width = r.width + 'px'; hl.style.height = r.height + 'px';
    hl.style.transform = 'translate(' + (r.left - o.left) + 'px,' + (r.top - o.top) + 'px)';
    hl.style.opacity = 1;
  }
  each(hx.querySelectorAll('.hx-panel'), function (p) {
    /* When the pointer leaves a link the highlight goes too, back to a link the keyboard is on if there is one. */
    function kept() { var f = document.activeElement; return f && f.classList.contains('hx-link') && p.contains(f) && f.matches(':focus-visible') ? f : null; }
    each(p.querySelectorAll('.hx-link'), function (a) {
      a.addEventListener('mouseenter', function () { light(p, a); });
      a.addEventListener('mouseleave', function () { light(p, kept()); });
      a.addEventListener('focus', function () { light(p, a); });
    });
    p.addEventListener('mouseleave', function () { light(p, kept()); });
    p.addEventListener('focusout', function (e) { if (!p.contains(e.relatedTarget)) light(p, null); });
    /* A soft light on the feature card follows the pointer. */
    var card = p.querySelector('.hx-feat');
    if (card) card.addEventListener('pointermove', function (e) {
      var r = card.getBoundingClientRect();
      card.style.setProperty('--mx', (e.clientX - r.left) + 'px');
      card.style.setProperty('--my', (e.clientY - r.top) + 'px');
    });
  });

  function hide(now) {
    clearTimeout(timer);
    if (!open) return;
    var b = open, p = panel(b);
    open = null;
    b.setAttribute('aria-expanded', 'false');
    hx.classList.remove('is-open');
    rest(null);
    light(p, null);
    clearTimeout(closing);
    if (now || reduce) { p.hidden = true; drop.hidden = true; return; }
    drop.classList.add('is-closing');
    closing = setTimeout(function () { drop.classList.remove('is-closing'); p.hidden = true; drop.hidden = true; }, 150);
  }

  function show(b) {
    clearTimeout(timer);
    if (open === b) return;
    var was = open, p = panel(b), h0 = 0;
    clearTimeout(closing);
    drop.classList.remove('is-closing');
    each(frame.children, function (q) { if (q !== p && !q.hidden) { h0 = frame.offsetHeight; q.hidden = true; } });
    if (was) was.setAttribute('aria-expanded', 'false');
    open = b;
    b.setAttribute('aria-expanded', 'true');
    p.classList.remove('from-l', 'from-r');
    p.hidden = false;
    drop.hidden = false;
    hx.classList.add('is-open');
    rest(b);
    if (was && h0 && !reduce) {
      /* Changing group: the frame grows or shrinks to the new contents, which come in from the side they are on. */
      p.classList.add(btns.indexOf(b) > btns.indexOf(was) ? 'from-r' : 'from-l');
      frame.style.height = 'auto';
      var h1 = frame.offsetHeight;
      frame.style.height = h0 + 'px';
      frame.offsetHeight;
      frame.style.height = h1 + 'px';
    } else {
      frame.style.height = '';
    }
  }
  if (frame) frame.addEventListener('transitionend', function (e) { if (e.target === frame && e.propertyName === 'height') frame.style.height = ''; });

  btns.forEach(function (b, i) {
    /* A click on a panel that hovering just opened keeps it open; otherwise a click opens or closes it. */
    b.addEventListener('click', function () { if (open === b && !byHover) hide(); else show(b); byHover = false; });
    if (fine) b.addEventListener('mouseenter', function () {
      clearTimeout(timer);
      timer = setTimeout(function () { if (open !== b) { show(b); byHover = true; } }, open ? 0 : 90);
    });
  });
  /* A plain link in the bar closes whatever is open, after a moment. */
  trigs.forEach(function (t) {
    if (fine && !t.hasAttribute('aria-controls')) t.addEventListener('mouseenter', function () { clearTimeout(timer); timer = setTimeout(hide, 160); });
  });
  if (fine) {
    hx.addEventListener('mouseleave', function () { clearTimeout(timer); timer = setTimeout(hide, 240); });
    if (drop) drop.addEventListener('mouseenter', function () { clearTimeout(timer); });
  }

  /* Keys. On a group: Down opens it and goes in, Left and Right move along the bar.
     In a panel: Up and Down move through the links, Tab leaves by the next group, Escape closes. */
  hx.addEventListener('keydown', function (e) {
    var t = e.target, k = e.key, i = trigs.indexOf(t);
    if (i > -1) {
      if (k === 'ArrowRight' || k === 'ArrowLeft') {
        e.preventDefault();
        var n = trigs[(i + (k === 'ArrowRight' ? 1 : -1) + trigs.length) % trigs.length];
        n.focus();
        if (open && n.hasAttribute('aria-controls')) show(n); else if (open) hide();
      } else if (k === 'ArrowDown' && t.hasAttribute('aria-controls')) {
        e.preventDefault(); show(t); byHover = false; links(panel(t))[0].focus();
      } else if (k === 'Tab' && !e.shiftKey && open === t) {
        e.preventDefault(); links(panel(t))[0].focus();
      }
      return;
    }
    if (!open) return;
    var p = panel(open);
    if (!p.contains(t)) return;
    var ls = links(p), j = ls.indexOf(t);
    if (k === 'ArrowDown' || k === 'ArrowUp') {
      e.preventDefault(); ls[(j + (k === 'ArrowDown' ? 1 : -1) + ls.length) % ls.length].focus();
    } else if (k === 'Home') { e.preventDefault(); ls[0].focus();
    } else if (k === 'End') { e.preventDefault(); ls[ls.length - 1].focus();
    } else if (k === 'Tab') {
      var b = open, at = trigs.indexOf(b);
      if (e.shiftKey && j === 0) { e.preventDefault(); b.focus(); }
      else if (!e.shiftKey && j === ls.length - 1) {
        e.preventDefault(); hide();
        (trigs[at + 1] || hx.querySelector('.hx-right [data-search]')).focus();
      }
    }
  });
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    if (open) { var b = open; hide(); b.focus(); }
    else if (sheet && !sheet.hidden) { setSheet(false); mb.focus(); }
  });
  document.addEventListener('click', function (e) { if (open && (!hx.contains(e.target) || e.target.classList.contains('hx-scrim'))) hide(); });
  document.addEventListener('focusin', function (e) { if (open && !hx.contains(e.target)) hide(true); });
  /* Following a link in a panel closes it, so coming back with the browser's Back button does not find it open. */
  if (drop) drop.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('a')) hide(true); });

  /* The moving lines on each feature card, drawn by the site's own engine. Still when motion is turned down. */
  var TONES = {
    'hx-language': ['#CDBEFF', '#FF6A4A'],
    'hx-build': ['#FF6A4A', '#CDBEFF'],
    'hx-research': ['#CDBEFF', '#BDEFD6']
  };
  if (window.UPField) each(hx.querySelectorAll('canvas[data-hx-field]'), function (c, n) {
    var p = c.closest('.hx-panel'), t = TONES[p && p.id] || TONES['hx-language'];
    window.UPField(c, { palette: [t[0], t[0], t[0], t[0], t[1], t[0]], base: ['#19173F', '#1D1A49', '#262258'], glows: [], twist: .9 + n * .7, density: .34 });
  });

  /* Small screens: one sheet under the bar, the page behind it held still and out of reach. */
  var mb = document.getElementById('hx-menu'), sheet = document.getElementById('hx-sheet');
  function setSheet(on) {
    if (!mb || !sheet) return;
    mb.setAttribute('aria-expanded', on ? 'true' : 'false');
    if (on) hx.style.setProperty('--hx-bottom', Math.max(0, hx.getBoundingClientRect().bottom) + 'px');
    sheet.hidden = !on;
    hx.classList.toggle('is-sheet', on);
    document.documentElement.style.overflow = on ? 'hidden' : '';
    each(document.body.children, function (el) {
      if (el === hx || el.tagName === 'DIALOG' || el.tagName === 'SCRIPT') return;
      if (on) el.setAttribute('inert', ''); else el.removeAttribute('inert');
    });
  }
  if (mb && sheet) {
    mb.addEventListener('click', function () { setSheet(sheet.hidden); });
    sheet.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('a, [data-search]')) setSheet(false); });
    if (window.matchMedia) matchMedia('(min-width: 1101px)').addEventListener('change', function (e) { if (e.matches) setSheet(false); else hide(true); });
  }
})();

/* Footer: the traveling highlight on the sheet, the name rising into view once, and Back to top. */
(function () {
  var fx = document.getElementById('fx');
  if (!fx) return;
  fx.classList.add('js');
  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };
  var sheet = fx.querySelector('.fgrid'), hl = fx.querySelector('.fx-hl');
  function light(a) {
    if (!hl) return;
    if (!a) { hl.style.opacity = 0; return; }
    var r = a.getBoundingClientRect(), o = sheet.getBoundingClientRect();
    /* Coming in from nothing, it appears in place. It only travels from one link to the next. */
    var fresh = hl.style.opacity !== '1';
    if (fresh) hl.style.transition = 'opacity .18s';
    hl.style.width = r.width + 'px'; hl.style.height = r.height + 'px';
    hl.style.transform = 'translate(' + (r.left - o.left - sheet.clientLeft) + 'px,' + (r.top - o.top - sheet.clientTop) + 'px)';
    hl.style.opacity = 1;
    if (fresh) { hl.getBoundingClientRect(); hl.style.transition = ''; }
  }
  function kept() { var f = document.activeElement; return f && sheet.contains(f) && f.matches('ul a:focus-visible') ? f : null; }
  if (sheet) {
    each(sheet.querySelectorAll('ul a'), function (a) {
      a.addEventListener('mouseenter', function () { light(a); });
      a.addEventListener('mouseleave', function () { light(kept()); });
      a.addEventListener('focus', function () { light(a); });
      a.addEventListener('blur', function () { light(null); });
    });
  }

  /* The name. Its words are wrapped here, not in the markup, so the footer reads the same without script. */
  var giant = fx.querySelector('.giant');
  if (giant) {
    var words = [], tn = giant.lastChild;
    if (tn && tn.nodeType === 3 && tn.nodeValue.trim()) {
      var name = document.createElement('span');
      name.className = 'fx-name';
      tn.nodeValue.trim().split(/\s+/).forEach(function (w, i) {
        if (i) name.appendChild(document.createTextNode(' '));
        var s = document.createElement('span');
        s.className = 'fx-w'; s.setAttribute('data-t', w); s.textContent = w;
        name.appendChild(s); words.push(s);
      });
      giant.replaceChild(name, tn);
    }
    if (!window.IntersectionObserver) giant.classList.add('is-in');
    else new IntersectionObserver(function (es, io) {
      if (es[0].isIntersecting) { giant.classList.add('is-in'); io.disconnect(); }
    }, { threshold: .35 }).observe(giant);
    giant.addEventListener('pointermove', function (e) {
      words.forEach(function (w) {
        var r = w.getBoundingClientRect();
        w.style.setProperty('--mx', (e.clientX - r.left) + 'px');
        w.style.setProperty('--my', (e.clientY - r.top) + 'px');
      });
      giant.classList.add('is-lit');
    });
    giant.addEventListener('pointerleave', function () { giant.classList.remove('is-lit'); });
  }

  var top = fx.querySelector('[data-fx-top]');
  if (top) top.addEventListener('click', function (e) {
    e.preventDefault();
    var calm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
    window.scrollTo({ top: 0, behavior: calm ? 'auto' : 'smooth' });
    // A keyboard press moves the focus to the name in the header, so the next Tab starts at the top.
    // A click or tap does not: it would draw a focus ring around the name.
    var home = document.querySelector('.hx-brand');
    if (e.detail === 0 && home) home.focus({ preventScroll: true }); else top.blur();
  });
})();
