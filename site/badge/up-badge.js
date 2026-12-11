/* Universal Paper status badge.
 *
 *   <script src="https://universalpaper.org/badge/up-badge.js" async></script>
 *   <up-badge src="/agreements/supply.json" chain="sha256:..."><a href="/agreements/supply.json">Agreement record</a></up-badge>
 *
 * Or one tag:  <script src=".../up-badge.js" data-src="/agreements/supply.json" data-chain="sha256:..." async></script>
 *
 * In the visitor's browser it fetches the record (a Universal Paper bundle), runs the reference engine over it,
 * checks every signature and rule, and shows where the agreement stands now. Nothing is sent anywhere.
 * It sets no cookie and stores nothing. It loads one more file, the engine, from beside this script.
 *
 * "Verified" means the record is whole and every signature matches a key in it.
 * It does not say who holds those keys.
 *
 * Attributes: src (address of the bundle), chain (ChainId, or a position; default 0), at (a fixed UP Time; the badge
 * then says "as of" on its face), engine (address of up-engine.js, if not beside this script).
 * How it looks: look ("seal", the default: two lines beside a ring; "pill": one line; "line": plain text for a sentence),
 * theme ("light" or "dark"; left out, the badge reads the color behind it and takes the surface that stands out),
 * size ("small" or "large"). The ring shows how much of the term has run.
 * Script: el.bundle = {...} gives it a bundle directly. el.check() checks again. It fires "up-badge" with the result.
 * customElements.get("up-badge").read(bundle, chain, at) returns the same reading without a badge.
 * Apache-2.0. */
