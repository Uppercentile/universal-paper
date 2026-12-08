/* Learn: small behaviors on top of pages that read and work without them.
   - draws the site's moving lines on each video poster (window.UPField, from /assets/site.js)
   - fetches a video's player from YouTube only after its poster is clicked
   - filters the list of questions on the hub by the words typed in the search box
   - marks the section being read in "On this page", and shows how far down an answer the reader is
   - shows a word's definition beside the word, from the list already on the page
   - lets sections arrive as they are reached, and leans the hero's slips toward the pointer
   Nothing here stores anything or sends anything anywhere. */
(function () {
  'use strict';
  var d = document, w = window;
  var calm = w.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  function each(list, fn) { Array.prototype.forEach.call(list, fn); }

  /* ---- Posters ---- */
  var ART = {
    agents: { palette: ['#CDBEFF', '#CDBEFF', '#CDBEFF', '#CDBEFF', '#FF6A4A', '#CDBEFF'], base: ['#19173F', '#1D1A49', '#2B2668'], twist: .9 },
    data: { palette: ['#BDEFD6', '#BDEFD6', '#CDBEFF', '#BDEFD6', '#FFD873', '#BDEFD6'], base: ['#100E2B', '#19173F', '#1F3A4A'], twist: 2.3 }
  };
  function posters() {
    if (!w.UPField) return;
    each(d.querySelectorAll('canvas[data-lc-field]'), function (c) {
      if (c.lcDone) return; c.lcDone = true;
      var a = ART[c.getAttribute('data-lc-field')] || ART.agents;
      try { w.UPField(c, { palette: a.palette, base: a.base, glows: [], twist: a.twist, density: .3 }); } catch (e) {}
    });
  }
  posters(); w.addEventListener('load', posters);

  /* ---- Videos: each poster is a plain link to the video on YouTube, so no page here loads anything from another site. ---- */

  /* ---- The hub's list of questions ---- */
  var list = d.getElementById('lc-list');
  if (list) (function () {
    var input = d.getElementById('lcq'), count = d.getElementById('lc-count'), none = d.getElementById('lc-none'), reset = d.getElementById('lc-reset');
    var rows = list.querySelectorAll('[data-text]');
    if (!input || !count || !none || !reset) return;
    function apply() {
      var words = (input.value || '').toLowerCase().split(/\s+/).filter(Boolean), shown = 0;
      each(rows, function (r) {
        var text = r.getAttribute('data-text') || '', ok = words.every(function (x) { return text.indexOf(x) > -1; });
        r.hidden = !ok; if (ok) shown++;
      });
      count.textContent = words.length ? 'Showing ' + shown + ' of ' + rows.length + ' questions for \u201c' + input.value.trim() + '\u201d' : '';
      none.hidden = shown > 0;
      try { history.replaceState(null, '', location.pathname + (words.length ? '?q=' + encodeURIComponent(input.value.trim()) : '') + location.hash); } catch (e) {}
    }
    input.addEventListener('input', apply);
    input.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') { var s = d.getElementById('questions'); if (s) s.scrollIntoView({ behavior: calm ? 'auto' : 'smooth', block: 'start' }); }
      if (e.key === 'Escape') { input.value = ''; apply(); }
    });
    reset.addEventListener('click', function () { input.value = ''; apply(); input.focus(); });
    try { var q = new URLSearchParams(location.search).get('q'); if (q) { input.value = q.slice(0, 80); apply(); } } catch (e) {}
  })();

  /* ---- An answer: where the reader is ---- */
  var toc = d.querySelector('.lc-toc ol'), article = d.querySelector('.lc-article');
  if (article) (function () {
    var bar = d.querySelector('.lc-progress i'), links = toc ? toc.querySelectorAll('a') : [], heads = [], current = null, ticking = false;
    each(links, function (a) { var h = d.getElementById(a.getAttribute('href').slice(1)); if (h) heads.push([h, a]); });
    function read() {
      ticking = false;
      var r = article.getBoundingClientRect(), span = r.height - w.innerHeight * .6;
      if (bar) bar.style.transform = 'scaleX(' + Math.max(0, Math.min(1, span > 0 ? -r.top / span : 1)).toFixed(4) + ')';
      var now = null;
      for (var i = 0; i < heads.length; i++) { if (heads[i][0].getBoundingClientRect().top <= 150) now = heads[i][1]; }
      if (now === current) return;
      if (current) current.removeAttribute('aria-current');
      current = now;
      if (now) { now.setAttribute('aria-current', 'location'); toc.style.setProperty('--y', now.offsetTop + 'px'); toc.style.setProperty('--h', now.offsetHeight + 'px'); }
      else if (toc) toc.style.setProperty('--h', '0px');
    }
    function onScroll() { if (!ticking) { ticking = true; w.requestAnimationFrame(read); } }
    w.addEventListener('scroll', onScroll, { passive: true }); w.addEventListener('resize', onScroll); read();
  })();

  /* ---- Words: the definition beside the word. The same text is in "Words on this page". ---- */
  var wordLinks = d.querySelectorAll('a.lc-w');
  if (wordLinks.length) (function () {
    var card = d.createElement('div'), open = null, timer = null, touch = w.matchMedia && matchMedia('(hover: none)').matches;
    card.className = 'lc-wcard'; card.id = 'lc-wcard'; card.setAttribute('role', 'tooltip');
    d.body.appendChild(card);
    function hide() { if (!open) return; open.removeAttribute('aria-describedby'); open = null; card.classList.remove('in'); }
    function later() { clearTimeout(timer); timer = setTimeout(hide, 220); }
    function show(a) {
      clearTimeout(timer);
      if (open === a) return;
      var src = d.getElementById(a.getAttribute('href').slice(1)); if (!src) return;
      var dt = src.querySelector('dt'), text = src.querySelector('dd span'), more = src.querySelector('dd a');
      if (!dt || !text) return;
      hide();
      while (card.firstChild) card.removeChild(card.firstChild);
      var b = d.createElement('b'), p = d.createElement('span'); b.textContent = dt.textContent; p.textContent = text.textContent;
      card.appendChild(b); card.appendChild(p);
      if (more) { var l = d.createElement('a'); l.href = more.getAttribute('href'); l.textContent = 'In the glossary'; card.appendChild(d.createElement('br')); card.appendChild(l); }
      var r = a.getBoundingClientRect(), cw = card.offsetWidth, ch = card.offsetHeight, sx = w.pageXOffset, sy = w.pageYOffset;
      var left = Math.max(16, Math.min(r.left + r.width / 2 - cw / 2, d.documentElement.clientWidth - cw - 16));
      var top = r.top - ch - 10 > 90 ? r.top - ch - 10 : r.bottom + 10;
      card.style.left = (left + sx) + 'px'; card.style.top = (top + sy) + 'px';
      card.classList.add('in'); open = a; a.setAttribute('aria-describedby', 'lc-wcard');
    }
    each(wordLinks, function (a) {
      a.addEventListener('mouseenter', function () { show(a); }); a.addEventListener('mouseleave', later);
      a.addEventListener('focus', function () { show(a); }); a.addEventListener('blur', later);
      a.addEventListener('click', function (e) { if (touch && open !== a) { e.preventDefault(); show(a); } else hide(); });
    });
    card.addEventListener('mouseenter', function () { clearTimeout(timer); }); card.addEventListener('mouseleave', later);
    d.addEventListener('keydown', function (e) { if (e.key === 'Escape') hide(); });
    d.addEventListener('click', function (e) { if (open && !card.contains(e.target) && !(e.target.closest && e.target.closest('a.lc-w'))) hide(); });
  })();

  /* ---- Sections arrive as they are reached. Only what starts below the screen is held back, so nothing flashes. ---- */
  if (!calm) (function () {
    var wait = [];
    each(d.querySelectorAll('.lc-sec-head, .lc-watch-i, .lc-more .cgrid, .lc-body > .lc-fig, .lc-words, .lc-nextq'), function (e) {
      if (e.getBoundingClientRect().top > w.innerHeight * .96) { e.classList.add('lc-rv'); wait.push(e); }
    });
    if (!wait.length) return;
    function look() {
      wait = wait.filter(function (e) { if (e.getBoundingClientRect().top < w.innerHeight * .9) { e.classList.add('in'); return false; } return true; });
      if (!wait.length) { w.removeEventListener('scroll', look); w.removeEventListener('resize', look); }
    }
    w.addEventListener('scroll', look, { passive: true }); w.addEventListener('resize', look); w.addEventListener('load', look);
  })();

  /* ---- The hero's three slips lean a little toward the pointer ---- */
  var fan = d.querySelector('.lc-fan'), hero = d.querySelector('.lc-hero');
  if (fan && hero && !calm && w.matchMedia && matchMedia('(hover: hover) and (min-width: 1021px)').matches) {
    hero.addEventListener('pointermove', function (e) {
      var r = hero.getBoundingClientRect();
      fan.style.setProperty('--px', ((e.clientX - r.left) / r.width - .5).toFixed(3)); fan.style.setProperty('--py', ((e.clientY - r.top) / r.height - .5).toFixed(3));
    });
    hero.addEventListener('pointerleave', function () { fan.style.setProperty('--px', 0); fan.style.setProperty('--py', 0); });
  }
})();
