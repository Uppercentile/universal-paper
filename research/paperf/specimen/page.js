(function () {
  var $ = function (s) { return document.querySelector(s); };
  var all = function (s) { return [].slice.call(document.querySelectorAll(s)); };

  // ---- before and after: put the changed characters in ink and hold the rest back.
  // The text stays one plain run, so the font shapes it exactly as it would anywhere else.
  function paint(el) {
    var t = el.firstChild;
    if (!t || t.nodeType !== 3 || !el.dataset.pfMark) return;
    var box = el.getBoundingClientRect(), r = document.createRange(), runs = [];
    el.dataset.pfMark.split(",").forEach(function (s) {
      var i = +s;
      if (i >= t.length) return;
      r.setStart(t, i); r.setEnd(t, i + 1);
      var q = r.getBoundingClientRect(), a = q.left - box.left, b = q.right - box.left;
      if (runs.length && Math.abs(runs[runs.length - 1][1] - a) < 0.6) runs[runs.length - 1][1] = b; else runs.push([a, b]);
    });
    var dim = "rgba(22,20,58,.34)", ink = "#16143A", g = [], x = 0;
    runs.forEach(function (u) {
      g.push(dim + " " + x.toFixed(1) + "px", dim + " " + u[0].toFixed(1) + "px", ink + " " + u[0].toFixed(1) + "px", ink + " " + u[1].toFixed(1) + "px");
      x = u[1];
    });
    g.push(dim + " " + x.toFixed(1) + "px", dim + " 100%");
    el.style.backgroundImage = "linear-gradient(90deg," + g.join(",") + ")";
    el.classList.add("pf-marked");
  }
  function paintAll() { all("[data-pf-mark]").forEach(paint); }
  if (window.CSS && CSS.supports && (CSS.supports("background-clip", "text") || CSS.supports("-webkit-background-clip", "text"))) {
    (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(function () {
      var need = [document.fonts.load('400 30px "Paperf"'), document.fonts.load('400 30px "Funnel Sans for comparison"')];
      Promise.all(need).then(paintAll, paintAll);
    });
    var again; window.addEventListener("resize", function () { clearTimeout(again); again = setTimeout(paintAll, 120); });
  }

  // ---- the fonts on screen must be the fonts this page describes: check the width of O and of 0 in each
  var check = {{CHECK}};
  function trueFonts() {
    var c = document.createElement("canvas").getContext("2d"), ok = true;
    [["paperf", '"Paperf"'], ["funnel", '"Funnel Sans for comparison"']].forEach(function (f) {
      if (!document.fonts.check('400 200px ' + f[1])) { ok = false; return; }
      c.font = "400 200px " + f[1] + ", monospace";
      check[f[0]].forEach(function (p) { if (Math.abs(c.measureText(p[0]).width / 200 - p[1]) > 0.004) ok = false; });
    });
    var note = $("#pf-stale"); if (note) note.hidden = ok;
  }
  if (document.fonts && document.fonts.load) {
    Promise.all([document.fonts.load('400 200px "Paperf"', "O0"), document.fonts.load('400 200px "Funnel Sans for comparison"', "O0")]).then(trueFonts, trueFonts);
  }

  // ---- section bar: mark the section in view
  var links = all("#pf-bar a[href^='#']"), secs = links.map(function (a) { return document.getElementById(a.getAttribute("href").slice(1)); });
  if ("IntersectionObserver" in window) {
    var seen = {};
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { seen[e.target.id] = e.isIntersecting; });
      var cur = null;
      secs.forEach(function (s) { if (s && seen[s.id] && !cur) cur = s.id; });
      links.forEach(function (a) { if (a.getAttribute("href") === "#" + cur) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); });
    }, { rootMargin: "-140px 0px -55% 0px" });
    secs.forEach(function (s) { if (s) io.observe(s); });
  }

  // ---- compare: a divider that can be dragged, or moved with the keys
  var cmp = $("#pf-compare");
  function setPos(p) { p = Math.max(0, Math.min(100, p)); cmp.style.setProperty("--pos", p + "%"); cmp.setAttribute("aria-valuenow", Math.round(p)); }
  function fromEvent(e) { var r = cmp.getBoundingClientRect(); setPos((e.clientX - r.left) / r.width * 100); }
  cmp.addEventListener("pointerdown", function (e) { cmp.setPointerCapture(e.pointerId); fromEvent(e); });
  cmp.addEventListener("pointermove", function (e) { if (cmp.hasPointerCapture(e.pointerId)) fromEvent(e); });
  cmp.addEventListener("keydown", function (e) {
    var v = +cmp.getAttribute("aria-valuenow");
    if (e.key === "ArrowLeft") setPos(v - 5); else if (e.key === "ArrowRight") setPos(v + 5); else if (e.key === "Home") setPos(0); else if (e.key === "End") setPos(100); else return;
    e.preventDefault();
  });

  // ---- tester
  var text = $("#pf-text"), presets = {{PRESETS}};
  var box = $("#pf-presets");
  function feats() {
    var on = {};
    all("#pf-tester [data-f]").forEach(function (c) { on[c.dataset.f] = c.checked; });
    var f = ['"calt" ' + (on.calt ? 1 : 0)];
    ["ss01", "ss02", "ss03", "pnum"].forEach(function (k) { if (on[k]) f.push('"' + k + '" 1'); });
    text.style.fontFeatureSettings = f.join(", ");
  }
  presets.forEach(function (p, i) {
    var b = document.createElement("button");
    b.type = "button"; b.textContent = p[0]; b.setAttribute("aria-pressed", i === 0);
    b.addEventListener("click", function () {
      text.textContent = p[1];
      all("#pf-presets button").forEach(function (o) { o.setAttribute("aria-pressed", o === b); });
    });
    box.appendChild(b);
  });
  text.textContent = presets[0][1];
  $("#pf-size").addEventListener("input", function (e) { text.style.fontSize = e.target.value + "px"; });
  $("#pf-weight").addEventListener("input", function (e) { text.style.fontWeight = e.target.value; });
  all("#pf-tester [data-f]").forEach(function (c) { c.addEventListener("change", feats); });
  text.addEventListener("paste", function (e) { e.preventDefault(); var t = (e.clipboardData || window.clipboardData).getData("text"); document.execCommand("insertText", false, t); });
  if (window.matchMedia("(max-width: 900px)").matches) { $("#pf-size").value = 30; }
  feats();

  // ---- weight: letters near the pointer grow heavier
  var line = $("#pf-axis-line"), range = $("#pf-axis-range"), val = $("#pf-axis-val"), words = "In force from 1 January 2027";
  words.split("").forEach(function (ch) { var s = document.createElement("span"); s.textContent = ch; s.setAttribute("aria-hidden", "true"); line.appendChild(s); });
  var spans = [].slice.call(line.children), calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  function flat(w) { spans.forEach(function (s) { s.style.setProperty("--w", w); }); val.textContent = w; }
  range.addEventListener("input", function () { flat(+range.value); });
  if (!calm) {
    line.addEventListener("pointermove", function (e) {
      var base = +range.value;
      spans.forEach(function (s) {
        var r = s.getBoundingClientRect(), d = Math.hypot(e.clientX - (r.left + r.width / 2), e.clientY - (r.top + r.height / 2));
        var k = Math.exp(-(d * d) / (2 * 150 * 150));
        s.style.setProperty("--w", Math.round(base + (800 - base) * k));
      });
    });
    line.addEventListener("pointerleave", function () { flat(+range.value); });
  }

  // ---- characters
  var bg = $("#pf-bg"), bgn = $("#pf-bg-n");
  function show(el) { if (!el.dataset || !el.dataset.c) return; bg.textContent = el.textContent; bgn.textContent = "U+" + el.dataset.c; }
  $("#pf-glyphs").addEventListener("pointerover", function (e) { show(e.target); });
  $("#pf-glyphs").addEventListener("focusin", function (e) { show(e.target); });

  // ---- copy
  all("[data-pf-copy]").forEach(function (b) {
    b.addEventListener("click", function () {
      var t = document.getElementById(b.dataset.pfCopy).textContent;
      if (navigator.clipboard) navigator.clipboard.writeText(t).then(function () { b.textContent = "Copied"; setTimeout(function () { b.textContent = "Copy"; }, 1400); });
    });
  });
})();
