/* Universal Paper Playground: one live example agreement.
 * Everything shown is worked out by the reference JavaScript engine (up-engine.js, unchanged) from the
 * agreement on the page: the contract text, the fingerprint, the signatures, the duties and the what-ifs.
 * The what-ifs use UP.simulate, so nothing hypothetical is ever signed. Apache-2.0. */
(function () {
  "use strict";
  var stage = document.getElementById("pg");
  if (!stage) return;
  var UP = window.UP, TERMS = window.UP_TERMS;
  if (!UP || !UP.Evaluator || !UP.Key || !TERMS) { stage.classList.add("pg-static"); return; }

  var T = {}; TERMS.forEach(function (t) { T[t.id] = t; });
  var ch = UP.contentHash, DEF = {};
  var lib = new UP.Bundle({ type: "Bundle", spec: UP.SPEC, terms: TERMS });
  /* Example keys, made from fixed words so the page is the same for everyone. Never use a key like this for real. */
  var kA = UP.Key.fromSeed("playground:aggregator:Hypothetical Purchasing Group");
  var kS = UP.Key.fromSeed("playground:supplier:Example Supply Co.");
  var MARCH = { start: "2027-03-01T00:00:00Z", end: "2027-04-01T00:00:00Z" };
  var MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];

  /* ---- The few things a reader can change ---- */
  var S = { bp: 200, pay: 30, rep: 15, years: 1, notice: 90, sales: 120000 };
  function days(v) { return v + " days"; }
  var LIVE = {
    rate:   { k: "bp",     min: 50,    max: 500,    step: 25,   px: 9,  name: "Fee rate",                say: function (v) { return v / 100 + "% of net sales"; } },
    pay:    { k: "pay",    min: 10,    max: 90,     step: 5,    px: 9,  name: "Days to pay the fee",     say: days },
    rep:    { k: "rep",    min: 5,     max: 45,     step: 5,    px: 11, name: "Days to send the report", say: days },
    end:    { k: "years",  min: 1,     max: 3,      step: 1,    px: 46, name: "Length of the agreement", say: function (v) { return v + (v === 1 ? " year" : " years"); } },
    notice: { k: "notice", min: 30,    max: 180,    step: 15,   px: 12, name: "Days of notice",          say: days },
    sales:  { k: "sales",  min: 10000, max: 500000, step: 5000, px: 5,  name: "March sales",             say: function (v) { return usd(String(v)); } }
  };
  /* Which parameter of which clause each one is, in the text and in the data */
  var IN_TEXT = { fee: { rate: "rate", due: "pay" }, reporting: { due: "rep" }, term: { end: "end" }, exit: { notice: "notice" } };
  var IN_DATA = { fee: { "params.rate": "rate", "params.due.count": "pay" }, reporting: { "params.due.count": "rep" }, term: { "params.end": "end" }, exit: { "params.notice.count": "notice" } };
  var AS_DATA = {
    rate: function () { return JSON.stringify(rateStr(S.bp)); },
    pay: function () { return String(S.pay); },
    rep: function () { return String(S.rep); },
    end: function () { return JSON.stringify(endIso(S.years)); },
    notice: function () { return String(S.notice); }
  };

  function rateStr(bp) { var s = "0." + ("0000" + bp).slice(-4); return s.replace(/0+$/, ""); }
  function endIso(years) { return (2027 + years) + "-01-01T00:00:00Z"; }
  function usd(value) { var p = String(value).split("."); return "$" + p[0].replace(/\B(?=(\d{3})+(?!\d))/g, ",") + (p[1] ? "." + p[1] : ""); }
  function day(iso) { var m = /^(\d{4})-(\d{2})-(\d{2})/.exec(iso); return m ? MONTHS[+m[2] - 1] + " " + (+m[3]) + ", " + m[1] : iso; }

  /* ---- The agreement, as data ---- */
  function agreement() {
    var month = { unit: "month", count: 1 };
    var clauses = [
      ["fee", "UP:Admin-Fee", { payer: "supplier", payee: "aggregator", rate: rateStr(S.bp), report_clause: "reporting", period: month, due: { unit: "day", count: S.pay }, rounding: { scale: 2, mode: "half-even" } }],
      ["reporting", "UP:Sales-Reporting", { reporter: "supplier", recipient: "aggregator", period: month, due: { unit: "day", count: S.rep } }],
      ["term", "UP:Fixed-Term", { start: "2027-01-01T00:00:00Z", end: endIso(S.years) }],
      ["exit", "UP:Termination-Convenience", { holders: ["aggregator", "supplier"], notice: { unit: "day", count: S.notice } }]
    ];
    return {
      type: "Agreement", spec: UP.SPEC, label: "Master agreement (example)",
      parties: [
        { role: "aggregator", party: { key: kA.public, name: "Hypothetical Purchasing Group" } },
        { role: "supplier", party: { key: kS.public, name: "Example Supply Co." } }
      ],
      clauses: clauses.map(function (c) { return { n: c[0], term: c[1], def: DEF[c[1]] || (DEF[c[1]] = ch(T[c[1]])), params: c[2] }; })
    };
  }

  /* ---- Ask the engine ---- */
  function find(list, duty) { for (var i = 0; i < list.length; i++) if (list[i].duty === duty && list[i].period.start === MARCH.start) return list[i]; return null; }
  function compute() {
    var ag = agreement();
    var issues = UP.agreementIssues(lib, ag);
    var genesis = { type: "Event", spec: UP.SPEC, kind: "propose", at: "2026-12-25T00:00:00Z", by: kA.public, body: { agreement: ag } };
    var sa = kA.signObj(genesis), ss = kS.signObj(genesis), bare = genesis;
    genesis = UP.attach(genesis, sa, ss);
    var data = { type: "Bundle", spec: UP.SPEC, terms: TERMS, chains: [[genesis]], disclosures: [] };
    var ev = new UP.Evaluator(new UP.Bundle(data));
    var step = ev.run(ch(genesis))[0];
    var whole = UP.snapshot(ev, "2040-01-01T00:00:00Z").chains[0];
    var report = { kind: "attest", at: "2027-04-02T00:00:00Z", by: kS.public, chain: 0, body: { claim: { type: "UP:Sales-Reporting/report", clause: "reporting", data: { period: MARCH, lines: [], total_net: { value: S.sales + ".00", currency: "USD" } } } } };
    var reported = UP.simulate(data, [report], "2027-04-03T00:00:00Z").final.chains[0].obligations;
    var notice = { kind: "attest", at: "2027-03-01T00:00:00Z", by: kS.public, chain: 0, body: { claim: { type: "UP:Termination-Convenience/notice", clause: "exit", data: {} } } };
    var noticed = UP.simulate(data, [notice], "2027-03-02T00:00:00Z").final.chains[0];
    var reports = 0, pays = 0;
    whole.obligations.forEach(function (o) { if (o.duty === "report") reports++; else if (o.duty === "pay") pays++; });
    var checks = step.checks || [], passed = 0, sigs = 0;
    checks.forEach(function (c) { if (c.passed) { passed++; if (/^sig-/.test(c.id)) sigs++; } });
    return {
      ag: ag, issues: issues, accepted: step.accepted, hash: ch(ag), sa: sa.sig, ss: ss.sig, data: data,
      bare: bare, sigA: sa, sigS: ss, last: checks[checks.length - 1] || null,
      pay: find(reported, "pay"), rep: find(whole.obligations, "report"),
      reports: reports, pays: pays, end: noticed.window && noticed.window.end,
      checks: checks.length, passed: passed, sigs: sigs
    };
  }

  /* ---- Live values ---- */
  var pills = [];
  function pill(id, fmt, el) {
    var L = LIVE[id];
    el = el || document.createElement("span");
    el.className = "pg-v";
    el.setAttribute("role", "slider");
    el.setAttribute("tabindex", "0");
    el.setAttribute("aria-label", L.name);
    el.setAttribute("aria-valuemin", L.min);
    el.setAttribute("aria-valuemax", L.max);
    el.setAttribute("data-live", id);
    pills.push({ el: el, id: id, fmt: fmt || null });
    return el;
  }
  function setText(node, s) { if (node.nodeType === 3) { if (node.nodeValue !== s) node.nodeValue = s; } else if (node.textContent !== s) node.textContent = s; }

  /* The contract text comes from the engine's own renderer. To put a live value inside it, find where each
     placeholder of the Term's template landed in the finished sentence. If that ever fails, show plain text. */
  function splitTemplate(tpl) {
    var parts = [], re = /\{\{([^}]+)\}\}/g, last = 0, m;
    while ((m = re.exec(tpl))) {
      if (m.index > last) parts.push({ s: tpl.slice(last, m.index) });
      parts.push({ p: m[1].split("|")[0].replace(/^\s+|\s+$/g, "") });
      last = re.lastIndex;
    }
    if (last < tpl.length) parts.push({ s: tpl.slice(last) });
    return parts;
  }
  function locate(parts, full) {
    var out = [], cur = 0, i, at, s;
    for (i = 0; i < parts.length; i++) {
      s = parts[i].s;
      if (s != null) {
        at = i === parts.length - 1 ? full.length - s.length : full.indexOf(s, cur);
        if (at < cur || full.substr(at, s.length) !== s) return null;
        if (i > 0 && parts[i - 1].s == null) out[i - 1] = full.slice(cur, at); else if (at !== cur) return null;
        out[i] = s; cur = at + s.length;
      } else if (i === parts.length - 1) { out[i] = full.slice(cur); cur = full.length; }
      else if (parts[i + 1].s == null) return null;
    }
    return cur === full.length ? out : null;
  }
  function textRow(p, name, term) {
    var tpl = T[term].render, parts = splitTemplate(tpl), nodes = null, map = IN_TEXT[name] || {};
    return function (clause) {
      var full = UP.renderTemplate(lib, tpl, clause.params), out = locate(parts, full);
      if (!out) { nodes = null; p.textContent = full; return; }
      if (!nodes) {
        p.textContent = ""; nodes = [];
        parts.forEach(function (part) {
          var n = part.p && map[part.p] ? pill(map[part.p]) : document.createTextNode("");
          p.appendChild(n); nodes.push(n);
        });
      }
      for (var i = 0; i < nodes.length; i++) setText(nodes[i], out[i]);
    };
  }

  /* The same clause as data. Only the live values ever change, so it is built once. */
  function dataRow(pre, clause) {
    var map = IN_DATA[clause.n] || {};
    function put(s, cls) { var e = document.createElement("span"); if (cls) e.className = cls; e.textContent = s; pre.appendChild(e); }
    function flat(o) { return Object.keys(o).every(function (k) { return o[k] === null || typeof o[k] !== "object"; }); }
    function val(v, path, ind) {
      if (map[path]) { pre.appendChild(pill(map[path], AS_DATA[map[path]])); return; }
      if (Array.isArray(v)) { put("["); v.forEach(function (x, i) { if (i) put(", "); val(x, path + "." + i, ind); }); put("]"); return; }
      if (v && typeof v === "object") {
        var keys = Object.keys(v), inline = flat(v);
        put(inline ? "{ " : "{\n");
        keys.forEach(function (k, i) {
          if (!inline) put(ind + "    ");
          put(JSON.stringify(k), "k"); put(": ");
          val(v[k], path ? path + "." + k : k, ind + "    ");
          if (i < keys.length - 1) put(inline ? ", " : ",\n"); else if (!inline) put("\n");
        });
        put(inline ? " }" : ind + "}");
        return;
      }
      put(typeof v === "string" ? JSON.stringify(v) : String(v));
    }
    pre.textContent = "";
    val(clause, "", "");
  }

  /* ---- The page address carries the six values, so a link opens the same agreement with the same fingerprint ---- */
  var ADDRESS = [["rate", "bp", "rate"], ["pay", "pay", "pay"], ["report", "rep", "rep"], ["years", "years", "end"], ["notice", "notice", "notice"], ["sales", "sales", "sales"]];
  function readAddress() {
    var any = false;
    try {
      var q = new URLSearchParams(location.search);
      ADDRESS.forEach(function (a) {
        if (!q.has(a[0])) return;
        var v = parseFloat(q.get(a[0])), L = LIVE[a[2]];
        if (!isFinite(v)) return;
        if (a[1] === "bp") v = v * 100;
        S[a[1]] = Math.max(L.min, Math.min(L.max, Math.round(v / L.step) * L.step));
        any = true;
      });
    } catch (e) {}
    return any;
  }
  function query() {
    /* Always all six, the starting values included: a link with values opens still, so both screens show the same agreement. */
    return "?" + ADDRESS.map(function (a) { return a[0] + "=" + (a[1] === "bp" ? S.bp / 100 : S[a[1]]); }).join("&");
  }
  var linkEl = document.getElementById("pg-link"), addressTimer = 0;
  function writeAddress() {
    clearTimeout(addressTimer);
    addressTimer = setTimeout(function () { try { history.replaceState(null, "", location.pathname + query() + location.hash); } catch (e) {} }, 250);
  }
  var arrived = readAddress();

  /* ---- Signatures cover one exact agreement. After a change, hold the last pair against the new text and
          let the engine say what it finds. A moment later the example keys sign the new text. ---- */
  var SITE = (function () { var a = stage.querySelector(".pg-term"); try { return a ? new URL(a.href).origin : ""; } catch (e) { return ""; } })();
  var AXIOM = { A1: "a1-composition", A2: "a2-unanimity", A3: "a3-chained-transitions", A4: "a4-determinism", A6: "a6-value-neutrality", A8: "a8-rendering-binding-ricardian", A9: "a9-bounded-delegation", A11: "a11-closed-evidence", A13: "a13-resolved-precedence" };
  function axiomLink(rule, words) {
    var a = document.createElement("a");
    a.href = SITE + "/spec/axioms/#" + AXIOM[rule];
    a.textContent = rule;
    if (words) { var w = document.createElement("span"); w.textContent = " " + words; a.appendChild(w); }
    return a;
  }
  var signed = null, lastR = null, healTimer = 0;
  /* The status badge at the top of the sheet reads the same record the page holds, signatures and all. */
  var badge = document.getElementById("pg-badge");
  function toBadge(data) { if (badge) badge.bundle = data; }
  function stale(r) {
    var ev0 = UP.attach(r.bare, signed.a, signed.s);
    var held = { type: "Bundle", spec: UP.SPEC, terms: TERMS, chains: [[ev0]], disclosures: [] };
    var step = new UP.Evaluator(new UP.Bundle(held)).run(ch(ev0))[0];
    var checks = step.checks || [], bad = null, at = 0;
    for (var i = 0; i < checks.length; i++) if (!checks[i].passed) { bad = checks[i]; at = i + 1; break; }
    return { accepted: step.accepted, bad: bad, at: at, data: held, a: UP.verifySig(signed.a.key, signed.a.sig, r.bare), s: UP.verifySig(signed.s.key, signed.s.sig, r.bare) };
  }
  /* On a phone the accepted verdict says the same in fewer words (Uppercentile, 2026-12-08). A failure keeps the engine's sentence. */
  var NARROW = window.matchMedia ? window.matchMedia("(max-width: 900px)") : null;
  var SHORT_OK = "Both parties signed the same hash, so it is executed.";
  var lastVerdict = null;
  function verdict(big, sentence, rule, key) {
    lastVerdict = [big, sentence, rule, key];
    if (NARROW && NARROW.matches && key.indexOf("ok:") === 0 && rule === "A2") { sentence = SHORT_OK; key += ":short"; }
    var a = outs["chk-a"], d = outs["chk-d"];
    if (a && a.textContent !== big) a.textContent = big;
    if (!d || d.getAttribute("data-key") === key) return;
    d.setAttribute("data-key", key);
    d.textContent = sentence + (rule && AXIOM[rule] ? " " : "");
    if (rule && AXIOM[rule]) d.appendChild(axiomLink(rule));
  }
  if (NARROW) {
    var reverdict = function () { if (lastVerdict) verdict.apply(null, lastVerdict); };
    if (NARROW.addEventListener) NARROW.addEventListener("change", reverdict); else if (NARROW.addListener) NARROW.addListener(reverdict);
  }
  function sigRow(key, hex, ok, back) {
    var code = outs[key], li = code && code.parentNode;
    if (!code) return;
    setText(code, hex.slice(0, 24) + "\u2026");
    li.classList.toggle("out", !ok);
    if (back && !first) { li.classList.remove("back"); void li.offsetWidth; li.classList.add("back"); }
  }
  function heal(r) {
    clearTimeout(healTimer);
    var was = signed && stage.classList.contains("pg-unsigned");
    signed = { hash: r.hash, a: r.sigA, s: r.sigS, total: r.checks };
    stage.classList.remove("pg-unsigned");
    var ok = r.accepted && !r.issues.length && r.passed === r.checks;
    verdict(r.passed + " of " + r.checks, ok && r.last ? r.last.reason : "Not accepted.", ok && r.last ? r.last.rule : null, "ok:" + r.hash);
    sigRow("sig-a", r.sa, true, was); sigRow("sig-s", r.ss, true, was);
    toBadge(r.data);
  }
  function unsign(r) {
    var st = stale(r);
    stage.classList.add("pg-unsigned");
    verdict("Not accepted", "Check " + st.at + " of " + signed.total + " failed. " + (st.bad ? st.bad.reason : ""), st.bad && st.bad.rule, "bad:" + r.hash);
    sigRow("sig-a", signed.a.sig, st.a, false); sigRow("sig-s", signed.s.sig, st.s, false);
    toBadge(st.data);
    clearTimeout(healTimer);
    healTimer = setTimeout(function () { if (lastR) heal(lastR); }, 1000);
  }

  /* ---- The amount rolls, digit by digit, like a counter. It stays real text; CSS draws the digit that leaves. ---- */
  var odo = null, odoValue = null;
  function roll(el, s, animate) {
    var chars = s.split(""), n = parseFloat(s.replace(/[^0-9.]/g, "")), up = !(odoValue !== null && isFinite(n) && n < odoValue), i;
    odoValue = isFinite(n) ? n : null;
    if (!odo) { el.textContent = ""; odo = []; }
    while (odo.length < chars.length) {
      var slot = document.createElement("span"), inner = document.createElement("span");
      slot.className = "pg-odo"; slot.appendChild(inner); el.insertBefore(slot, el.firstChild); odo.unshift({ slot: slot, inner: inner });
    }
    while (odo.length > chars.length) el.removeChild(odo.shift().slot);
    for (i = 0; i < chars.length; i++) {
      var o = odo[i], old = o.inner.textContent;
      if (old === chars[i]) continue;
      o.inner.textContent = chars[i];
      if (!animate || !old) continue;
      o.slot.setAttribute("data-old", old);
      o.slot.classList.remove("up", "down"); void o.slot.offsetWidth; o.slot.classList.add(up ? "up" : "down");
    }
  }

  /* ---- Put it on the page ---- */
  var rows = [], outs = {}, first = true, failed = false;
  [].forEach.call(stage.querySelectorAll("[data-out]"), function (el) { outs[el.getAttribute("data-out")] = el; });
  [].forEach.call(stage.querySelectorAll(".pg-note [data-live]"), function (el) {
    var id = el.getAttribute("data-live");
    pill(id, function () { return LIVE[id].say(S[LIVE[id].k]); }, el);
  });

  /* Tell assistive technology what changed, once the reader has stopped moving a value, not on every step. */
  var sayEl = document.getElementById("pg-say"), sayNotes = [], sayTimer = 0, quiet = false;
  function say(note) {
    if (!sayEl || !note || quiet) return;
    if (sayNotes.indexOf(note) < 0) sayNotes.push(note);
    clearTimeout(sayTimer);
    sayTimer = setTimeout(function () {
      sayEl.textContent = sayNotes.map(function (n) {
        var q = n.querySelector(".pg-q"), a = n.querySelector(".pg-a"), d = n.querySelector(".pg-d");
        return (q ? q.textContent.replace(/\s+/g, " ") + ": " : "") + (a ? a.textContent + ". " : "") + (d ? d.textContent : "");
      }).join(" ");
      sayNotes = [];
    }, 600);
  }
  function out(key, s) {
    var el = outs[key];
    if (!el || el.textContent === s) return;
    if (key === "fee-a") roll(el, s, !first); else el.textContent = s;
    if (!first && el.closest) say(el.closest(".pg-note"));
    if (!first && el.classList.contains("pg-a")) { el.classList.remove("tick"); void el.offsetWidth; el.classList.add("tick"); }
  }
  var fpChars = null, fpFull = "";
  function fingerprint(hash) {
    var hex = hash.replace(/^sha256:/, ""), el = outs.fp, i;
    fpFull = hash;
    if (!el) return;
    if (!fpChars) {
      el.textContent = ""; fpChars = [];
      var group = null;
      for (i = 0; i < hex.length; i++) {
        if (i % 8 === 0) { if (i) el.appendChild(document.createTextNode(" ")); group = document.createElement("b"); el.appendChild(group); }
        var c = document.createElement("i"); c.textContent = hex.charAt(i); group.appendChild(c); fpChars.push(c);
      }
      return;
    }
    for (i = 0; i < fpChars.length; i++) {
      if (fpChars[i].textContent === hex.charAt(i)) continue;
      fpChars[i].textContent = hex.charAt(i);
      fpChars[i].classList.remove("flip"); void fpChars[i].offsetWidth; fpChars[i].classList.add("flip");
    }
  }

  function render() {
    if (failed) return;
    var r;
    try { r = compute(); } catch (e) { failed = true; stage.classList.add("pg-static"); if (window.console) console.error("Playground engine error", e); return; }
    if (!rows.length) {
      r.ag.clauses.forEach(function (c) {
        var row = stage.querySelector('.pg-row[data-clause="' + c.n + '"]');
        if (!row) return;
        rows.push({ n: c.n, text: textRow(row.querySelector(".pg-text"), c.n, c.term) });
        dataRow(row.querySelector(".pg-data"), c);
      });
    }
    var by = {}; r.ag.clauses.forEach(function (c) { by[c.n] = c; });
    rows.forEach(function (row) { row.text(by[row.n]); });
    pills.forEach(function (p) {
      var L = LIVE[p.id], v = S[L.k];
      if (p.fmt) setText(p.el, p.fmt());
      p.el.setAttribute("aria-valuenow", v);
      p.el.setAttribute("aria-valuetext", L.say(v));
    });

    var amount = r.pay && r.pay.amount && r.pay.amount.value;
    out("fee-a", amount ? usd(amount) : "Not yet known");
    out("fee-d", r.pay ? "Due " + day(r.pay.due) + "." : "");
    out("rep-a", r.rep ? day(r.rep.due) : "No report");
    out("rep-d", S.rep + " days after March ends.");
    out("term-a", (r.reports + r.pays) + " duties");
    out("term-d", r.reports + " reports and " + r.pays + " payments, each with its own due date.");
    out("exit-a", r.end ? day(r.end) : "No change");
    out("exit-d", "It ends then, not on " + day(endIso(S.years)) + ".");
    fingerprint(r.hash);
    lastR = r;
    if (!signed || r.hash === signed.hash) heal(r); else unsign(r);
    if (linkEl) linkEl.href = location.pathname + query();
    if (tagFor) { fillTag(); placeTag(); }
    first = false;
  }
  var queued = false;
  function schedule() { if (queued) return; queued = true; requestAnimationFrame(function () { queued = false; render(); }); }

  function setLive(id, v) {
    var L = LIVE[id];
    v = Math.max(L.min, Math.min(L.max, Math.round(v / L.step) * L.step));
    if (S[L.k] === v) return false;
    S[L.k] = v; schedule(); writeAddress(); return true;
  }

  /* ---- The small tag over a value: the same value in its other form, what its Term says it is,
          and the axioms that apply to it. Shown on hover, on focus and while the value moves. ---- */
  var TAGS = {
    rate:   { c: "fee",       p: "rate",   ax: ["A8", "A6"] },
    pay:    { c: "fee",       p: "due",    ax: ["A8", "A6"] },
    rep:    { c: "reporting", p: "due",    ax: ["A8", "A6"] },
    end:    { c: "term",      p: "end",    ax: ["A8"] },
    notice: { c: "exit",      p: "notice", ax: ["A8", "A6"] }
  };
  var AXIOM_SAYS = { A8: "One hash covers the text and the data.", A6: "No default. The parties set this value.", A11: "Facts enter only as attested claims." };
  function inline(v) {
    if (v && typeof v === "object" && !Array.isArray(v)) return "{ " + Object.keys(v).map(function (k) { return JSON.stringify(k) + ": " + inline(v[k]); }).join(", ") + " }";
    return typeof v === "string" ? JSON.stringify(v) : String(v);
  }
  function make(name, cls, text) { var e = document.createElement(name); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  var tag = make("div", "pg-tag"), tagK = make("span", "pg-tag-k"), tagV = make("code", "pg-tag-v"), tagD = make("span", "pg-tag-d"), tagL = make("span", "pg-tag-l");
  tag.id = "pg-tag"; tag.setAttribute("role", "tooltip"); tag.hidden = true;
  tag.appendChild(tagK); tag.appendChild(tagV); tag.appendChild(tagD); tag.appendChild(tagL);
  stage.appendChild(tag);
  var tagFor = null, tagTimer = 0;
  function termLink(id, label) { var a = make("a", "pg-tag-t", label || id); a.href = SITE + "/spec/terms/" + id.replace(":", "-") + "/"; return a; }
  function fillTag() {
    if (!tagFor || !lastR) return;
    var id = tagFor.getAttribute("data-live"), t = TAGS[id], links = [];
    if (!t) {
      setText(tagK, "As data, in a what-if report");
      setText(tagV, '"total_net": ' + inline({ value: S.sales + ".00", currency: "USD" }));
      setText(tagD, "A March sales report. Simulated, never signed.");
      links = [termLink("UP:Sales-Reporting", "UP:Sales-Reporting/report"), axiomLink("A11", AXIOM_SAYS.A11)];
    } else {
      var c = null; lastR.ag.clauses.forEach(function (x) { if (x.n === t.c) c = x; });
      if (!c) return;
      var prm = T[c.term].params[t.p], inData = !!(tagFor.closest && tagFor.closest(".pg-data"));
      var asText = stage.querySelector('.pg-row[data-clause="' + t.c + '"] .pg-text .pg-v[data-live="' + id + '"]');
      setText(tagK, inData ? "As text" : "As data");
      setText(tagV, inData ? (asText ? asText.textContent : "") : JSON.stringify(t.p) + ": " + inline(c.params[t.p]));
      setText(tagD, prm ? prm.type + ". " + prm.doc : "");
      links = [termLink(c.term)].concat(t.ax.map(function (r) { return axiomLink(r, AXIOM_SAYS[r]); }));
    }
    var key = id + "|" + links.length + "|" + (t ? t.c : "");
    if (tagL.getAttribute("data-key") !== key) { tagL.setAttribute("data-key", key); tagL.textContent = ""; links.forEach(function (a) { tagL.appendChild(a); }); }
  }
  function placeTag() {
    if (!tagFor) return;
    var sr = stage.getBoundingClientRect(), pr = tagFor.getBoundingClientRect(), tw = tag.offsetWidth, th = tag.offsetHeight;
    var left = Math.max(8, Math.min(sr.width - tw - 8, pr.left - sr.left + pr.width / 2 - tw / 2));
    var above = pr.top - th - 10 > 84;
    tag.style.left = left + "px";
    tag.style.top = ((above ? pr.top - th - 10 : pr.bottom + 10) - sr.top) + "px";
  }
  function showTag(el) {
    clearTimeout(tagTimer);
    if (!lastR || failed) return;
    if (tagFor && tagFor !== el) tagFor.removeAttribute("aria-describedby");
    tagFor = el; el.setAttribute("aria-describedby", "pg-tag");
    fillTag(); tag.hidden = false; placeTag();
  }
  function hideTag(now) {
    clearTimeout(tagTimer);
    tagTimer = setTimeout(function () { if (tagFor) tagFor.removeAttribute("aria-describedby"); tagFor = null; tag.hidden = true; }, now ? 0 : 180);
  }
  stage.addEventListener("pointerover", function (e) {
    if (e.pointerType === "touch") return;
    var el = hit(e);
    if (el) { if (!drag) showTag(el); } else if (tag.contains(e.target)) clearTimeout(tagTimer);
  });
  stage.addEventListener("pointerout", function (e) {
    if (drag || e.pointerType === "touch" || !tagFor) return;
    var to = e.relatedTarget;
    if ((hit(e) === tagFor || tag.contains(e.target)) && !(to && (tag.contains(to) || tagFor.contains(to)))) hideTag();
  });
  stage.addEventListener("focusin", function (e) { var el = hit(e); if (el) showTag(el); });
  stage.addEventListener("focusout", function (e) { if (hit(e) && !(e.relatedTarget && tag.contains(e.relatedTarget))) hideTag(); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && tagFor) hideTag(true); });
  document.addEventListener("pointerdown", function (e) {
    if (tagFor && e.target && e.target.nodeType === 1 && !tag.contains(e.target) && e.target.closest(".pg-v") !== tagFor) hideTag(true);
  }, true);
  window.addEventListener("resize", function () { if (tagFor) placeTag(); });

  /* ---- A faint tick under the finger for each step of a drag, where the phone allows it ---- */
  var calm = !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  function tick() { if (calm) return; try { if (navigator.vibrate) navigator.vibrate(5); } catch (e) {} }

  /* ---- Pointer and keys: drag a value, click one of its sides, or use the arrow keys ---- */
  var touched = false, drag = null, root = document.documentElement;
  function hit(e) { return e.target && e.target.closest ? e.target.closest(".pg-v") : null; }
  stage.addEventListener("pointerdown", function (e) {
    var el = hit(e); if (!el || (e.button && e.button !== 0)) return;
    touched = true;
    var id = el.getAttribute("data-live");
    drag = { el: el, id: id, x: e.clientX, v: S[LIVE[id].k], moved: false, pid: e.pointerId, touch: e.pointerType === "touch" };
    try { el.setPointerCapture(e.pointerId); } catch (err) {}
    el.classList.add("is-live");
    showTag(el);
  });
  stage.addEventListener("pointermove", function (e) {
    if (!drag || e.pointerId !== drag.pid) return;
    var dx = e.clientX - drag.x, L = LIVE[drag.id];
    if (!drag.moved && Math.abs(dx) < 4) return;
    if (!drag.moved) { drag.moved = true; root.classList.add("pg-drag"); }
    if (setLive(drag.id, drag.v + Math.round(dx / L.px) * L.step) && drag.touch) tick();
  });
  function endDrag(e, cancelled) {
    if (!drag || (e && e.pointerId !== drag.pid)) return;
    var d = drag; drag = null;
    root.classList.remove("pg-drag");
    d.el.classList.remove("is-live");
    if (!d.moved && !cancelled && e) {
      var box = d.el.getBoundingClientRect(), L = LIVE[d.id];
      if (setLive(d.id, S[L.k] + (e.clientX < box.left + box.width / 2 ? -L.step : L.step)) && d.touch) tick();
    }
    if (!d.touch && e) { var under = document.elementFromPoint(e.clientX, e.clientY); if (!(under && under.closest && under.closest(".pg-v") === d.el)) hideTag(); }
  }
  stage.addEventListener("pointerup", function (e) { endDrag(e, false); });
  stage.addEventListener("pointercancel", function (e) { endDrag(e, true); });
  stage.addEventListener("keydown", function (e) {
    var el = hit(e); if (!el) return;
    var id = el.getAttribute("data-live"), L = LIVE[id], v = S[L.k], to = null;
    if (e.key === "ArrowRight" || e.key === "ArrowUp") to = v + L.step;
    else if (e.key === "ArrowLeft" || e.key === "ArrowDown") to = v - L.step;
    else if (e.key === "PageUp") to = v + L.step * 4;
    else if (e.key === "PageDown") to = v - L.step * 4;
    else if (e.key === "Home") to = L.min;
    else if (e.key === "End") to = L.max;
    if (to === null) return;
    e.preventDefault(); touched = true; setLive(id, to);
  });

  /* ---- Text or data ---- */
  var viewButtons = stage.querySelectorAll(".pg-view button");
  function setView(v) {
    stage.setAttribute("data-view", v);
    [].forEach.call(viewButtons, function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-view") === v)); });
    [].forEach.call(stage.querySelectorAll(".pg-data"), function (el) { el.hidden = v !== "data"; });
    [].forEach.call(stage.querySelectorAll(".pg-text"), function (el) { el.hidden = v !== "text"; });
  }
  [].forEach.call(viewButtons, function (b) { b.addEventListener("click", function () { touched = true; hideTag(true); setView(b.getAttribute("data-view")); }); });

  /* ---- Copy a link that opens this same agreement ---- */
  if (linkEl) linkEl.addEventListener("click", function (e) {
    if (!(navigator.clipboard && navigator.clipboard.writeText)) return;
    e.preventDefault();
    var words = linkEl.textContent;
    navigator.clipboard.writeText(linkEl.href).then(function () {
      linkEl.textContent = "Link copied";
      setTimeout(function () { linkEl.textContent = words; }, 1600);
    }, function () { location.href = linkEl.href; });
  });

  /* ---- Copy the fingerprint ---- */
  var fp = document.getElementById("pg-fp");
  if (fp) fp.addEventListener("click", function () {
    var say = fp.querySelector(".pg-fp-say");
    function done(ok) { if (!say) return; say.textContent = ok ? "Copied" : "Select and copy"; fp.classList.add("done"); setTimeout(function () { say.textContent = "Copy"; fp.classList.remove("done"); }, 1600); }
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(fpFull).then(function () { done(true); }, function () { done(false); });
    else done(false);
  });

  render();

  /* ---- Once, when the sheet is first on screen: move the fee rate, so the page shows what it does
          before anyone has to do anything. Skipped for readers who ask for less motion. ---- */
  function show() {
    if (touched || arrived || failed || stage.getAttribute("data-view") !== "text") return;
    var el = stage.querySelector('.pg-row[data-clause="fee"] .pg-text .pg-v[data-live="rate"]');
    if (!el) return;
    var seq = [225, 250, 275, 300], i = 0;
    el.classList.add("is-live");
    showTag(el);
    (function next() {
      if (touched) { if (!drag) el.classList.remove("is-live"); return; }
      S.bp = seq[i++]; quiet = true; render(); quiet = false;
      setTimeout(i < seq.length ? next : function () { if (!drag && !touched) { el.classList.remove("is-live"); if (tagFor === el && document.activeElement !== el) hideTag(true); } }, i < seq.length ? 300 : 1400);
    })();
  }
  if (!calm && !arrived && "IntersectionObserver" in window) {
    var feeRow = stage.querySelector('.pg-row[data-clause="fee"] .pg-clause');
    var io = new IntersectionObserver(function (entries) {
      if (!entries[0].isIntersecting) return;
      io.disconnect(); setTimeout(show, 1100);
    }, { threshold: 0.6 });
    if (feeRow) io.observe(feeRow);
  }
})();