(function () {
  "use strict";
  if (!window.customElements || customElements.get("up-badge")) return;
  var SCRIPT = document.currentScript;
  var BASE = SCRIPT && SCRIPT.src ? SCRIPT.src.replace(/[^\/]*([?#].*)?$/, "") : "";
  var VERIFY = /^https?:\/\/(localhost|127\.0\.0\.1)[:\/]/.test(BASE) ? BASE + "../verify/" : "https://universalpaper.org/verify/";
  var MAX_BYTES = 1000000, MAX_EVENTS = 2000;
  var MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
  var ROLES = { aggregator: "Aggregator", supplier: "Supplier", member: "Member" };

  function day(iso) { var m = /^(\d{4})-(\d{2})-(\d{2})/.exec(iso || ""); return m ? MONTHS[+m[2] - 1] + " " + (+m[3]) + ", " + m[1] : String(iso); }
  function nowTime() { return new Date().toISOString().replace(/\.\d+Z$/, "Z"); }
  function shortKey(k) { k = String(k || ""); var h = k.replace(/^ed25519:/, ""); return h.length > 16 ? h.slice(0, 8) + "…" + h.slice(-6) : k; }

  /* ---- the engine: loaded once, and only when a badge needs it ---- */
  var loading = null;
  function engine(url) {
    if (window.UP && window.UP.Evaluator) return Promise.resolve(window.UP);
    if (!loading) loading = new Promise(function (ok, fail) {
      var s = document.createElement("script");
      s.src = url || BASE + "up-engine.js"; s.async = true;
      s.onload = function () { if (window.UP && window.UP.Evaluator) ok(window.UP); else fail(new Error("engine")); };
      s.onerror = function () { loading = null; fail(new Error("engine")); };
      document.head.appendChild(s);
    });
    return loading;
  }

  /* ---- the record: badges on one page that name the same address share one request ---- */
  var asked = {};
  function record(src) {
    if (asked[src]) return asked[src];
    var get = asked[src] = fetch(src, { credentials: "omit", cache: "no-cache" }).then(function (res) {
      if (!res.ok) throw new Error("fetch");
      return res.text();
    }).then(function (text) {
      if (text.length > MAX_BYTES) throw new Error("large");
      var data = JSON.parse(text);
      if (!data || data.type !== "Bundle" || !Array.isArray(data.chains)) throw new Error("shape");
      return data;
    });
    var forget = function () { setTimeout(function () { if (asked[src] === get) delete asked[src]; }, 3000); };
    get.then(forget, forget);
    return get;
  }

  /* ---- read one agreement out of a bundle, at one time ---- */
  var SAY = {
    active:     ["ok",   "Active"],
    executed:   ["calm", "Signed"],
    proposed:   ["calm", "Proposed"],
    lapsed:     ["off",  "Lapsed"],
    expired:    ["off",  "Ended"],
    terminated: ["off",  "Terminated"],
    suspended:  ["warn", "Suspended"]
  };
  /* The engine's checks, in three plain groups: is the record whole, do the signatures match, do the rules and Terms hold. */
  function groupOf(id) { return /^(sig|sigs|mandate|author|signers)/.test(id) ? "signatures" : /^(envelope|malformed|linkage|time|genesis)/.test(id) ? "record" : "terms"; }
  function read(UP, data, ref, at) {
    var H = UP.contentHash, chains = (data && data.chains) || [], pos = -1, n = 0;
    chains.forEach(function (c) { n += c.length; });
    if (n > MAX_EVENTS) return { state: "unreadable", tone: "bad", head: "Not checked", tail: "the record is too large to check here", verified: false };
    var ev = new UP.Evaluator(new UP.Bundle(data));
    if (/^sha256:/.test(ref || "")) chains.forEach(function (c, i) { if (c.length && H(c[0]) === ref) pos = i; });
    else pos = ref == null || ref === "" ? 0 : +ref;
    if (!(pos >= 0 && pos < chains.length) || !chains[pos].length)
      return { state: "missing", tone: "bad", head: "Not found", tail: "the record does not hold this agreement", verified: false };
    var cid = H(chains[pos][0]), steps = ev.run(cid);
    var counted = steps.filter(function (s) { return s.event.at <= at; });
    var accepted = counted.filter(function (s) { return s.accepted; }), refused = counted.length - accepted.length, sigs = 0;
    accepted.forEach(function (s) { (s.checks || []).forEach(function (c) { if (c.passed && /^sig-/.test(c.id)) sigs++; }); });
    var S = ev.stateAt(cid, at), ag = ev.agreement(S) || (chains[pos][0].body && chains[pos][0].body.agreement) || {};
    var status = ev.status(cid, at);
    var out = {
      groups: { record: true, signatures: true, terms: true },
      chain: cid, position: pos, at: at, first: chains[pos][0].at, label: ag.label || "Agreement", events: accepted.length, refused: refused, signatures: sigs,
      parties: (ag.parties || []).map(function (p) { return { role: p.role, name: (p.party && p.party.name) || "", key: (p.party && p.party.key) || "" }; }),
      state_fingerprint: S ? H(S) : null, parents: []
    };
    if (!steps[0].accepted) {
      var bad = (steps[0].checks || []).filter(function (c) { return !c.passed; })[0];
      out.state = "unverified"; out.tone = "bad"; out.head = "Not verified"; out.tail = ""; out.verified = false;
      out.why = bad ? bad.reason : steps[0].reason || "The engine does not accept this record.";
      out.failed = bad ? bad.id : ""; out.progress = null; out.days_left = null;
      out.groups = { record: null, signatures: null, terms: null };
      (steps[0].checks || []).forEach(function (c) { var g = groupOf(c.id); if (!c.passed) out.groups[g] = false; else if (out.groups[g] === null) out.groups[g] = true; });
      return out;
    }
    if (status === "none") { out.state = "early"; out.tone = "calm"; out.head = "Not yet proposed"; out.tail = ""; out.verified = true; out.progress = 0; out.days_left = null; return out; }
    var w = S.status === "executed" ? ev.window(cid, at) : null;
    out.window = w ? { start: w[0], end: w[1] } : null;
    out.state = status; out.tone = SAY[status][0]; out.head = SAY[status][1]; out.verified = true;
    out.tail = status === "active" ? (w && w[1] ? "until " + day(w[1]) : "")
      : status === "executed" ? "starts " + day(w[0])
      : status === "proposed" ? "awaiting signatures"
      : status === "lapsed" ? "not signed in time"
      : status === "expired" ? day(w[1])
      : status === "terminated" ? day(S.ends_at)
      : "parent agreement not in force";
    out.join = status === "active" || status === "expired" || status === "terminated" ? " " : ", ";
    out.noticed = status === "active" && !!S.ends_at;
    /* How far through its term the agreement is on this date, 0 to 1, and the days left while it is in force. */
    var t0 = w && w[0] ? Date.parse(w[0]) : NaN, t1 = w && w[1] ? Date.parse(w[1]) : NaN, tn = Date.parse(at);
    out.progress = t1 > t0 ? Math.max(0, Math.min(1, (tn - t0) / (t1 - t0))) : status === "active" ? 1 : status === "expired" || status === "terminated" ? 1 : 0;
    if (status === "terminated" || status === "expired") out.progress = 1;
    out.days_left = status === "active" && t1 > tn ? Math.ceil((t1 - tn) / 864e5) : null;
    ev.parents(cid, at).forEach(function (p) {
      var pag = ev.agreement(ev.stateAt(p, at));
      out.parents.push({ chain: p, label: (pag && pag.label) || "an agreement not in this record", status: ev.status(p, at) });
    });
    return out;
  }

  var FONT = "var(--up-badge-font,ui-sans-serif,system-ui,-apple-system,'Segoe UI',sans-serif)";
  var CSS = [
    ":host{display:inline-block;vertical-align:middle;font:500 14px/1.25 " + FONT + ";-webkit-text-size-adjust:100%;",
    "--b-bg:#19173F;--b-ink:#fff;--b-2:#D6D3EE;--b-3:#A9A6CC;--b-line:rgba(255,255,255,.18);--b-ok:#6FE0AE;--b-bad:#FF9C84;--b-warn:#FFC978;--b-off:#A9A6CC;--b-calm:#CDBEFF;--b-code:rgba(255,255,255,.09);--b-sh:rgba(22,20,58,.5)}",
    ":host([data-surface=paper]){--b-bg:#fff;--b-ink:#16143A;--b-2:#4B4968;--b-3:#77758F;--b-line:rgba(22,20,58,.14);--b-ok:#138A5A;--b-bad:#D2401F;--b-warn:#8A4A00;--b-off:#77758F;--b-calm:#19173F;--b-code:#F4F1EA;--b-sh:rgba(22,20,58,.28)}",
    ":host([size=large]){font-size:17px}:host([size=small]){font-size:12.5px}:host([look=line]){font:inherit;vertical-align:baseline}",
    "*{box-sizing:border-box}",
    "[data-tone=ok]{--t:var(--b-ok)}[data-tone=calm]{--t:var(--b-calm)}[data-tone=off]{--t:var(--b-off)}[data-tone=warn]{--t:var(--b-warn)}[data-tone=bad]{--t:var(--b-bad)}[data-tone=wait]{--t:var(--b-3)}",
    /* the face */
    ".pill{all:unset;box-sizing:border-box;position:relative;overflow:hidden;display:inline-flex;align-items:center;gap:.75em;min-height:3.7em;padding:.55em 1em .55em .6em;border-radius:2em;background:var(--b-bg);color:var(--b-ink);",
    "box-shadow:inset 0 0 0 1px var(--b-line),0 .7em 1.6em -.9em var(--b-sh);cursor:pointer;font:inherit;transition:box-shadow .25s,transform .25s cubic-bezier(.2,.7,.1,1)}",
    ".pill:hover{transform:translateY(-1px);box-shadow:inset 0 0 0 1px var(--b-3),0 1em 2em -.9em var(--b-sh)}",
    ".pill:focus-visible{outline:2px solid #FF6A4A;outline-offset:2px}",
    ".pill::before{content:'';position:absolute;top:0;bottom:0;left:0;width:34%;background:linear-gradient(100deg,transparent,rgba(255,255,255,.22),transparent);transform:translateX(-130%) skewX(-14deg);pointer-events:none}",
    ":host([data-surface=paper]) .pill::before{background:linear-gradient(100deg,transparent,rgba(205,190,255,.42),transparent)}",
    ".pill.in::before{animation:sheen 1.1s .45s ease-out 1}.pill.in:hover::before{animation:sheen2 .9s ease-out 1}",
    "@keyframes sheen{to{transform:translateX(330%) skewX(-14deg)}}@keyframes sheen2{to{transform:translateX(330%) skewX(-14deg)}}",
    /* the ring: how much of the term has run */
    ".m{position:relative;flex:none;width:2.55em;height:2.55em;border-radius:50%}.m svg{display:block;width:100%;height:100%;overflow:visible}",
    ".tr,.arc,.g{fill:none;stroke-linecap:round;stroke-linejoin:round}",
    ".tr{stroke:var(--b-line);stroke:color-mix(in srgb,var(--t) 24%,transparent);stroke-width:3}",
    ".arc{stroke:var(--t);stroke-width:3;stroke-dasharray:100;stroke-dashoffset:100;transform:rotate(-90deg);transform-origin:18px 18px;transition:stroke-dashoffset .9s cubic-bezier(.2,.7,.1,1),stroke .25s}",
    ".in .arc{stroke-dashoffset:var(--off,0)}[data-empty] .arc{opacity:0}",
    ".core{fill:var(--t);transform-box:fill-box;transform-origin:center;transition:fill .25s,opacity .25s}",
    "[data-tone=off] .core,[data-tone=wait] .core{opacity:.55}",
    ".g{stroke:var(--t);stroke-width:3.2;opacity:0}",
    ".g.ok{stroke-dasharray:100;stroke-dashoffset:100;transition:stroke-dashoffset .45s .55s cubic-bezier(.2,.7,.1,1),opacity .1s .5s}",
    "[data-g=ok] .g.ok{opacity:1}.in[data-g=ok] .g.ok{stroke-dashoffset:0}[data-g=no] .g.no{opacity:1}[data-g=ok] .core,[data-g=no] .core{opacity:0}",
    "[data-tone=wait] .arc{stroke-dashoffset:72;opacity:1;animation:spin 1s linear infinite}@keyframes spin{to{transform:rotate(270deg)}}",
    "[data-live] .m::after{content:'';position:absolute;inset:0;border-radius:50%;animation:pulse 3.2s ease-out infinite}",
    "@keyframes pulse{0%{box-shadow:0 0 0 0 color-mix(in srgb,var(--t) 50%,transparent)}70%,100%{box-shadow:0 0 0 .42em transparent}}",
    /* the words */
    ".txt{display:grid;gap:.14em;min-width:0;text-align:left}.what b{font-weight:650}.what span{color:var(--b-2)}",
    ".sub{display:flex;flex-wrap:wrap;align-items:center;gap:0 .45em;font-size:.86em;color:var(--b-3)}.sub[hidden],.ver[hidden],.note[hidden]{display:none}",
    ".ver{display:inline-flex;align-items:center;gap:.3em;font-weight:600;color:var(--b-ok)}.ver svg{width:.9em;height:.9em}",
    ".ver:not([hidden])+.note::before{content:'\\00B7';margin-right:.45em}",
    ".go{flex:none;width:1em;height:1em;margin-left:.1em;color:var(--b-3);transition:transform .25s cubic-bezier(.2,.7,.1,1),color .25s}.go svg{display:block;width:100%;height:100%}",
    ".pill:hover .go,.pill[aria-expanded=true] .go{color:var(--b-ink);transform:translateX(2px)}",
    /* one line */
    ".pill[data-look=pill]{gap:.6em;min-height:2.6em;padding:.45em 1.05em .45em .75em}",
    "[data-look=pill] .m{width:1.2em;height:1.2em}[data-look=pill] .tr,[data-look=pill] .arc{stroke-width:5}[data-look=pill] .g{display:none}[data-look=pill] .core{opacity:1}",
    "[data-look=pill] .txt,[data-look=line] .txt{display:inline-flex;flex-wrap:wrap;align-items:center;gap:.2em .7em}",
    "[data-look=pill] .sub{padding-left:.7em;border-left:1px solid var(--b-line)}[data-look=pill] .go,[data-look=line] .go{display:none}",
    /* plain text, for a sentence */
    ".pill[data-look=line]{overflow:visible;gap:.42em;min-height:0;padding:0 .1em;border-radius:.3em;background:none;box-shadow:none;color:inherit;transform:none}",
    "[data-look=line]::before{display:none}[data-look=line] .m{width:.72em;height:.72em}[data-look=line] .tr,[data-look=line] .arc,[data-look=line] .g{display:none}[data-look=line] .core{opacity:1;transform:scale(3.2)}",
    "[data-look=line] .what span{color:inherit;opacity:.82}[data-look=line] .what{text-decoration:underline;text-decoration-color:var(--t);text-decoration-thickness:1.5px;text-underline-offset:.22em}",
    "[data-look=line] .sub{font-size:.9em;color:inherit}[data-look=line] .note{opacity:.7}",
    /* the details */
    ".panel{position:fixed;inset:auto;margin:0;width:min(392px,calc(100vw - 16px));max-height:min(620px,calc(100vh - 16px));overflow:auto;padding:0;border:0;border-radius:18px;background:var(--b-bg);color:var(--b-ink);",
    "box-shadow:0 0 0 1px var(--b-line),0 24px 60px -12px rgba(22,20,58,.45);font:400 14px/1.5 " + FONT + ";text-align:left}",
    ".panel.flat{position:absolute;z-index:2147483000;margin-top:8px}.panel[hidden]{display:none}",
    ".top{display:flex;align-items:center;gap:14px;padding:18px 20px;background:var(--b-code);background:color-mix(in srgb,var(--t) 11%,var(--b-bg));border-bottom:1px solid var(--b-line)}",
    ".top .m{width:46px;height:46px}.top h2{margin:0;font:500 12.5px/1.4 " + FONT + ";color:var(--b-2)}",
    ".now{margin:2px 0 0;font-size:17px;line-height:1.25;color:var(--b-2)}.now b{color:var(--b-ink);font-weight:650}",
    ".body{padding:16px 20px 18px}",
    ".why{margin:0 0 14px;padding:10px 12px;border-radius:10px;background:var(--b-code);font-size:13px}",
    ".term{margin:2px 0 16px}.bar{height:6px;border-radius:3px;background:var(--b-line);background:color-mix(in srgb,var(--t) 20%,transparent);overflow:hidden}",
    ".bar i{display:block;height:100%;width:0;border-radius:3px;background:var(--t);transition:width .9s cubic-bezier(.2,.7,.1,1)}.in .bar i{width:var(--p,0%)}",
    ".ends{display:flex;justify-content:space-between;gap:12px;margin-top:7px;font-size:12px;color:var(--b-3)}.ends b{font-weight:600;color:var(--b-2)}",
    "dl{margin:0;display:grid;gap:10px}dl div{display:grid;grid-template-columns:86px minmax(0,1fr);gap:0 10px;padding-top:10px;border-top:1px solid var(--b-line)}",
    "dt{font-size:11px;line-height:1.9;letter-spacing:.08em;text-transform:uppercase;color:var(--b-3)}dd{margin:0;overflow-wrap:anywhere}",
    "dd small{display:block;font-size:12px;color:var(--b-3)}a{color:inherit;text-decoration:underline;text-underline-offset:3px;text-decoration-color:#FF6A4A}",
    "code{font:400 11.5px/1.5 ui-monospace,'SF Mono',Menlo,monospace;background:var(--b-code);padding:2px 5px;border-radius:5px}",
    ".fine{margin:14px 0 0;padding-top:12px;border-top:1px solid var(--b-line);font-size:12.5px;color:var(--b-3)}",
    ".acts{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}",
    ".btn{all:unset;box-sizing:border-box;display:inline-flex;align-items:center;height:34px;padding:0 14px;border-radius:17px;background:var(--b-ink);color:var(--b-bg);font:600 13px/1 " + FONT + ";cursor:pointer;text-decoration:none;transition:transform .2s,opacity .2s}",
    ".btn.q{background:none;color:var(--b-ink);box-shadow:inset 0 0 0 1px var(--b-line)}.btn:hover{transform:translateY(-1px)}.btn.q:hover{box-shadow:inset 0 0 0 1px var(--b-3)}.btn:focus-visible{outline:2px solid #FF6A4A;outline-offset:2px}",
    "@media (prefers-reduced-motion:reduce){.pill,.arc,.g.ok,.go,.bar i,.btn{transition:none}.pill:hover,.btn:hover{transform:none}.pill::before,[data-live] .m::after{animation:none!important}[data-tone=wait] .arc{animation:none}}",
    "@media print{.pill{box-shadow:inset 0 0 0 1px #999}.pill::before,[data-live] .m::after{display:none}}"
  ].join("");
  var CHECK = '<svg viewBox="0 0 12 12" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 6.4l2.6 2.6L10 3.4"/></svg>';
  var MARK = '<svg viewBox="0 0 36 36" aria-hidden="true"><circle class="tr" cx="18" cy="18" r="15"/><circle class="arc" cx="18" cy="18" r="15" pathLength="100"/><circle class="core" cx="18" cy="18" r="5"/><path class="g ok" pathLength="100" d="M11.6 18.7l4.2 4.2 8.6-9.3"/><path class="g no" d="M13 13l10 10M23 13L13 23"/></svg>';
  var GO = '<svg viewBox="0 0 12 12" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4.5 2.5L8 6l-3.5 3.5"/></svg>';
  var uid = 0;

  function el(name, cls, text) { var e = document.createElement(name); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function mark() { var m = el("span", "m"); m.innerHTML = MARK; return m; }
  function ago(ms) { var s = Math.max(0, Math.round((Date.now() - ms) / 1000)); return s < 90 ? "just now" : s < 3600 ? Math.round(s / 60) + " min ago" : Math.round(s / 3600) + " h ago"; }
  /* Is the page behind this badge dark? Walks up to the first painted background. A picture or gradient is not seen: set theme then. */
  function behindIsDark(node) {
    var n = node.parentNode || node.host, guard = 0;
    while (n && guard++ < 60) {
      if (n.nodeType === 1) {
        var m = /^rgba?\(([^)]+)\)/.exec(getComputedStyle(n).backgroundColor || "");
        if (m) { var p = m[1].split(/[\s,\/]+/).map(parseFloat); if ((p.length < 4 || p[3] > 0.5) && p.length >= 3) return (0.2126 * p[0] + 0.7152 * p[1] + 0.0722 * p[2]) / 255 < 0.42; }
      }
      n = n.parentNode || n.host;
    }
    return false;
  }

  function Badge() { var self = Reflect.construct(HTMLElement, [], Badge); return self; }
  Badge.prototype = Object.create(HTMLElement.prototype);
  Badge.prototype.constructor = Badge;
  Object.setPrototypeOf(Badge, HTMLElement);
  Badge.observedAttributes = ["src", "chain", "at", "theme", "look"];

  Badge.prototype.connectedCallback = function () {
    if (this._root) { this._watch(); this.check(); return; }
    if (Object.prototype.hasOwnProperty.call(this, "bundle")) { var early = this.bundle; delete this.bundle; this._given = this._data = early || null; }
    var self = this, root = this._root = this.attachShadow({ mode: "open" }), id = "up-badge-" + (++uid);
    var style = el("style"); style.textContent = CSS; root.appendChild(style);
    var pill = this._pill = el("button", "pill"); pill.type = "button"; pill.setAttribute("data-tone", "wait"); pill.setAttribute("aria-haspopup", "dialog");
    pill.appendChild(mark());
    var txt = el("span", "txt"), what = el("span", "what"); this._head = el("b", null, "Checking"); this._tail = el("span");
    what.appendChild(this._head); what.appendChild(this._tail); txt.appendChild(what);
    var sub = this._sub = el("span", "sub"); sub.hidden = true; txt.appendChild(sub);
    this._ver = el("span", "ver"); this._ver.innerHTML = CHECK; this._ver.appendChild(el("span", null, "Verified")); this._ver.hidden = true; sub.appendChild(this._ver);
    this._note = el("span", "note"); this._note.hidden = true; sub.appendChild(this._note);
    pill.appendChild(txt);
    var go = el("span", "go"); go.innerHTML = GO; pill.appendChild(go);
    var panel = this._panel = el("div", "panel"); panel.id = id; panel.setAttribute("role", "dialog"); panel.setAttribute("aria-label", "About this agreement");
    root.appendChild(pill); root.appendChild(panel);
    this._native = typeof panel.showPopover === "function";
    if (this._native) {
      panel.setAttribute("popover", "auto"); pill.setAttribute("popovertarget", id);
      panel.addEventListener("toggle", function (e) { self._open = e.newState === "open"; pill.setAttribute("aria-expanded", String(self._open)); if (self._open) { self._place(); self._again(); self.check(true); } });
      this._move = function () { if (self._open) self._place(); };
    } else {
      panel.classList.add("flat"); panel.hidden = true;
      pill.addEventListener("click", function () { panel.hidden = !panel.hidden; self._open = !panel.hidden; pill.setAttribute("aria-expanded", String(self._open)); if (self._open) { self._again(); self.check(true); } });
      root.addEventListener("keydown", function (e) { if (e.key === "Escape" && self._open) { panel.hidden = true; self._open = false; pill.setAttribute("aria-expanded", "false"); pill.focus(); } });
    }
    panel.addEventListener("click", function (e) {
      var b = e.target.closest && e.target.closest("[data-do]"); if (!b) return;
      if (b.getAttribute("data-do") === "again") { self.check(true).then(function () { self._arrive(); self._again(); }); }
      else if (b.getAttribute("data-do") === "copy" && self._result && self._result.state_fingerprint && navigator.clipboard) {
        var was = b.textContent; navigator.clipboard.writeText(self._result.state_fingerprint).then(function () { b.textContent = "Copied"; setTimeout(function () { b.textContent = was; }, 1500); }, function () {});
      }
    });
    pill.setAttribute("aria-expanded", "false");
    this._style(); this._watch();
    this.check();
  };
  /* Listeners, the minute tick, and the first-time-in-view reveal. Taken down when the badge leaves the page. */
  Badge.prototype._watch = function () {
    var self = this;
    if (this._move) { window.addEventListener("scroll", this._move, true); window.addEventListener("resize", this._move); }
    if (!this._tick) this._tick = setInterval(function () { if (!self.getAttribute("at") && !document.hidden && self._data) self._paintFrom(self._data); }, 60000);
    if (this._seen || this._io) return;
    if ("IntersectionObserver" in window) {
      this._io = new IntersectionObserver(function (es) { if (es.some(function (e) { return e.isIntersecting; })) { self._seen = true; self._io.disconnect(); self._io = null; self._arrive(); } }, { threshold: 0.5 });
      this._io.observe(this);
    } else this._seen = true;
  };
  Badge.prototype.disconnectedCallback = function () {
    clearInterval(this._tick); this._tick = 0;
    if (this._io) { this._io.disconnect(); this._io = null; }
    if (this._move) { window.removeEventListener("scroll", this._move, true); window.removeEventListener("resize", this._move); }
  };
  Badge.prototype.attributeChangedCallback = function (name) {
    if (!this._root) return;
    if (name === "theme" || name === "look") { this._style(); this._key = ""; if (this._result) this._paint(this._result); return; }
    if (name === "src") this._data = this._given || null;
    this.check();
  };
  Object.defineProperty(Badge.prototype, "bundle", {
    get: function () { return this._data || null; },
    set: function (v) { this._given = v || null; this._data = this._given; if (this._root) this.check(); }
  });
  Object.defineProperty(Badge.prototype, "result", { get: function () { return this._result || null; } });

  /* Which look, and which surface. With no theme set, a seal or pill takes the surface that stands out from the page; a line takes the page's own. */
  Badge.prototype._style = function () {
    var look = this.getAttribute("look"), th = this.getAttribute("theme"), dark;
    look = look === "pill" || look === "line" ? look : "seal";
    try { dark = behindIsDark(this); } catch (e) { dark = false; }
    var ink = th === "dark" ? true : th === "light" ? false : look === "line" ? dark : !dark, s = ink ? "ink" : "paper";
    this._look = look; this._pill.setAttribute("data-look", look);
    if (this.getAttribute("data-surface") !== s) this.setAttribute("data-surface", s);
  };
  /* Draw the ring and the tick again: on first sight, and whenever the answer changes. */
  Badge.prototype._arrive = function () {
    var p = this._pill; if (!this._seen || !this._result || p.getAttribute("data-tone") === "wait") return;
    p.classList.remove("in"); void p.offsetWidth; p.classList.add("in");
  };
  Badge.prototype._again = function () { var p = this._panel; p.classList.remove("in"); void p.offsetWidth; p.classList.add("in"); };

  Badge.prototype._place = function () {
    var p = this._panel; p.style.maxHeight = "";
    var r = this._pill.getBoundingClientRect(), w = p.offsetWidth, h = p.offsetHeight, vw = window.innerWidth, vh = window.innerHeight;
    var below = vh - r.bottom - 16, above = r.top - 16, up = h > below && above > below, room = up ? above : below;
    if (h > room) { h = Math.max(180, room); p.style.maxHeight = h + "px"; }
    p.style.left = Math.max(8, Math.min(r.left, vw - w - 8)) + "px";
    p.style.top = Math.max(8, up ? r.top - 8 - h : r.bottom + 8) + "px";
  };

  /* Fetch (unless a bundle was given), load the engine, read, paint. A newer check wins over an older one. */
  Badge.prototype.check = function (again) {
    var self = this, turn = this._turn = (this._turn || 0) + 1, src = this.getAttribute("src");
    var get, fresh = false;
    if (this._given) get = Promise.resolve(this._given);
    else if (this._data && !again) get = Promise.resolve(this._data);
    else if (!src) get = Promise.reject(new Error("no-src"));
    else { get = record(src); fresh = true; }
    return get.then(function (data) {
      self._data = data; if (fresh) self._got = Date.now();
      return engine(self.getAttribute("engine")).then(function () { if (turn === self._turn) self._paintFrom(data); });
    }).catch(function (e) {
      if (turn !== self._turn) return;
      var m = e && e.message, r = { state: "unreachable", tone: "bad", head: "Not checked", verified: false,
        tail: m === "engine" ? "the checker did not load" : m === "large" ? "the record is too large to check here" : m === "no-src" ? "no record was named"
          : m === "fetch" || e instanceof TypeError ? "the record could not be reached" : "the record could not be read" };
      self._paint(r);
    });
  };
  Badge.prototype._paintFrom = function (data) {
    var r;
    try { r = read(window.UP, data, this.getAttribute("chain"), this.getAttribute("at") || nowTime()); }
    catch (e) { r = { state: "unreadable", tone: "bad", head: "Not checked", tail: "the record could not be read", verified: false }; }
    this._paint(r);
  };

  function ringOf(r) { return r.progress != null ? r.progress : r.tone === "bad" ? 1 : 0; }
  function glyphOf(r) { return r.tone === "bad" ? "no" : r.tone === "ok" && r.verified ? "ok" : ""; }
  function leftOf(r) { var d = r.days_left; return d == null || d > 60 ? "" : d <= 1 ? "ends within a day" : d + " days left"; }
  function dress(node, r) {
    var p = ringOf(r);
    node.setAttribute("data-tone", r.tone); node.setAttribute("data-g", glyphOf(r));
    node.style.setProperty("--off", String(100 - Math.round(p * 100)));
    if (p > 0.004) node.removeAttribute("data-empty"); else node.setAttribute("data-empty", "");
  }

  Badge.prototype._paint = function (r) {
    this._style();
    var fixed = this.getAttribute("at"), src = this.getAttribute("src"), look = this._look, left = leftOf(r);
    var key = JSON.stringify([r.state, r.tail, r.state_fingerprint, r.why, fixed, r.events, r.refused, r.label, look, Math.round(ringOf(r) * 100), left]);
    this._result = r;
    if (key !== this._key) {
      this._key = key;
      var pill = this._pill, join = r.tail ? (r.join || ", ") + r.tail : "", two = look === "seal" && !r.verified;
      dress(pill, r);
      if (r.tone === "ok" && !fixed) pill.setAttribute("data-live", ""); else pill.removeAttribute("data-live");
      /* On a seal that is not verified, the reason takes the second line. */
      this._head.textContent = r.head; this._tail.textContent = two ? "" : join;
      var note = two ? (r.tail ? r.tail.charAt(0).toUpperCase() + r.tail.slice(1) : "The record does not check out")
        : fixed ? "as of " + day(fixed) : left;
      this._ver.hidden = !r.verified; this._note.hidden = !note; this._note.textContent = note; this._sub.hidden = !r.verified && !note;
      pill.setAttribute("aria-label", r.head + join + (fixed ? ", as of " + day(fixed) : "") + (r.verified ? ". Verified." : ".") + (left && !fixed ? " " + left.charAt(0).toUpperCase() + left.slice(1) + "." : "") + " Show the details.");
      this.setAttribute("data-status", r.state); this.setAttribute("data-verified", String(!!r.verified));
      if (r.window && r.window.end) this.setAttribute("data-until", r.window.end); else this.removeAttribute("data-until");
      if (r.state_fingerprint) this.setAttribute("data-state-fingerprint", r.state_fingerprint); else this.removeAttribute("data-state-fingerprint");
      this._fill(r, fixed, src);
      this._arrive();
      if (this._open) { this._again(); if (this._native) this._place(); }
      this.dispatchEvent(new CustomEvent("up-badge", { detail: r, bubbles: true }));
    } else {
      var t = this._panel.querySelector("[data-when]"); if (t) t.textContent = this._when(fixed);
    }
  };
  Badge.prototype._when = function (fixed) {
    if (fixed) return "Read as of " + day(fixed) + ", a fixed date.";
    return "Today at " + new Date().toLocaleTimeString(undefined, { hour: "numeric", minute: "2-digit" }) + ", by your clock." + (this._got ? " The record was fetched " + ago(this._got) + "." : "");
  };
  Badge.prototype._fill = function (r, fixed, src) {
    var p = this._panel; p.textContent = ""; dress(p, r);
    function row(dl, k) { var d = el("div"); d.appendChild(el("dt", null, k)); var dd = el("dd"); d.appendChild(dd); dl.appendChild(d); return dd; }
    var top = el("div", "top"), words = el("div"); top.appendChild(mark());
    words.appendChild(el("h2", null, r.label || "Agreement"));
    var now = el("p", "now"); now.appendChild(el("b", null, r.head)); now.appendChild(document.createTextNode(r.tail ? (r.join || ", ") + r.tail + "." : ".")); words.appendChild(now);
    top.appendChild(words); p.appendChild(top);
    var body = el("div", "body"); p.appendChild(body);
    if (r.why) body.appendChild(el("p", "why", r.why));
    if (r.window && r.window.end && r.verified) {
      var term = el("div", "term"), bar = el("div", "bar"), ends = el("div", "ends"), left = leftOf(r);
      bar.appendChild(el("i")); bar.style.setProperty("--p", Math.round(ringOf(r) * 100) + "%");
      bar.setAttribute("role", "img"); bar.setAttribute("aria-label", Math.round(ringOf(r) * 100) + " percent of the term has run");
      ends.appendChild(el("span", null, day(r.window.start)));
      if (left) ends.appendChild(el("b", null, left));
      ends.appendChild(el("span", null, day(r.window.end)));
      term.appendChild(bar); term.appendChild(ends); body.appendChild(term);
    }
    var dl = el("dl");
    if (r.parties && r.parties.length) {
      var dd = row(dl, "Parties");
      r.parties.forEach(function (x) { var line = el("span", null, (ROLES[x.role] || x.role) + ": " + x.name); line.style.display = "block"; var k = el("small", null, "key " + shortKey(x.key)); k.title = x.key; line.appendChild(k); dd.appendChild(line); });
    }
    if (r.window) row(dl, "In force").textContent = day(r.window.start) + (r.window.end ? " to " + day(r.window.end) : ", with no end date") + (r.noticed ? ". Notice to end it was given." : "");
    if (r.parents && r.parents.length) row(dl, "Depends on").textContent = r.parents.map(function (x) { return x.label + " (" + (SAY[x.status] ? SAY[x.status][1].toLowerCase() : "not in force") + ")"; }).join(", ");
    if (r.events != null) {
      var rec = row(dl, "Record");
      rec.appendChild(document.createTextNode(r.verified ? r.events + (r.events === 1 ? " event" : " events") + " accepted, " + r.signatures + (r.signatures === 1 ? " signature" : " signatures") + " matched. " : "Not accepted. "));
      var at = null; try { at = src && new URL(src, document.baseURI); } catch (e) {}
      if (at && (at.protocol === "https:" || at.protocol === "http:")) { var a = el("a", null, "Open the record"); a.href = at.href; rec.appendChild(a); }
      if (r.refused && r.verified) rec.appendChild(el("small", null, r.refused + (r.refused === 1 ? " event in the record was refused and does not count." : " events in the record were refused and do not count.")));
    }
    if (r.state_fingerprint) row(dl, "State").appendChild(el("code", null, r.state_fingerprint));
    var when = row(dl, fixed ? "Read" : "Checked"); when.setAttribute("data-when", ""); when.textContent = this._when(fixed);
    if (dl.children.length) body.appendChild(dl);
    body.appendChild(el("p", "fine", "Worked out in your browser from this record alone. Verified means the record is whole and every signature matches a key in it. It does not say who holds those keys, or whether a later event is kept somewhere else."));
    var acts = el("div", "acts"), how = el("a", "btn", "Check it yourself"), full = "";
    try { if (src && r.chain) full = "?src=" + encodeURIComponent(new URL(src, document.baseURI).href) + "&chain=" + encodeURIComponent(r.chain); } catch (e) {}
    how.href = VERIFY + full; acts.appendChild(how);
    if (src && !this._given) { var ag = el("button", "btn q", "Check again"); ag.type = "button"; ag.setAttribute("data-do", "again"); acts.appendChild(ag); }
    if (r.state_fingerprint && navigator.clipboard) { var cp = el("button", "btn q", "Copy the reference"); cp.type = "button"; cp.setAttribute("data-do", "copy"); acts.appendChild(cp); }
    body.appendChild(acts);
  };

  /* The same reading, for a page that wants more than a badge. Both need the engine: Badge.engine() returns a promise for it. */
  Badge.read = function (data, ref, at) { return read(window.UP, data, ref, at || nowTime()); };
  Badge.engine = engine;

  customElements.define("up-badge", Badge);

  /* The one-tag form: a script tag with data-src becomes a badge where it stands. */
  if (SCRIPT && SCRIPT.getAttribute("data-src") && SCRIPT.parentNode && SCRIPT.parentNode !== document.head) {
    var b = document.createElement("up-badge");
    ["src", "chain", "at", "theme", "look", "size", "engine"].forEach(function (k) { var v = SCRIPT.getAttribute("data-" + k); if (v) b.setAttribute(k, v); });
    /* The fallback link is made only for a web address, never javascript: or any other scheme. */
    var u = null; try { u = new URL(SCRIPT.getAttribute("data-src"), document.baseURI); } catch (e) {}
    if (u && (u.protocol === "https:" || u.protocol === "http:")) { var a = document.createElement("a"); a.href = u.href; a.textContent = "Agreement record"; b.appendChild(a); }
    SCRIPT.parentNode.insertBefore(b, SCRIPT.nextSibling);
  }
})();
