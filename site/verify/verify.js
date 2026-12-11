/* The Verify page. Reads an agreement record in the browser and says where the agreement stands.
 * It uses the same reading as the status badge (up-badge.js) and the reference engine (up-engine.js).
 * Nothing is uploaded: a chosen file is read on this machine, and an address is fetched by this browser.
 * Every word from a record is written to the page as text, never as markup. Apache-2.0. */
(function () {
  "use strict";
  var page = document.getElementById("vf"); if (!page) return;
  var Badge = window.customElements && customElements.get("up-badge");
  if (!Badge || !Badge.read || !window.UP || !window.UP.Evaluator) { page.classList.add("vf-static"); return; }
  page.classList.add("vf-live");

  var out = document.getElementById("vf-out"), file = document.getElementById("vf-file"), pick = document.getElementById("vf-pick"),
      form = document.getElementById("vf-url"), addr = document.getElementById("vf-addr"),
      chips = [].slice.call(page.querySelectorAll("[data-example]")),
      badge = document.getElementById("vf-badge"), snippet = document.getElementById("vf-snippet"), snipNote = document.getElementById("vf-snippet-note");
  var EXAMPLES = "/verify/examples/", HOME = "https://universalpaper.org", MAX = 1000000;
  var MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
  var ROLES = { aggregator: "Aggregator", supplier: "Supplier", member: "Member" };
  var SAY = { active: "Active", executed: "Signed", proposed: "Proposed", lapsed: "Lapsed", expired: "Ended", terminated: "Terminated", suspended: "Suspended" };
  var cur = null, date = "", turn = 0, last = null, asked = false;
  var lastMore = null, given = "", cmpOpen = false, histAll = false, pricesAll = false;
  var TICK = '<svg viewBox="0 0 12 12" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 6.4l2.6 2.6L10 3.4"/></svg>';
  var CROSS = '<svg viewBox="0 0 12 12" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M3 3l6 6M9 3L3 9"/></svg>';
  var DASH = '<svg viewBox="0 0 12 12" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M3 6h6"/></svg>';
  var SEAL = '<svg viewBox="0 0 36 36" aria-hidden="true"><circle class="vf-tr" cx="18" cy="18" r="15"/><circle class="vf-arc" cx="18" cy="18" r="15" pathLength="100"/><circle class="vf-core" cx="18" cy="18" r="5"/><path class="vf-g vf-g-ok" pathLength="100" d="M11.6 18.7l4.2 4.2 8.6-9.3"/><path class="vf-g vf-g-no" d="M13 13l10 10M23 13L13 23"/></svg>';
  var DAY = 864e5, FAR = "9999-12-31T23:59:59Z";
  var fresh = false, range = null, drag = null, look = "seal";
  var stack = document.getElementById("vf-stack"), stage = document.getElementById("vf-stage");

  function el(name, cls, text) { var e = document.createElement(name); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function day(iso) { var m = /^(\d{4})-(\d{2})-(\d{2})/.exec(iso || ""); return m ? MONTHS[+m[2] - 1] + " " + (+m[3]) + ", " + m[1] : String(iso); }
  function two(n) { return (n < 10 ? "0" : "") + n; }
  function today() { var d = new Date(); return d.getFullYear() + "-" + two(d.getMonth() + 1) + "-" + two(d.getDate()); }
  function at() { return date ? date + "T23:59:59Z" : new Date().toISOString().replace(/\.\d+Z$/, "Z"); }
  function shortKey(k) { var h = String(k || "").replace(/^ed25519:/, ""); return h.length > 16 ? h.slice(0, 8) + "…" + h.slice(-6) : h; }
  function plural(n, one, many) { return n + " " + (n === 1 ? one : many); }
  function sentence(r) { return r.head + (r.tail ? (r.join || ", ") + r.tail : ""); }
  function money(p) { return p.currency === "USD" ? "$" + p.value : p.value + " " + p.currency; }
  function normKey(k) { return String(k || "").replace(/\s+/g, "").toLowerCase().replace(/^ed25519:/, ""); }
  function ms(d) { return Date.parse(String(d).length === 10 ? d + "T00:00:00Z" : d); }
  function iso(n) { return new Date(n).toISOString().slice(0, 10); }
  function pc(n) { return Math.max(0, Math.min(100, (n - range.lo) / (range.hi - range.lo) * 100)); }
  /* The ring: how much of the term has run on the date asked about. A tick inside it only when in force and verified. */
  function dressSeal(node, r) {
    var p = r.progress != null ? r.progress : r.tone === "bad" ? 1 : 0, arc = node.querySelector(".vf-arc");
    node.setAttribute("data-g", r.tone === "bad" ? "no" : r.tone === "ok" && r.verified ? "ok" : "");
    if (arc) { arc.style.strokeDashoffset = String(100 - Math.round(p * 100)); arc.style.opacity = p > 0.004 ? "1" : "0"; }
  }
  function claimWords(c) {
    var t = c && c.type, d = (c && c.data) || {};
    return t === "UP:Termination-Convenience/notice" ? ["Notice to end given by ", "Notice to end acknowledged by "]
      : t === "UP:Tier-Selection/selects" ? ["Tier " + (d.option || "") + " claimed by ", "Tier " + (d.option || "") + " acknowledged by "]
      : ["Statement made by ", "Statement acknowledged by "];
  }

  /* ---- what the record sets on the date, and how it got there. All of it comes from the engine's own run. ---- */
  function more(r, t) {
    var x = { tier: "", prices: [], byTier: false, lines: [] };
    if (!r.verified || r.state === "early") return x;
    try {
      var ev = cur.ev || (cur.ev = new UP.Evaluator(new UP.Bundle(cur.data))), names = {}, steps = ev.run(r.chain), byHash = {}, was = "none";
      (r.parties || []).forEach(function (p) { names[p.key] = p.name; });
      var snaps = UP.snapshot(ev, t).chains || [], S = ev.stateAt(r.chain, t), ag = ev.agreement(S) || {};
      var snap = snaps.filter(function (c) { return c.state_hash === r.state_fingerprint; })[0];
      /* A price is only shown while the agreement is in force on the date asked about. */
      if (snap && r.state === "active") {
        var sel = snap.selections || {};
        x.tier = Object.keys(sel).map(function (k) { return sel[k]; }).filter(function (v, i, a) { return a.indexOf(v) === i; }).join(", ");
        x.prices = (snap.prices || []).map(function (p) { return { item: (p.item.scheme ? p.item.scheme + " " : "") + p.item.id, price: money(p.price) }; });
      }
      /* An agreement that sets prices by tier (the published Term UP:Tiers) has no single price: list each tier's. */
      if (!x.prices.length && r.state === "active") (ag.clauses || []).forEach(function (c) {
        if (c.term !== "UP:Tiers" || !c.params || !Array.isArray(c.params.prices)) return;
        c.params.prices.forEach(function (p) {
          if (!p || !p.item || !p.by) return;
          x.byTier = true;
          x.prices.push({ item: (p.item.scheme ? p.item.scheme + " " : "") + p.item.id, tiers: Object.keys(p.by).map(function (k) { return [k, money(p.by[k])]; }) });
        });
      });
      steps.forEach(function (s) { byHash[s.event_hash] = s; });
      steps.forEach(function (s) {
        var e = s.event; if (e.at > t) return;
        var who = (names[e.by] || "a key that is not a party") + ((e.sigs || []).some(function (g) { return g.mandate; }) ? ", through its agent" : "");
        var target = e.kind === "accept" ? byHash[e.body && e.body.target] : null;
        var claim = e.kind === "attest" ? e.body && e.body.claim : target && target.event.body && target.event.body.claim, say;
        if (!s.accepted) { x.lines.push({ at: e.at, say: "Refused and not counted. From " + who, why: s.reason, refused: true }); return; }
        if (e.kind === "propose") say = s.index ? "Change proposed by " + who : "Proposed by " + who + (s.state.status === "executed" ? " and signed by every party" : "");
        else if (e.kind === "attest") say = claimWords(claim)[0] + who;
        else if (e.kind === "accept" && claim) say = claimWords(claim)[1] + who;
        else if (e.kind === "accept") say = (target && target.index ? "Change signed by " : "Signed by ") + who + (was !== "executed" && s.state.status === "executed" ? ". Every party has now signed" : "");
        else say = e.kind.charAt(0).toUpperCase() + e.kind.slice(1) + " by " + who;
        was = s.state.status;
        x.lines.push({ at: e.at, say: say });
      });
      var first = cur.data.chains[cur.pos][0];
      if (r.window) {
        x.lines.push({ at: r.window.start, set: ["Term begins", "Term began"] });
        if (r.window.end) x.lines.push({ at: r.window.end, set: S && S.ends_at ? ["Ends, when the notice runs out", "Ended, when the notice ran out"] : ["Term ends", "Term ended"] });
      } else if (first.body && first.body.expires && (r.state === "proposed" || r.state === "lapsed")) {
        x.lines.push({ at: first.body.expires, set: ["Offer runs out if not signed", "Offer ran out, not signed"] });
      }
      x.lines.forEach(function (l, i) { l.i = i; l.later = l.at > t; if (l.set) l.say = l.set[l.later ? 0 : 1]; });
      x.lines.sort(function (a, b) { return a.at < b.at ? -1 : a.at > b.at ? 1 : a.i - b.i; });
    } catch (e) { if (window.console) console.error("Verify: the record's history could not be listed", e); }
    return x;
  }
  /* For the term line: every event of this agreement whatever the date asked about, and each start and end its term has had.
     Worked out once for a record, so the line keeps one scale while the date moves. */
  function marksOf(pos) {
    cur.marks = cur.marks || {};
    if (cur.marks[pos]) return cur.marks[pos];
    var m = { ticks: [], pts: [] }, keep = cur.pos;
    try {
      var r2 = Badge.read(cur.data, pos, FAR), seen = {};
      if (r2.verified) {
        cur.pos = pos;
        more(r2, FAR).lines.forEach(function (l) { if (!l.set) { m.ticks.push(l); m.pts.push(ms(l.at)); } });
        m.ticks.slice(0, 12).forEach(function (l) {
          if (seen[l.at]) return; seen[l.at] = 1;
          var rr = Badge.read(cur.data, pos, l.at);
          if (rr.window) { m.pts.push(ms(rr.window.start)); if (rr.window.end) m.pts.push(ms(rr.window.end)); }
        });
        var first = cur.data.chains[pos][0];
        if (first.body && first.body.expires) m.pts.push(ms(first.body.expires));
      }
    } catch (e) { if (window.console) console.error("Verify: the term line could not be drawn", e); }
    cur.pos = keep;
    return cur.marks[pos] = m;
  }
  function paintBar(term, r, d) {
    var w = r.window, span = term.querySelector(".vf-span"), fill = term.querySelector(".vf-fill"), knob = term.querySelector(".vf-knob"),
        a = term.querySelector(".vf-end-a"), b = term.querySelector(".vf-end-b"), n = ms(d), t = d + "T23:59:59Z";
    if (w) {
      var s0 = ms(w.start), e0 = w.end ? ms(w.end) : range.hi;
      span.hidden = fill.hidden = false; span.style.left = fill.style.left = pc(s0) + "%"; span.style.width = (pc(e0) - pc(s0)) + "%";
      fill.style.width = Math.max(0, pc(Math.min(n + DAY, e0)) - pc(s0)) + "%"; span.classList.toggle("vf-open", !w.end);
      a.textContent = (n < s0 ? "Starts " : "Started ") + day(w.start); b.textContent = w.end ? (n + DAY > e0 ? "Ended " : "Ends ") + day(w.end) : "No end date";
    } else {
      span.hidden = fill.hidden = true;
      a.textContent = r.first ? "First event " + day(r.first) : ""; b.textContent = "";
    }
    knob.style.left = pc(n + DAY / 2) + "%";
    term.querySelector(".vf-bubble").textContent = day(d);
    [].forEach.call(term.querySelectorAll(".vf-mk"), function (k) { k.classList.toggle("vf-later", k.getAttribute("data-at") > t); });
    var tr = term.querySelector(".vf-track");
    tr.setAttribute("aria-valuenow", String(Math.round(n / DAY))); tr.setAttribute("aria-valuetext", day(d) + ". " + sentence(r) + ".");
  }
  function termBar(r) {
    var on = date || today(), m = marksOf(cur.pos), pts = m.pts.concat([ms(on), ms(today())]);
    if (r.first) pts.push(ms(r.first));
    if (r.window) { pts.push(ms(r.window.start)); if (r.window.end) pts.push(ms(r.window.end)); }
    var lo = Math.min.apply(null, pts), hi = Math.max.apply(null, pts);
    if (r.window && !r.window.end) hi = Math.max(hi, ms(r.window.start) + 365 * DAY, ms(on) + 120 * DAY);
    if (hi - lo < 90 * DAY) hi = lo + 90 * DAY;
    var pad = (hi - lo) * 0.05;
    range = { lo: Math.floor((lo - pad) / DAY) * DAY, hi: Math.ceil((hi + pad) / DAY) * DAY, snaps: [ms(today())] };
    var term = el("div", "vf-term"), tr = el("div", "vf-track"), sp = el("i", "vf-span"), fi = el("i", "vf-fill"), kn = el("span", "vf-knob");
    tr.tabIndex = 0; tr.setAttribute("role", "slider"); tr.setAttribute("aria-label", "The day to read the agreement on");
    tr.setAttribute("aria-valuemin", String(Math.round(range.lo / DAY))); tr.setAttribute("aria-valuemax", String(Math.round(range.hi / DAY)));
    tr.appendChild(el("i", "vf-rail")); tr.appendChild(sp); tr.appendChild(fi);
    m.ticks.forEach(function (l) {
      var k = el("b", "vf-mk" + (l.refused ? " vf-refused" : "")); k.style.left = pc(ms(l.at)) + "%"; k.setAttribute("data-at", l.at); k.setAttribute("data-day", l.at.slice(0, 10));
      k.title = day(l.at) + ". " + l.say.replace(/\.$/, "") + "."; tr.appendChild(k); range.snaps.push(ms(l.at.slice(0, 10)));
    });
    if (r.window) { range.snaps.push(ms(r.window.start.slice(0, 10))); if (r.window.end) range.snaps.push(ms(r.window.end.slice(0, 10))); }
    if (date) { var nowTick = el("i", "vf-now"); nowTick.style.left = pc(ms(today()) + DAY / 2) + "%"; nowTick.appendChild(el("span", null, "Today")); tr.appendChild(nowTick); }
    kn.appendChild(el("span", "vf-bubble")); tr.appendChild(kn); term.appendChild(tr);
    var ends = el("div", "vf-ends"); ends.appendChild(el("span", "vf-end-a")); ends.appendChild(el("span", "vf-end-b")); term.appendChild(ends);
    paintBar(term, r, on);
    return term;
  }
  /* While the line is dragged, only the headline, the ring and the line itself follow. The whole answer is redrawn on release. */
  function preview(d) {
    var s = out.querySelector(".vf-sheet"), term = s && s.querySelector(".vf-term"); if (!term || !cur) return;
    var r; try { r = Badge.read(cur.data, cur.pos, d + "T23:59:59Z"); } catch (e) { return; }
    if (!r.verified) return;
    s.setAttribute("data-tone", r.tone);
    var a = s.querySelector(".vf-answer"), inp = document.getElementById("vf-date");
    a.querySelector("b").textContent = r.head; a.querySelector("span").textContent = r.tail ? (r.join || ", ") + r.tail : "";
    dressSeal(s.querySelector(".vf-seal"), r); paintBar(term, r, d); if (inp) inp.value = d;
  }
  function markKeys(root) {
    var want = normKey(given), say = root.querySelector("#vf-key-say"), hit = "";
    [].forEach.call(root.querySelectorAll(".vf-party"), function (p) {
      var ok = !!want && normKey(p.getAttribute("data-key")) === want, m = p.querySelector(".vf-match");
      if (m) m.hidden = !ok; if (ok) hit = p.getAttribute("data-name");
    });
    if (say) {
      say.textContent = !want ? "" : hit ? "It is the key beside " + hit + " in this record." : "No party in this record has this key.";
      say.setAttribute("data-ok", !want ? "" : hit ? "true" : "false");
    }
  }
  function copy(text, button, done) {
    var was = button.textContent;
    function say(ok) { button.textContent = ok ? done : "Select and copy"; setTimeout(function () { button.textContent = was; }, 1600); }
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(function () { say(true); }, function () { say(false); }); else say(false);
  }

  /* ---- where a record comes from ---- */
  function sourceLine(meta) {
    return meta.kind === "example" ? "Example record. Every name in it is made up."
      : meta.kind === "file" ? "Your file, " + meta.name + ". It stayed on this machine."
      : "From " + meta.host + ". Fetched by your browser.";
  }
  function fromText(text, meta) {
    if (text.length > MAX) return fail(meta, "This file is too large to check here.", "The page reads records up to 1 MB. Larger ones can be checked with the command line tool.");
    var data;
    try { data = JSON.parse(text); } catch (e) { return fail(meta, "This is not an agreement record.", "The file could not be read as data."); }
    if (!data || data.type !== "Bundle" || !Array.isArray(data.chains) || !data.chains.length)
      return fail(meta, "This is not an agreement record.", "A record is the file that holds an agreement, its events and its signatures.");
    var pos = 0, want = meta.chain;
    if (/^sha256:/.test(want || "")) data.chains.forEach(function (c, i) { try { if (c.length && UP.contentHash(c[0]) === want) pos = i; } catch (e) {} });
    else if (want && +want > 0 && +want < data.chains.length) pos = +want;
    cur = { data: data, meta: meta, pos: pos }; histAll = pricesAll = false; fresh = true;
    show();
  }
  function fromUrl(url, meta) {
    var t = ++turn; busy(meta);
    fetch(url, { credentials: "omit", cache: "no-cache" }).then(function (res) { if (!res.ok) throw new Error("fetch"); return res.text(); })
      .then(function (text) { if (t === turn) fromText(text, meta); })
      .catch(function () {
        if (t === turn) fail(meta, "The record could not be read from here.",
          meta.kind === "example" ? "Try again in a moment." : "Its host may not let other sites read it, or the address may be wrong. Download the file, then drop it on this page.");
      });
  }
  function example(name) { fromUrl(EXAMPLES + name + ".json", { kind: "example", name: name, src: HOME + EXAMPLES + name + ".json" }); }
  function address(value, chain) {
    var u; try { u = new URL(value, location.href); } catch (e) { u = null; }
    if (!u || !/^https?:$/.test(u.protocol)) return fail({ kind: "url", host: "that address" }, "That is not a web address.", "Paste the full address of a record, starting with https.");
    fromUrl(u.href, { kind: "url", host: u.host, src: u.href, chain: chain });
  }
  function fromFile(f) {
    if (!f) return;
    var t = ++turn, meta = { kind: "file", name: f.name };
    if (f.size > MAX) return fail(meta, "This file is too large to check here.", "The page reads records up to 1 MB. Larger ones can be checked with the command line tool.");
    busy(meta);
    var r = new FileReader();
    r.onload = function () { if (t === turn) fromText(String(r.result), meta); };
    r.onerror = function () { if (t === turn) fail(meta, "The file could not be opened.", "Choose it again."); };
    r.readAsText(f);
  }

  /* ---- the sheet ---- */
  function sheet(tone) { var s = el("div", "vf-sheet"); s.setAttribute("data-tone", tone); return s; }
  function put(s, meta) {
    out.textContent = ""; out.appendChild(s);
    chips.forEach(function (c) { c.setAttribute("aria-pressed", String(!!meta && meta.kind === "example" && c.getAttribute("data-example") === meta.name)); });
    ["data-status", "data-verified", "data-until", "data-state-fingerprint"].forEach(function (k) { page.removeAttribute(k); });
    if (stack) stack.setAttribute("data-tone", s.getAttribute("data-tone"));
    /* On a narrow screen the answer is below the controls: bring it into view once the reader has asked for one. */
    if (asked && s.getAttribute("data-tone") !== "wait") {
      asked = false;
      var top = out.getBoundingClientRect().top;
      if (top > window.innerHeight * 0.55 || top < 0) out.scrollIntoView({ block: "start", behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
    }
  }
  function busy(meta) {
    var s = sheet("wait"), b = el("div", "vf-band"); b.appendChild(el("p", "vf-k", "Checking"));
    b.appendChild(el("p", "vf-answer", "Reading the record")); s.appendChild(b); put(s, meta);
  }
  function fail(meta, head, why) {
    cur = null; last = null;
    var s = sheet("bad"), band = el("div", "vf-band"); band.appendChild(el("p", "vf-k", "Not checked"));
    var lock = el("div", "vf-lock"), seal = el("span", "vf-seal"), words = el("div"); seal.innerHTML = SEAL; dressSeal(seal, { tone: "bad" }); lock.appendChild(seal);
    var a = el("p", "vf-answer"); a.appendChild(el("b", null, head)); words.appendChild(a); lock.appendChild(words); band.appendChild(lock);
    if (why) band.appendChild(el("p", "vf-note", why));
    s.appendChild(band); range = null;
    put(s, meta); page.setAttribute("data-status", "unreadable"); page.setAttribute("data-verified", "false");
    try { history.replaceState(null, "", location.pathname + location.hash); } catch (e) {}
    forBadge(null);
  }
  function show() {
    if (!cur) return;
    var all = [], t = at();
    try { for (var i = 0; i < cur.data.chains.length; i++) all.push(Badge.read(cur.data, i, t)); }
    catch (e) { return fail(cur.meta, "This record could not be read.", "It is shaped like a record, but the engine could not work through it."); }
    var r = all[cur.pos];
    if (r.state === "unreadable" || r.state === "missing") return fail(cur.meta, "This record could not be read.", r.tail ? r.tail.charAt(0).toUpperCase() + r.tail.slice(1) + "." : "");
    last = r;
    var x = lastMore = more(r, t);
    var s = sheet(r.tone);

    if (fresh) { s.classList.add("vf-new"); fresh = false; }
    var early = r.state === "early";
    var band = el("div", "vf-band");
    band.appendChild(el("p", "vf-k", sourceLine(cur.meta)));
    var lock = el("div", "vf-lock"), seal = el("span", "vf-seal"), words = el("div"); seal.innerHTML = SEAL; dressSeal(seal, r); lock.appendChild(seal);
    words.appendChild(el("h2", "vf-label", r.label));
    var a = el("p", "vf-answer"); a.appendChild(el("b", null, r.head)); a.appendChild(el("span", null, r.tail ? (r.join || ", ") + r.tail : ""));
    words.appendChild(a); lock.appendChild(words); band.appendChild(lock);

    if (early) {
      band.appendChild(el("p", "vf-ver", "The first event in this record is dated " + day(r.first) + ". Nothing in it applies before then."));
    } else {
      /* The three things checked, each as the engine found it. */
      var proof = el("div", "vf-proof"), g = r.groups || {}, ul = el("ul", "vf-checks");
      if (r.verified) { var tick = el("b", "vf-tick"); tick.innerHTML = TICK; tick.appendChild(document.createTextNode("Verified")); proof.appendChild(tick); }
      [["record", "Record is whole", "Record is broken", "Record"],
       ["signatures", r.signatures === 1 ? "1 signature matches" : (r.signatures || "All") + " signatures match", "A signature does not match", "Signatures"],
       ["terms", "Rules and Terms hold", "A rule is broken", "Rules and Terms"]].forEach(function (c, i) {
        var v = g[c[0]], li = el("li", v === true ? "vf-yes" : v === false ? "vf-no" : "vf-skip");
        li.style.setProperty("--i", String(i)); li.innerHTML = v === true ? TICK : v === false ? CROSS : DASH;
        li.appendChild(document.createTextNode(v === true ? c[1] : v === false ? c[2] : c[3] + " not reached")); ul.appendChild(li);
      });
      proof.appendChild(ul); band.appendChild(proof);
      if (r.verified) {
        var lim = el("p", "vf-lim", "This does not say who holds the keys. "), la = el("a", null, "What it cannot know"); la.href = "#limits"; lim.appendChild(la); band.appendChild(lim);
      } else band.appendChild(el("p", "vf-ver", "The engine does not accept this record, so it says nothing about the agreement."));
    }
    if (r.why) { var why = el("p", "vf-why"); why.appendChild(el("b", null, "The engine's reason. ")); why.appendChild(document.createTextNode(r.why)); band.appendChild(why); }
    s.appendChild(band);

    var time = el("div", "vf-time"), when = el("p", "vf-when"), lab = el("label", null, "As of "), inp = el("input");
    inp.type = "date"; inp.id = "vf-date"; inp.value = date || today(); lab.appendChild(inp); lab.appendChild(el("span", "vf-print-date", day(date || today()))); when.appendChild(lab);
    if (date) {
      var back = el("button", "vf-link", "Back to today"); back.type = "button"; back.setAttribute("data-act", "today"); when.appendChild(back);
      when.appendChild(el("span", "vf-fine", "Read at the end of that day, UTC."));
    } else when.appendChild(el("span", "vf-fine", r.verified ? "Today, by your clock. Drag the line to ask about another day." : "Today, by your clock."));
    time.appendChild(when);
    range = null;
    if (r.verified) time.appendChild(termBar(r));
    s.appendChild(time);

    var dl = el("dl", "vf-rows");
    function row(k) { var d = el("div"); d.appendChild(el("dt", null, k)); var dd = el("dd"); d.appendChild(dd); dl.appendChild(d); return dd; }
    if (r.parties && r.parties.length) {
      var pd = row("Parties");
      r.parties.forEach(function (y) {
        var line = el("p", "vf-party"); line.setAttribute("data-key", y.key); line.setAttribute("data-name", y.name);
        line.appendChild(el("span", "vf-role", ROLES[y.role] || y.role)); line.appendChild(el("span", "vf-name", y.name));
        var k = el("button", "vf-key", "key " + shortKey(y.key)); k.type = "button"; k.title = "Copy the full key"; k.setAttribute("data-copy-key", y.key); line.appendChild(k);
        var m = el("span", "vf-match"); m.innerHTML = TICK; m.appendChild(document.createTextNode("Matches the key you pasted")); m.hidden = true; line.appendChild(m);
        pd.appendChild(line);
      });
      var cmp = el("div", "vf-cmp");
      if (cmpOpen || given) {
        var kl = el("label", null, "A key a party gave you"), ki = el("input");
        ki.type = "text"; ki.id = "vf-key"; ki.value = given; ki.spellcheck = false; ki.autocomplete = "off"; ki.placeholder = "Paste it here";
        kl.appendChild(ki); cmp.appendChild(kl);
        var ks = el("p"); ks.id = "vf-key-say"; ks.setAttribute("aria-live", "polite"); cmp.appendChild(ks);
      } else {
        var kb = el("button", "vf-link", "Compare a key a party gave you"); kb.type = "button"; kb.setAttribute("data-act", "cmp"); cmp.appendChild(kb);
      }
      pd.appendChild(cmp);
    }
    if (r.window) row("In force").textContent = day(r.window.start) + (r.window.end ? " to " + day(r.window.end) : ", with no end date") + (r.noticed ? ". Notice to end it was given." : "");
    if (r.parents && r.parents.length) {
      var dep = row("Depends on");
      r.parents.forEach(function (y, i) {
        var pos = -1, words = y.label + " (" + (SAY[y.status] || "not in force").toLowerCase() + ")";
        all.forEach(function (z, j) { if (z.chain === y.chain) pos = j; });
        if (i) dep.appendChild(document.createTextNode(", "));
        if (pos >= 0) { var pb = el("button", "vf-link vf-plain", words); pb.type = "button"; pb.setAttribute("data-pos", pos); dep.appendChild(pb); }
        else dep.appendChild(document.createTextNode(words));
      });
    }
    if (x.prices.length) {
      var prd = row(x.byTier ? "Prices" : "Price"), cap = pricesAll ? x.prices.length : Math.min(4, x.prices.length);
      if (x.tier) prd.appendChild(el("p", "vf-tier", "Tier " + x.tier));
      x.prices.slice(0, cap).forEach(function (p) { var line = el("p", "vf-price"); line.appendChild(el("span", null, p.item));
        if (p.tiers) { var ts = el("span", "vf-tiers"); p.tiers.forEach(function (tp) { var one = el("span"); one.appendChild(el("i", null, tp[0])); one.appendChild(el("b", null, tp[1])); ts.appendChild(one); }); line.appendChild(ts); }
        else line.appendChild(el("b", null, p.price));
        prd.appendChild(line); });
      if (cap < x.prices.length) { var ab = el("button", "vf-link", "Show all " + x.prices.length + " items"); ab.type = "button"; ab.setAttribute("data-act", "prices"); prd.appendChild(ab); }
      prd.appendChild(el("small", null, x.byTier ? "By tier, on this date. A member pays the price for its own tier." : "What this record sets on this date."));
    }
    if (x.lines.length) {
      var hd = row("History"), ol = el("ol", "vf-hist"), hide = !histAll && x.lines.length > 6 ? x.lines.length - 5 : 0, on = date || today();
      if (hide) { var mb = el("button", "vf-link", "Show " + hide + " earlier"); mb.type = "button"; mb.setAttribute("data-act", "hist"); hd.appendChild(mb); }
      x.lines.slice(hide).forEach(function (l) {
        var li = el("li", l.refused ? "vf-refused" : l.later ? "vf-later" : ""), b = el("button"); b.type = "button"; b.setAttribute("data-day", l.at.slice(0, 10));
        if (l.at.slice(0, 10) === on) b.setAttribute("aria-current", "date");
        b.appendChild(el("time", null, day(l.at))); b.appendChild(el("span", null, l.say.replace(/\.$/, "") + "."));
        li.appendChild(b); if (l.why) li.appendChild(el("small", null, l.why)); ol.appendChild(li);
      });
      hd.appendChild(ol); hd.appendChild(el("small", "vf-hint", "Pick a line to read the agreement as of that day."));
    }
    if (r.events != null && !early) {
      var cd = row("Checked");
      cd.textContent = r.verified ? plural(r.events, "event", "events") + " and " + plural(r.signatures, "signature", "signatures") + ", by the reference engine in your browser."
        : "Not accepted by the reference engine in your browser.";
      if (r.refused && r.verified) cd.appendChild(el("small", null, plural(r.refused, "event in the record was refused and does not count.", "events in the record were refused and do not count.")));
    }
    if (r.state_fingerprint) {
      var fd = row("Reference"), fp = el("code", "vf-fp"), cut = Math.ceil(r.state_fingerprint.length / 2);
      fp.appendChild(el("span", null, r.state_fingerprint.slice(0, cut))); fp.appendChild(el("span", null, r.state_fingerprint.slice(cut))); fd.appendChild(fp);
      fd.appendChild(el("small", null, "The state fingerprint. Anyone who checks this record gets the same value."));
    }
    s.appendChild(dl);

    if (all.length > 1) {
      var also = el("div", "vf-also"); also.appendChild(el("p", "vf-k", "In this record, " + plural(all.length, "agreement", "agreements")));
      var ul = el("ul");
      all.forEach(function (x, i) {
        var li = el("li"), b = el("button"); b.type = "button"; b.setAttribute("data-pos", i); b.setAttribute("data-tone", x.tone);
        if (i === cur.pos) b.setAttribute("aria-current", "true");
        b.appendChild(el("span", "vf-dot")); b.appendChild(el("span", "vf-also-name", x.label)); b.appendChild(el("span", "vf-also-say", sentence(x)));
        li.appendChild(b); ul.appendChild(li);
      });
      also.appendChild(ul); s.appendChild(also);
    }

    s.appendChild(el("p", "vf-print", "Checked " + new Date().toLocaleString(undefined, { month: "long", day: "numeric", year: "numeric", hour: "numeric", minute: "2-digit" }) +
      " in a browser, with the Universal Paper reference engine. Verified means the record is whole and every signature matches a key in it. It does not say who holds those keys. Anyone can run the same check at universalpaper.org/verify."));
    markKeys(s);
    var acts = el("div", "vf-acts");
    var c1 = el("button", "vf-btn", "Copy this answer"); c1.type = "button"; c1.setAttribute("data-act", "copy"); acts.appendChild(c1);
    var c2 = el("button", "vf-btn vf-quiet", "Print"); c2.type = "button"; c2.setAttribute("data-act", "print"); acts.appendChild(c2);
    if (r.verified && !early) { var c3 = el("a", "vf-btn vf-quiet", "Put it on your page"); c3.href = "#badge"; acts.appendChild(c3); }
    s.appendChild(acts);

    put(s, cur.meta);
    page.setAttribute("data-status", r.state); page.setAttribute("data-verified", String(!!r.verified));
    if (r.window && r.window.end) page.setAttribute("data-until", r.window.end);
    if (r.state_fingerprint) page.setAttribute("data-state-fingerprint", r.state_fingerprint);
    forBadge(r);
    try {
      var q = cur.meta.kind === "url" ? "?src=" + encodeURIComponent(cur.meta.src) + (cur.pos ? "&chain=" + encodeURIComponent(r.chain) : "") + (date ? "&at=" + date : "") : "";
      history.replaceState(null, "", location.pathname + q + location.hash);
    } catch (e) {}
  }
  function answerText(r) {
    var lines = [r.label, sentence(r) + "." + (r.verified && r.state !== "early" ? " Verified." : ""), "As of " + day(date || today()) + "."];
    (r.parties || []).forEach(function (x) { lines.push((ROLES[x.role] || x.role) + ": " + x.name + " (key " + shortKey(x.key) + ")"); });
    if (r.window) lines.push("In force: " + day(r.window.start) + (r.window.end ? " to " + day(r.window.end) : ", with no end date"));
    var x = lastMore || { prices: [] };
    if (x.tier) lines.push("Tier: " + x.tier);
    x.prices.slice(0, 12).forEach(function (p) { lines.push((p.tiers ? "Prices by tier: " : "Price: ") + p.item + ", " + (p.tiers ? p.tiers.map(function (tp) { return tp[0] + " " + tp[1]; }).join(", ") : p.price)); });
    if (x.prices.length > 12) lines.push("And " + (x.prices.length - 12) + " more items.");
    if (r.why) lines.push("Reason: " + r.why);
    if (r.state_fingerprint) lines.push("State fingerprint: " + r.state_fingerprint);
    lines.push("Checked with the Universal Paper reference engine. Verified means the record is whole and every signature matches a key in it. It does not say who holds those keys.");
    lines.push("Check it yourself: " + HOME + "/verify/");
    return lines.join("\n");
  }

  /* ---- the badge section follows the record on the sheet ---- */
  function forBadge(r) {
    if (!badge || !snippet) return;
    var src = cur && cur.meta.src;
    if (r && cur) { badge.setAttribute("chain", String(cur.pos)); badge.bundle = cur.data; badge.hidden = false; } else badge.hidden = true;
    if (look === "seal") badge.removeAttribute("look"); else badge.setAttribute("look", look);
    if (look === "line") badge.removeAttribute("size"); else badge.setAttribute("size", "large");
    snippet.textContent = '<script src="' + HOME + '/badge/up-badge.js"\n        data-src="' + (src || "/agreements/your-record.json") + '"' +
      (cur && cur.pos && r ? '\n        data-chain="' + r.chain + '"' : "") + (look !== "seal" ? '\n        data-look="' + look + '"' : "") + " async></script>";
    if (snipNote) snipNote.textContent = (src ? "This line is filled in for the record above. " : "Put the record at an address anyone can read, then set data-src to it. ") +
      "The badge reads the color behind it and takes the surface that stands out.";
  }
  if (stage) stage.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("button[data-look], button[data-on]"); if (!b) return;
    var k = b.hasAttribute("data-look") ? "data-look" : "data-on";
    [].forEach.call(stage.querySelectorAll("button[" + k + "]"), function (o) { o.setAttribute("aria-pressed", String(o === b)); });
    if (k === "data-look") { look = b.getAttribute("data-look"); stage.setAttribute("data-look", look); forBadge(last); }
    else { stage.setAttribute("data-on", b.getAttribute("data-on")); if (badge.check) badge.check(); }
  });

  /* ---- controls ---- */
  pick.addEventListener("click", function () { file.click(); });
  file.addEventListener("change", function () { asked = true; fromFile(file.files && file.files[0]); file.value = ""; });
  form.addEventListener("submit", function (e) { e.preventDefault(); var v = addr.value.trim(); if (v) { asked = true; address(v); } });
  chips.forEach(function (c) { c.addEventListener("click", function () { asked = true; example(c.getAttribute("data-example")); }); });
  out.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("button"); if (!b) return;
    var act = b.getAttribute("data-act"), again;
    if (b.hasAttribute("data-pos")) { cur.pos = +b.getAttribute("data-pos"); histAll = pricesAll = false; show(); out.scrollIntoView({ block: "nearest", behavior: "smooth" }); }
    else if (b.hasAttribute("data-day")) {
      var d = b.getAttribute("data-day"); date = d === today() ? "" : d; show();
      again = out.querySelector('[data-day="' + d + '"]'); if (again) again.focus({ preventScroll: true });
    }
    else if (b.hasAttribute("data-copy-key")) copy(b.getAttribute("data-copy-key"), b, "Copied");
    else if (act === "cmp") { cmpOpen = true; show(); again = document.getElementById("vf-key"); if (again) again.focus(); }
    else if (act === "hist") { histAll = true; show(); }
    else if (act === "prices") { pricesAll = true; show(); }
    else if (act === "today") { date = ""; show(); }
    else if (act === "print") window.print();
    else if (act === "copy" && last) copy(answerText(last), b, "Copied");
  });
  out.addEventListener("input", function (e) { if (e.target.id === "vf-key") { given = e.target.value; markKeys(out); } });
  function setDay(d, keep) {
    date = d === today() ? "" : d; show();
    var tr = keep && out.querySelector(".vf-track"); if (tr) tr.focus({ preventScroll: true });
  }
  function slide(e) {
    var box = drag.tr.getBoundingClientRect(), f = Math.max(0, Math.min(1, (e.clientX - box.left) / box.width)), n = range.lo + f * (range.hi - range.lo);
    range.snaps.forEach(function (x) { if (Math.abs(pc(x + DAY / 2) / 100 - f) * box.width < 7) n = x + DAY / 2; });
    var d = iso(n); if (d !== drag.day) { drag.day = d; preview(d); }
  }
  out.addEventListener("pointerdown", function (e) {
    var tr = e.target.closest && e.target.closest(".vf-track"); if (!tr || !range || (e.button != null && e.button > 0)) return;
    e.preventDefault(); tr.focus({ preventScroll: true });
    try { tr.setPointerCapture(e.pointerId); } catch (x) {}
    drag = { tr: tr, day: "" }; tr.classList.add("vf-drag"); slide(e);
  });
  out.addEventListener("pointermove", function (e) { if (drag) slide(e); });
  function drop() { if (!drag) return; var d = drag.day; drag.tr.classList.remove("vf-drag"); drag = null; if (d) setDay(d, true); }
  out.addEventListener("pointerup", drop); out.addEventListener("pointercancel", drop);
  out.addEventListener("keydown", function (e) {
    if (!e.target.classList || !e.target.classList.contains("vf-track") || !range) return;
    var n = ms(date || today()), step = e.shiftKey ? 30 : 1, k = e.key;
    if (k === "ArrowLeft" || k === "ArrowDown") n -= step * DAY; else if (k === "ArrowRight" || k === "ArrowUp") n += step * DAY;
    else if (k === "PageDown") n -= 30 * DAY; else if (k === "PageUp") n += 30 * DAY;
    else if (k === "Home") n = range.lo; else if (k === "End") n = range.hi - DAY; else return;
    e.preventDefault(); setDay(iso(n), true);
  });
  function hot(e, on) {
    var b = e.target.closest && e.target.closest(".vf-hist button[data-day]"); if (!b) return;
    [].forEach.call(out.querySelectorAll('.vf-mk[data-day="' + b.getAttribute("data-day") + '"]'), function (k) { k.classList.toggle("vf-hot", on); });
  }
  out.addEventListener("mouseover", function (e) { hot(e, true); }); out.addEventListener("mouseout", function (e) { hot(e, false); });
  out.addEventListener("focusin", function (e) { hot(e, true); }); out.addEventListener("focusout", function (e) { hot(e, false); });
  out.addEventListener("change", function (e) {
    if (e.target.id !== "vf-date") return;
    var v = e.target.value; date = /^\d{4}-\d{2}-\d{2}$/.test(v) && v !== today() ? v : ""; show();
    var again = document.getElementById("vf-date"); if (again) again.focus();
  });
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("[data-copy-from]"); if (!b) return;
    copy(document.getElementById(b.getAttribute("data-copy-from")).textContent.replace(/\n\s+/g, " "), b, "Copied");
  });
  var depth = 0;
  function hasFile(e) { return e.dataTransfer && [].indexOf.call(e.dataTransfer.types || [], "Files") >= 0; }
  window.addEventListener("dragenter", function (e) { if (hasFile(e)) { depth++; page.classList.add("vf-drop"); } });
  window.addEventListener("dragleave", function (e) { if (hasFile(e) && --depth <= 0) { depth = 0; page.classList.remove("vf-drop"); } });
  window.addEventListener("dragover", function (e) { if (hasFile(e)) e.preventDefault(); });
  window.addEventListener("drop", function (e) {
    if (!hasFile(e)) return;
    e.preventDefault(); depth = 0; page.classList.remove("vf-drop"); asked = true; fromFile(e.dataTransfer.files[0]);
  });

  /* ---- start: a record named in the address, or the first example ---- */
  var q = new URLSearchParams(location.search), src = q.get("src");
  if (src && /^\d{4}-\d{2}-\d{2}$/.test(q.get("at") || "") && q.get("at") !== today()) date = q.get("at");
  if (src) { addr.value = src; address(src, q.get("chain")); } else example("standing");
  window.UPVerify = { check: function (data, name) { fromText(JSON.stringify(data), { kind: "file", name: name || "record.json" }); } };
})();
