"""The website build (site/build_site.py, v7 design).

Not part of the language. These tests build the whole site once and check that it hangs together: every page in
the sitemap exists and carries the shared chrome, internal links resolve, the search index covers every page, and the
facts the hand-designed pages state (test counts, hashes, MCP tools) match the repository.
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import sys
from pathlib import Path

import pytest

pytest.importorskip("markdown")
pytest.importorskip("PIL")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "site"))

import build_site  # noqa: E402

from universal_paper import mcp_server  # noqa: E402
from universal_paper.canon import content_hash, jcs  # noqa: E402

PAGES = ROOT / "site" / "theme" / "pages"


@pytest.fixture(scope="module")
def dist(tmp_path_factory):
    out = tmp_path_factory.mktemp("site")
    argv = sys.argv
    sys.argv = ["build_site.py", "--out", str(out)]
    try:
        build_site.main()
    finally:
        sys.argv = argv
    return out


def page_file(dist: Path, url_path: str) -> Path:
    p = dist / url_path.lstrip("/")
    return p / "index.html" if url_path.endswith("/") else p


def sitemap_paths(dist: Path) -> list[str]:
    xml = (dist / "sitemap.xml").read_text(encoding="utf-8")
    return [u.replace("https://universalpaper.org", "") for u in re.findall(r"<loc>([^<]+)</loc>", xml)]


def test_every_page_has_the_shared_chrome(dist):
    paths = sitemap_paths(dist)
    assert "/playground/" in paths and "/" in paths
    for path in paths + ["/404.html"]:
        s = page_file(dist, path).read_text(encoding="utf-8")
        assert s.count('<main id="main"') == 1, path
        assert '<header class="hx" id="hx">' in s and '<dialog class="sd" id="search"' in s, path
        assert "/assets/site.css" in s and "/assets/site.js" in s and "/assets/search-index.js" in s, path
        # the browser owns scroll position: new pages open at the top, Back returns to where the reader was
        assert "scrollRestoration" not in s and "up-scroll-top" not in s, path
        assert "Created by <a href=\"https://uppercentile.com\">Uppercentile</a>" in s, path
        assert "submitllms" not in s.lower(), path  # badge removed (Joe, 2026-11-28)
        assert "design preview" not in s.lower(), path
        assert "Fonts: Hedvig" not in s, path  # the font credit lives on /license/ only (Joe, 2026-11-26)
        if path != "/404.html":
            assert f'<link rel="canonical" href="https://universalpaper.org{path}">' in s, path


def test_internal_links_resolve(dist):
    missing = set()
    for f in dist.rglob("*.html"):
        s = f.read_text(encoding="utf-8")
        # real attributes only: a data-src in an embed example (Verify, Playground) names a path on the reader's own site
        for ref in re.findall(r'(?<![\w-])(?:href|src)="(/[^"#?$]*)"', s):
            if ref.startswith("//"):
                continue
            target = dist / ref.lstrip("/")
            if not (target.is_file() or (target / "index.html").is_file()):
                missing.add((str(f.relative_to(dist)), ref))
    assert not missing, sorted(missing)[:20]


def test_search_index_covers_every_page(dist):
    js = (dist / "assets/search-index.js").read_text(encoding="utf-8")
    data = json.loads(js[js.index("=") + 1:].rstrip().rstrip(";"))
    urls = {e["u"] for e in data}
    assert set(sitemap_paths(dist)) <= urls
    assert data[0]["u"] == "/"


def test_faq_anchors_and_structured_data(dist):
    s = (dist / "faq/index.html").read_text(encoding="utf-8")
    ids = [qid for _g, _t, qs in build_site.FAQ for qid, *_ in qs]
    for qid in ids:
        assert f'<details class="qa" id="{qid}">' in s, qid
    ld = [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)]
    faq = next(x for x in ld if x.get("@type") == "FAQPage")
    assert [q["@id"].split("#")[1] for q in faq["mainEntity"]] == ids


def test_home_figures_come_from_the_recorded_run(dist):
    s = (dist / "index.html").read_text(encoding="utf-8")
    r = json.loads((ROOT / "explorer/conformance-results.json").read_text())
    assert f'<b>{r["pytest"]["passed"]}/{r["pytest"]["passed"] + r["pytest"]["failed"]}</b> tests passing' in s
    assert "conformance tests passing" not in s  # the count includes site and integration tests, not only conformance
    assert f'data-count="{r["js"]["passed"]}"' in s and f'data-count="{r["lab"]["runs"]}"' in s
    assert r["run"] in s
    # old links to the Playground on the home page still arrive at it
    assert 'location.replace("/playground/"' in s


def test_home_mandate_is_the_example_mandate():
    s = (PAGES / "home.html").read_text(encoding="utf-8")
    bundle = json.loads((ROOT / "examples/mandate-cap/bundle.json").read_text())
    assert set(re.findall(r"sha256:[0-9a-f]{64}", s)) <= {content_hash(m) for m in bundle["mandates"]}


def known_hashes() -> set[str]:
    """Every hash the hand-designed pages may show: anything in the conventional and confidential examples or the
    conventional trace, the Admin-Fee definition, and the conventional fee clause as signed and with one digit changed."""
    text = "".join((ROOT / p).read_text(encoding="utf-8") for p in (
        "examples/conventional/bundle.json", "examples/confidential/bundle.json", "examples/traces/conventional.trace.json"))
    found = set(re.findall(r"sha256:[0-9a-f]{64}", text))
    master = json.loads((ROOT / "examples/conventional/bundle.json").read_text())["chains"][0][0]["body"]["agreement"]
    fee = next(c for c in master["clauses"] if c["n"] == "fee")
    changed = json.loads(json.dumps(fee))
    changed["params"]["rate"] = "0.015"
    admin = json.loads((ROOT / "spec/06-terms/UP-Admin-Fee.json").read_text())
    return found | {content_hash(master), content_hash(fee), content_hash(changed), content_hash(admin)}


def test_developer_page_hashes_and_tools_match_the_repository():
    s = (PAGES / "developers.html").read_text(encoding="utf-8")
    known = known_hashes()
    shown = re.findall(r"sha256:([0-9a-f]{8,64})(?:…([0-9a-f]{4,}))?", s)
    assert len(shown) >= 6
    for head, tail in shown:  # full hashes, and shortened ones such as sha256:b6f070ef…8f990f6d
        assert any(h[7:].startswith(head) and h.endswith(tail) for h in known), f"sha256:{head}…{tail}"
    for tool in mcp_server.TOOL_DOCS:
        assert tool in s, tool


def test_home_stage_hashes_the_signed_example(dist):
    """The Write / Agree / Build stage embeds the conventional master agreement and the hash both parties signed."""
    s = (dist / "index.html").read_text(encoding="utf-8")
    bundle = json.loads((ROOT / "examples/conventional/bundle.json").read_text())
    master = bundle["chains"][0][0]["body"]["agreement"]
    embedded = json.loads(re.search(r'<script type="application/json" id="agreementData">(.*?)</script>', s, re.S).group(1))
    assert embedded == master
    assert f"const SIGNED = '{content_hash(master)[7:]}';" in s
    assert f'<b id="stBytes">{len(jcs(master)):,}</b>' in s
    names = [c["n"] for c in master["clauses"]]
    assert f"Clause {names.index('fee') + 1} of {len(names)}," in s
    fee = master["clauses"][names.index("fee")]["params"]
    assert f'<li data-p="rate"><code>rate</code><em>Rate</em><b>"{fee["rate"]}"</b></li>' in s
    assert f'<b>{{"count": {fee["due"]["count"]}, "unit": "{fee["due"]["unit"]}"}}</b>' in s


def test_home_mandate_verdicts_are_the_engines():
    s = (PAGES / "home.html").read_text(encoding="utf-8")
    ok = mcp_server.simulate_amendment("example:mandate-cap", "price", "factor", "1.02")
    no = mcp_server.simulate_amendment("example:mandate-cap", "price", "factor", "1.05")
    assert ok["accepted"] and not no["accepted"]
    assert "1.05 is above the maximum 1.02" in no["reason"] and "factor 1.05 is above the maximum 1.02" in s
    assert "Mandate cap 1.02: a 1.05 proposal is rejected (A9)" in s


def test_footer_names_the_hosted_mcp_server(dist):
    s = (dist / "faq/index.html").read_text(encoding="utf-8")
    assert build_site.L.MCP_URL in mcp_server.__doc__ and f'data-copy="{build_site.L.MCP_URL}"' in s
    assert "uvx universal-paper-mcp" in s and "uvx universal-paper-mcp" in mcp_server.__doc__


def playground_example():
    """The Playground's agreement at its starting values, built the way site/playground/playground.js builds it."""
    from universal_paper.crypto import Key

    terms = {t["id"]: t for t in build_site.term_defs(build_site.Site(type("A", (), {"domain": "universalpaper.org", "out": "/tmp", "repo": str(ROOT)})()))}
    ka, ks = Key.from_seed("playground:aggregator:Hypothetical Purchasing Group"), Key.from_seed("playground:supplier:Example Supply Co.")
    month = {"unit": "month", "count": 1}
    clauses = [
        ("fee", "UP:Admin-Fee", {"payer": "supplier", "payee": "aggregator", "rate": "0.02", "report_clause": "reporting", "period": month,
                                 "due": {"unit": "day", "count": 30}, "rounding": {"scale": 2, "mode": "half-even"}}),
        ("reporting", "UP:Sales-Reporting", {"reporter": "supplier", "recipient": "aggregator", "period": month, "due": {"unit": "day", "count": 15}}),
        ("term", "UP:Fixed-Term", {"start": "2027-01-01T00:00:00Z", "end": "2028-01-01T00:00:00Z"}),
        ("exit", "UP:Termination-Convenience", {"holders": ["aggregator", "supplier"], "notice": {"unit": "day", "count": 90}}),
    ]
    ag = {"type": "Agreement", "spec": "UP/0.1-draft", "label": "Master agreement (example)",
          "parties": [{"role": "aggregator", "party": {"key": ka.public, "name": "Hypothetical Purchasing Group"}},
                      {"role": "supplier", "party": {"key": ks.public, "name": "Example Supply Co."}}],
          "clauses": [{"n": n, "term": t, "def": content_hash(terms[t]), "params": p} for n, t, p in clauses]}
    genesis = {"type": "Event", "spec": "UP/0.1-draft", "kind": "propose", "at": "2026-12-25T00:00:00Z", "by": ka.public, "body": {"agreement": ag}}
    sigs = [ka.sign_obj(genesis), ks.sign_obj(genesis)]
    data = {"type": "Bundle", "spec": "UP/0.1-draft", "terms": list(terms.values()), "chains": [[dict(genesis, sigs=sigs)]], "disclosures": []}
    return ag, sigs, data, ks


def test_playground_states_what_the_reference_engine_computes(dist):
    """Every value the Playground page states as written (it reads the same with script off) is recomputed here with the
    Python reference engine: the contract text, the fingerprint, both signatures, the 12 checks, and the four answers."""
    from universal_paper.engine import Bundle, Evaluator
    from universal_paper.render import render_template
    from universal_paper.report import snapshot
    from universal_paper.simulate import simulate

    ag, sigs, data, ks = playground_example()
    s = (dist / "playground/index.html").read_text(encoding="utf-8")
    text = lambda h: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", h))).strip()  # noqa: E731
    bundle = Bundle(data)
    shown = [text(m) for m in re.findall(r'<p class="pg-text">(.*?)</p>', s, re.S)]
    assert shown == [render_template(bundle, bundle.terms[c["def"]]["render"], c["params"]) for c in ag["clauses"]]
    hexes = content_hash(ag).split(":", 1)[1]
    assert f'data-out="fp">{" ".join(hexes[i:i + 8] for i in range(0, 64, 8))}<' in s
    assert f'data-out="sig-a">{sigs[0]["sig"][:24]}…<' in s and f'data-out="sig-s">{sigs[1]["sig"][:24]}…<' in s
    ev = Evaluator(bundle)
    step = ev.run(content_hash(data["chains"][0][0]))[0]
    assert step.accepted and len(step.checks) == 12 and all(c.passed for c in step.checks)
    assert 'data-out="chk-a">12 of 12<' in s
    march = {"start": "2027-03-01T00:00:00Z", "end": "2027-04-01T00:00:00Z"}
    report = {"kind": "attest", "at": "2027-04-02T00:00:00Z", "by": ks.public, "chain": 0, "body": {"claim": {
        "type": "UP:Sales-Reporting/report", "clause": "reporting", "data": {"period": march, "lines": [], "total_net": {"value": "120000.00", "currency": "USD"}}}}}
    obs = simulate(data, [report], "2027-04-03T00:00:00Z")["final"]["chains"][0]["obligations"]
    pay = next(o for o in obs if o["duty"] == "pay" and o["period"] == march)
    assert pay["amount"] == {"value": "2400.00", "currency": "USD"} and pay["due"] == "2027-05-01T00:00:00Z"
    assert 'data-out="fee-a">$2,400.00<' in s and 'data-out="fee-d">Due May 1, 2027.<' in s
    whole = snapshot(ev, "2040-01-01T00:00:00Z")["chains"][0]["obligations"]
    rep = next(o for o in whole if o["duty"] == "report" and o["period"] == march)
    assert rep["due"] == "2027-04-16T00:00:00Z" and 'data-out="rep-a">April 16, 2027<' in s
    assert [o["duty"] for o in whole].count("report") == 12 and [o["duty"] for o in whole].count("pay") == 12
    assert 'data-out="term-a">24 duties<' in s
    notice = {"kind": "attest", "at": "2027-03-01T00:00:00Z", "by": ks.public, "chain": 0, "body": {"claim": {
        "type": "UP:Termination-Convenience/notice", "clause": "exit", "data": {}}}}
    assert simulate(data, [notice], "2027-03-02T00:00:00Z")["final"]["chains"][0]["window"]["end"] == "2027-05-30T00:00:00Z"
    assert 'data-out="exit-a">May 30, 2027<' in s
    md = (dist / "playground.md").read_text(encoding="utf-8")
    assert f"`{content_hash(ag)}`" in md and "$2,400.00, due May 1, 2027" in md and "April 16, 2027" in md and "May 30, 2027" in md
    for shown_text in shown:
        assert shown_text in md


def test_playground_runs_the_shipped_engine_and_terms(dist):
    """The page's engine and Term library are made from the repository at build time, never copied in."""
    src = "\n".join((ROOT / f).read_text(encoding="utf-8") for f in build_site.PLAYGROUND_ENGINE)
    assert (dist / "playground/assets/up-engine.js").read_text(encoding="utf-8") == src
    t = (dist / "playground/assets/up-terms.js").read_text(encoding="utf-8")
    terms = json.loads(t.split("window.UP_TERMS = ", 1)[1].rstrip().rstrip(";"))
    assert terms == [json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "spec/06-terms").glob("UP-*.json"))]
    s = (dist / "playground/index.html").read_text(encoding="utf-8")
    for n in ("playground.css", "up-terms.js", "up-engine.js", "playground.js"):
        body = (dist / "playground/assets" / n).read_text(encoding="utf-8")
        assert f"/playground/assets/{n}?v={hashlib.sha256(body.encode('utf-8')).hexdigest()[:10]}" in s
    assert "pgframe" not in s and "app.html" not in s and s.count("<h1") == 1
    assert '<link rel="alternate" type="text/markdown" href="/playground.md"' in s
    assert 'id="hx"' in s and 'id="fx"' in s
    app = (dist / "playground/app.html").read_text(encoding="utf-8")  # old frame address: sends visitors to the page
    assert 'content="noindex,follow"' in app and 'url=/playground/' in app


def test_spec_pages_keep_their_section_anchors(dist):
    s = (dist / "spec/axioms/index.html").read_text(encoding="utf-8")
    for i in range(1, 14):
        assert re.search(rf'<h2 id="a{i}-[a-z-]+" class="sec"><span class="sn[^"]*">A{i}</span>', s), i
    assert s.count('<div class="check">') == 13
    d = (dist / "spec/domain/index.html").read_text(encoding="utf-8")
    assert 'id="33-what-may-be-sealed"' in d and '<pre data-lang="json"><code><span class="p">{</span>' in d


def test_every_dataset_in_structured_data_has_description_license_and_creator(dist):
    # Google Search Console reads each Dataset node as an item, references inside isPartOf/hasPart included:
    # no description makes it invalid, no license or creator draws a warning.
    found = []

    def walk(o, page):
        if isinstance(o, dict):
            t = o.get("@type")
            if "Dataset" in (t if isinstance(t, list) else [t]):
                found.append(page)
                missing = [k for k in ("name", "description", "license", "creator") if not o.get(k)]
                assert not missing, f"{page}: Dataset {o.get('@id') or o.get('name')} lacks {missing}"
            for v in o.values():
                walk(v, page)
        elif isinstance(o, list):
            for v in o:
                walk(v, page)

    for p in dist.rglob("*.html"):
        for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', p.read_text(encoding="utf-8"), re.S):
            walk(json.loads(m.group(1)), str(p.relative_to(dist)))
    assert len(found) >= 3


def test_every_schema_is_served_at_its_id_and_no_placeholders_remain(dist):
    sources = sorted((ROOT / "schema").glob("*.json")) + sorted((ROOT / "examples/integrations/fingerprint-coordination/schemas").glob("*.json"))
    assert len(sources) >= 4
    for p in sources:
        sid = json.loads(p.read_text(encoding="utf-8"))["$id"]
        assert sid.startswith("https://universalpaper.org/"), sid
        served = dist / sid.removeprefix("https://universalpaper.org/")
        assert served.read_bytes() == p.read_bytes(), sid
    for name in ("universal-paper.schema.json", "trace.schema.json"):  # the unversioned alias keeps serving the current one
        assert (dist / "schema" / name).read_bytes() == (ROOT / "schema" / name).read_bytes()
    placeholder = re.compile(r"https?://[a-z0-9.-]*\.(?:example|invalid|test)(?:[/\"']|$)")
    leaks = [str(f.relative_to(dist)) for f in dist.rglob("*") if f.suffix in (".json", ".html", ".txt", ".md")
             and placeholder.search(f.read_text(encoding="utf-8"))]
    assert not leaks, leaks


def test_faq_list_is_full_width_on_phones(dist):
    """An inline grid on the FAQ once overrode the phone layout and squeezed every answer into half the screen."""
    s = (dist / "faq/index.html").read_text(encoding="utf-8")
    assert re.search(r'<div class="wrap docs faqdocs">', s) and "grid-template-columns:232px" not in s.split("<main", 1)[1]
    assert re.search(r"@media \(max-width: ?860px\) ?\{ ?\.faqdocs ?\{ ?grid-template-columns: ?minmax\(0, ?1fr\);? ?\}", s)


def test_agent_json_describes_only_what_exists(dist):
    """/.well-known/agent.json (and the root copy) for AI agents: the MCP server, its real tools, served resources."""
    a = json.loads((dist / ".well-known/agent.json").read_text(encoding="utf-8"))
    assert (dist / "agent.json").read_text(encoding="utf-8") == (dist / ".well-known/agent.json").read_text(encoding="utf-8")
    assert not (dist / ".well-known/agent-card.json").exists()  # not an A2A agent, so no A2A Agent Card
    assert [t["name"] for t in a["mcp"]["tools"]] == list(mcp_server.TOOL_DOCS)
    for t in a["mcp"]["tools"]:  # a whole first sentence: not cut at "e.g.", parentheses closed
        d = t["description"]
        assert d.endswith(".") and not d.endswith(("e.g.", "i.e.")) and d.count("(") == d.count(")"), t
        assert mcp_server.TOOL_DOCS[t["name"]].startswith(d) and len(d) > 40, t
    assert a["mcp"]["url"] == build_site.L.MCP_URL and a["mcp"]["readOnly"] is True and a["mcp"]["auth"] == "none"
    server = json.loads((ROOT / "server.json").read_text(encoding="utf-8"))
    assert a["mcp"]["registryName"] == server["name"] and a["mcp"]["version"] == server["version"]
    r = a["resources"]
    for u in [v for v in r.values() if isinstance(v, str)] + r["schemas"] + r["examples"]:
        f = dist / u.removeprefix("https://universalpaper.org/")
        assert f.is_file() or (f / "index.html").is_file(), u
    assert "/.well-known/agent.json" in (dist / "llms.txt").read_text(encoding="utf-8")
    assert r["mcpServerCard"].endswith("/.well-known/mcp/server-card.json")


def test_mcp_server_card_matches_the_hosted_server(dist):
    """The site's MCP Server Card is the same document the hosted server serves, built from server.json there."""
    from universal_paper import mcp_http

    card = json.loads((dist / ".well-known/mcp/server-card.json").read_text(encoding="utf-8"))
    assert card == mcp_http.server_card()
    assert [t["name"] for t in card["tools"]] == list(mcp_server.TOOL_DOCS)
    assert card["transport"]["endpoint"] == build_site.L.MCP_URL and card["authentication"] == {"required": False}
    assert "/.well-known/mcp/server-card.json" in (dist / "llms.txt").read_text(encoding="utf-8")


def test_api_catalog_matches_the_hosted_server_and_every_page_links_it(dist):
    """/.well-known/api-catalog (RFC 9727) is the document the hosted server serves; Pages can't send Link headers,
    so every page links it in its head, and agent.json and llms.txt list it."""
    from universal_paper import mcp_http

    cat = json.loads((dist / ".well-known/api-catalog").read_text(encoding="utf-8"))
    assert cat == mcp_http.api_catalog()
    (entry,) = cat["linkset"]
    assert entry["anchor"] == build_site.L.MCP_URL and {"service-desc", "service-doc", "status"} <= set(entry)
    for page in ("index.html", "developers/index.html", "faq/index.html", "spec/index.html", "404.html"):
        assert '<link rel="api-catalog" href="/.well-known/api-catalog">' in (dist / page).read_text(encoding="utf-8"), page
    assert json.loads((dist / ".well-known/agent.json").read_text(encoding="utf-8"))["resources"]["apiCatalog"].endswith("/.well-known/api-catalog")
    assert "/.well-known/api-catalog" in (dist / "llms.txt").read_text(encoding="utf-8")


def test_robots_welcomes_crawlers_and_states_content_signals_in_every_group(dist):
    """Every robots.txt group allows everything and carries the same Content-Signal line as the hosted server's."""
    from universal_paper import mcp_http

    text = (dist / "robots.txt").read_text(encoding="utf-8")
    groups = text.split("User-agent: ")[1:]
    assert len(groups) >= 18 and "Disallow" not in text
    for g in groups:
        assert "Allow: /\n" + build_site.CONTENT_SIGNAL + "\n" in g, g.splitlines()[0]
    assert build_site.CONTENT_SIGNAL in mcp_http.ROBOTS and "Sitemap: https://" in text


def test_agent_discovery_links_and_mcp_structured_data(dist):
    """Every page links agent.json in its head, and Developers describes the MCP server as a SoftwareApplication."""
    for page in ("index.html", "developers/index.html", "faq/index.html", "spec/index.html"):
        assert 'href="/.well-known/agent.json"' in (dist / page).read_text(encoding="utf-8"), page
    s = (dist / "developers/index.html").read_text(encoding="utf-8")
    apps = [d for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
            for d in [json.loads(m)] if d.get("@type") == "SoftwareApplication"]
    assert len(apps) == 1 and apps[0]["potentialAction"]["target"] == build_site.L.MCP_URL
    assert [f.split(":")[0] for f in apps[0]["featureList"]] == list(mcp_server.TOOL_DOCS)


def test_home_hero_copy(dist):
    s = (dist / "index.html").read_text(encoding="utf-8")
    assert '<h1 class="display">Everything comes from <em>agreement</em>.</h1>' in s
    assert "Sign one, and every system and agent reaches the same answers." in s
    # the underline is a background on <em>, drawn at every width (no ::after that a phone rule could hide)
    assert ".hero .display em { font-style: normal; background: linear-gradient(var(--coral)" in s
    assert ".hero .display em::after" not in s


def test_titles_and_descriptions_fit_search_results(dist):
    """Search results cut titles past ~60 characters and descriptions past ~155; every page stays within both."""
    for f in dist.rglob("*.html"):
        s = f.read_text(encoding="utf-8")
        t = re.search(r"<title>(.*?)</title>", s, re.S)
        m = re.search(r'<meta name="description" content="([^"]*)"', s)
        assert t and len(html.unescape(t.group(1))) <= 60, (f, t and t.group(1))
        assert m and len(html.unescape(m.group(1))) <= 155, (f, m and m.group(1))


def test_counters_carry_real_numbers_without_script(dist):
    """Crawlers and agents read the raw HTML, so each count-up holds its real value before any script runs."""
    s = (dist / "index.html").read_text(encoding="utf-8")
    counts = re.findall(r'<span data-count="(\d+)">([^<]*)</span>', s)
    assert len(counts) == 4 and all(v == n for v, n in counts), counts
    assert counts[0][0] == str(json.loads((ROOT / "explorer/conformance-results.json").read_text())["pytest"]["passed"])


def test_developers_headline_is_agreement_led(dist):
    s = (dist / "developers/index.html").read_text(encoding="utf-8")
    assert '<h1 class="display">The agreement layer every system can read.</h1>' in s
    assert "contract layer" not in s


def test_hero_timeline_uses_the_real_fingerprint(dist):
    """The underline under "agreement" plays out the conventional example: its real fingerprint, both signatures, active."""
    s = (dist / "index.html").read_text(encoding="utf-8")
    sys.path.insert(0, str(ROOT / "src"))
    from universal_paper.canon import content_hash
    agreement = json.loads((ROOT / "examples/conventional/bundle.json").read_text(encoding="utf-8"))["chains"][0][0]["body"]["agreement"]
    h = content_hash(agreement).split(":", 1)[1]
    tl = s[s.index('<div class="tl" id="tl"'):s.index("</div>", s.index('<div class="tl" id="tl"'))]
    assert 'aria-hidden="true" hidden' in tl  # decorative; script reveals it, so no-JS readers get the plain headline
    assert f"{h[:8]}…{h[-8:]}" in tl
    for label in ("Aggregator signed", "Supplier signed", "Status: active"):
        assert label in tl
    assert "animation: underline-in 2.8s" in s and "const START = 600, DRAW = 2800" in s  # CSS and script keep one clock


TRUST = ("/privacy/", "/terms/", "/legal/", "/security/", "/support/", "/accessibility/", "/ai-disclosure/")


def test_trust_pages_are_served_and_linked_everywhere(dist):
    """The seven trust pages exist, every page's footer links all seven, and llms.txt, agent.json and the sitemap list them."""
    for p in TRUST:
        s = (dist / p.strip("/") / "index.html").read_text(encoding="utf-8")
        assert s.count("<h1") == 1 and f'<a href="{p}" aria-current="page">' in s
    for f in dist.rglob("index.html"):
        s = f.read_text(encoding="utf-8")
        if '<footer' in s:
            assert all(f'<a href="{p}"' in s for p in TRUST), f
    llms, sitemap = (dist / "llms.txt").read_text(encoding="utf-8"), (dist / "sitemap.xml").read_text(encoding="utf-8")
    agent = json.loads((dist / ".well-known/agent.json").read_text(encoding="utf-8"))["resources"]
    for p in TRUST:
        assert f"https://universalpaper.org{p}" in llms and f"<loc>https://universalpaper.org{p}</loc>" in sitemap
        assert f"https://universalpaper.org{p}" in agent.values()


def test_ai_disclosure_page_matches_the_project(dist):
    """/ai-disclosure/ summarizes Universal Paper for AI systems. Its counts and names follow the repository, and it
    keeps the project's rules: a language, not a business; separately (not independently) written engines; no reply times."""
    s = (dist / "ai-disclosure/index.html").read_text(encoding="utf-8")
    terms = sorted(p.stem for p in (ROOT / "spec/06-terms").glob("UP-*.json"))
    assert len(terms) == 16 and "sixteen" in s and all(t.replace("UP-", "UP:", 1) in s for t in terms)
    assert "thirteen tools" in s and len(mcp_server.TOOL_DOCS) == 13 and all(f"<code>{n}</code>" in s for n in mcp_server.TOOL_DOCS)
    assert "thirteen axioms (A1 to A13)" in s and "## A13" in (ROOT / "spec/03-axioms.md").read_text(encoding="utf-8")
    for fact in ("California limited liability company", "contact@uppercentile.com", "CC BY 4.0", "Apache-2.0", "CC0 1.0",
                 "X12 845, 844, 849 and 867", "separately written", "best-effort", "https://mcp.universalpaper.org/mcp"):
        assert fact in s, fact
    for bad in ("independently implemented", "Founder", "business days", "within 30"):
        assert bad not in s, bad


def test_legal_page_quotes_the_spec_it_cites(dist):
    """The legal and compliance page quotes axiom A6 and the UP:Overlay text word for word, says the overlay example lets the
    existing agreement control, links every spec section it relies on, and carries the not-legal-advice notice."""
    s = (dist / "legal/index.html").read_text(encoding="utf-8")
    text = html.unescape(re.sub(r"<[^>]+>", "", s))
    assert "Not legal advice." in text and "does not give legal advice" in text
    axioms = (ROOT / "spec/03-axioms.md").read_text(encoding="utf-8")
    a6 = re.search(r"## A6 Value neutrality\n\n(.*?)\n", axioms).group(1)
    assert re.sub(r"\*\*", "", a6).replace(" ", " ") in text.replace("\u201c", "").replace("\u201d", "")
    overlay = json.loads((ROOT / "spec/06-terms/UP-Overlay.json").read_text(encoding="utf-8"))
    assert set(overlay["params"]["governs"]["type"].replace('"', "").split(" | ")) == {"document", "this-record"}
    assert "It does not amend or replace that agreement." in overlay["render"] and "It does not amend or replace that agreement." in text
    bundle = (ROOT / "examples/overlay/bundle.json").read_text(encoding="utf-8")
    assert '"governs": "document"' in bundle or '"governs":"document"' in bundle
    for href in ("/spec/axioms/#a6-value-neutrality", "/spec/axioms/#a8-rendering-binding-ricardian", "/spec/axioms/#a9-bounded-delegation",
                 "/spec/axioms/#a10-verifiable-confidentiality", "/spec/terms/UP-Overlay/", "/spec/domain/#13-keys-and-signatures",
                 "/spec/overview/#71-antitrust", "/spec/mapping-guide/#2-agreements-on-existing-paper-overlay", "/privacy/", "/license/"):
        assert f'href="{href}"' in s, href
    for cite in ("15 U.S.C. §7001(a)", "15 U.S.C. §7006(5)", "UETA §2(8)", "15 U.S.C. §7001(h)", "15 U.S.C. §1", "17 U.S.C. §512",
                 "47 U.S.C. §230(c)(1)", "42 C.F.R. §1001.952(j)"):
        assert cite in text, cite
    assert not re.search(r"within \d+ (?:working |business )?days", text)  # no response-time promises


def test_privacy_policy_matches_what_the_site_loads(dist):
    """The privacy policy says pages make no third-party requests. Keep that true for every page, stylesheet and script."""
    resource = re.compile(
        r'<(?:script|img|iframe|link|source|video|audio|embed|object|track|input)\b[^>]*?\b(?:src|href|srcset|data|poster)="((?:https?:)?//[^/"\s]+)[^"]*"'
    )
    css_url = re.compile(r'(?:url\(\s*[\'"]?|@import\s+[\'"])((?:https?:)?//[^/\'")\s]+)')
    js_fetch = re.compile(r'(?:fetch|importScripts|import)\(\s*[\'"`]((?:https?:)?//[^/\'"`\s]+)')
    hosts = {}
    for f in sorted(dist.rglob("*")):
        if f.suffix not in {".html", ".css", ".js"}:
            continue
        s = f.read_text(encoding="utf-8")
        found = []
        if f.suffix == ".html":
            for m in resource.finditer(s):
                tag = m.group(0)
                if tag.startswith("<link") and not re.search(r'rel="(?:stylesheet|preconnect|dns-prefetch|prefetch|prerender|icon|preload|modulepreload|manifest)"', tag):
                    continue
                found.append(m.group(1))
        found += [m.group(1) for m in css_url.finditer(s)] + [m.group(1) for m in js_fetch.finditer(s)]
        for h in found:
            host = h.split("//", 1)[1]
            if host != "universalpaper.org":
                hosts.setdefault(host, str(f.relative_to(dist)))
        if f.suffix == ".html":
            assert "document.cookie" not in s, f
    assert not hosts, hosts
    privacy = (dist / "privacy/index.html").read_text(encoding="utf-8")
    assert "No third-party requests." in privacy and "mcp.universalpaper.org/stats" in privacy
    assert "submitllms" not in privacy.lower()


def test_security_fallback_matches_security_md(dist):
    page = (dist / "security/index.html").read_text(encoding="utf-8")
    policy = (ROOT / "SECURITY.md").read_text(encoding="utf-8")
    assert "contact@uppercentile.com" in page and "email contact@uppercentile.com and ask for a private channel" in policy
    assert "Contact: mailto:contact@uppercentile.com" in (dist / ".well-known/security.txt").read_text(encoding="utf-8")


def test_no_page_shows_raw_css(dist):
    """Page styles sit inside <style>; CSS never leaks into the page text. CSS shown on purpose, as a code sample in a
    <pre> (the Paperf page's web snippet), is not a leak."""
    for f in dist.rglob("*.html"):
        body = re.sub(r"<(style|script|pre)\b.*?</\1>", "", f.read_text(encoding="utf-8").split("<body", 1)[-1], flags=re.S)
        assert not re.search(r"\.[a-z-]+ \{ [a-z-]+: ", body), f


def test_shared_assets_are_versioned_by_content(dist):
    """Every page asks for site.css and site.js by a hash of their content, so a phone never pairs fresh
    HTML with a cached old stylesheet after a deploy (GitHub Pages caches assets for ten minutes)."""
    import hashlib

    want = hashlib.sha256((dist / "assets/site.css").read_bytes() + (dist / "assets/site.js").read_bytes()).hexdigest()[:10]
    for path in ("index.html", "privacy/index.html", "faq/index.html"):
        s = (dist / path).read_text(encoding="utf-8")
        assert f'/assets/site.css?v={want}"' in s and f'/assets/site.js?v={want}"' in s, path


def test_trust_pages_promise_no_reply_time_and_keep_the_audit_caveat(dist):
    """Joe's rule: replies to email are best effort, never a promised time. The audit stays labelled as our own."""
    for path in ("privacy/index.html", "support/index.html"):
        s = (dist / path).read_text(encoding="utf-8")
        assert "30 days" not in s and "best-effort" in s.replace("best effort", "best-effort"), path
    sec = (dist / "security/index.html").read_text(encoding="utf-8")
    for fact in ("signed provenance attestation", "trusted publishing", "Dependabot", "read-only token", "non-root user",
                 "16 issues", "our own team"):
        assert fact in sec, fact


def test_claude_connector_guide_is_served_and_linked(dist):
    """/docs/claude/ is the documentation link on the Claude directory listing, so its address is permanent."""
    page = (dist / "docs/claude/index.html").read_text(encoding="utf-8")
    assert "<h1 class=\"display\">Universal Paper in Claude</h1>" in page
    assert page.count('type="application/ld+json"') >= 3 and '"@type":"HowTo"' in page.replace('": "', '":"')
    assert "13 read-only tools" in page and "https://mcp.universalpaper.org/mcp" in page
    for tool in ("validate_bundle", "simulate_price_conformity", "get_example"):
        assert f"<code>{tool}</code>" in page
    assert 'href="/docs/claude/"' in (dist / "index.html").read_text(encoding="utf-8")  # footer, every page
    assert "/docs/claude/" in (dist / "developers/index.html").read_text(encoding="utf-8").split('id="mcp"', 1)[1]
    assert 'href="/docs/claude/#troubleshooting"' in (dist / "support/index.html").read_text(encoding="utf-8")
    assert "https://universalpaper.org/docs/claude/" in (dist / "llms.txt").read_text(encoding="utf-8")
    assert "https://universalpaper.org/docs/claude/" in (dist / "sitemap.xml").read_text(encoding="utf-8")
    assert json.loads((dist / ".well-known/agent.json").read_text(encoding="utf-8"))["resources"]["claudeGuide"].endswith("/docs/claude/")
    short = (dist / "claude/index.html").read_text(encoding="utf-8")
    assert 'url=/docs/claude/' in short and 'content="noindex"' in short and "/claude/" not in (dist / "sitemap.xml").read_text(encoding="utf-8").replace("/docs/claude/", "")


def test_claude_directory_listing_is_the_claude_option(dist):
    """The connector is published in Claude's directory: Claude users are sent there, other clients keep every option."""
    d = "https://claude.ai/directory/universal-paper"
    guide = (dist / "docs/claude/index.html").read_text(encoding="utf-8")
    assert guide.count(d) >= 2 and "add-custom-connector" not in guide
    assert "https://mcp.universalpaper.org/mcp" in guide  # the custom-connector fallback stays
    for path in ("index.html", "developers/index.html", "support/index.html", "faq/index.html"):
        assert d in (dist / path).read_text(encoding="utf-8"), path
    dev = (dist / "developers/index.html").read_text(encoding="utf-8")
    assert "claude mcp add --transport http" in dev and "uvx universal-paper-mcp" in dev
    assert d in (dist / "llms.txt").read_text(encoding="utf-8")
    assert json.loads((dist / ".well-known/agent.json").read_text(encoding="utf-8"))["mcp"]["claudeDirectory"] == d


def test_chatgpt_plugin_guide_is_served_and_linked(dist):
    """/docs/chatgpt/ mirrors the Claude guide for the ChatGPT plugin listing; its address is permanent too."""
    d = "https://chatgpt.com/plugins/plugin_asdk_app_6b09c3ea78c48191a51566aae625917a"
    page = (dist / "docs/chatgpt/index.html").read_text(encoding="utf-8")
    assert "<h1 class=\"display\">Universal Paper in ChatGPT</h1>" in page
    assert page.count('type="application/ld+json"') >= 3 and '"@type":"HowTo"' in page.replace('": "', '":"')
    assert "13 read-only tools" in page and "https://mcp.universalpaper.org/mcp" in page and page.count(d) >= 2
    assert "Let&rsquo;s build an app using Universal Paper" in page and 'id="build-an-app"' in page
    for tool in ("validate_bundle", "simulate_price_conformity", "get_example"):
        assert f"<code>{tool}</code>" in page
    article = page.split('<article class="prose">', 1)[1].split("</article>", 1)[0]
    assert "Anthropic" not in article and "Claude" not in article.replace('Using Claude? See the <a href="/docs/claude/">Claude connector guide</a>', "")
    # Both guides list each other, and every Claude placement now offers ChatGPT beside it.
    claude = (dist / "docs/claude/index.html").read_text(encoding="utf-8")
    assert 'href="/docs/chatgpt/"' in claude and 'href="/docs/claude/"' in page
    for path in ("index.html", "developers/index.html", "support/index.html", "faq/index.html"):
        s = (dist / path).read_text(encoding="utf-8")
        assert d in s and "https://claude.ai/directory/universal-paper" in s, path
    home = (dist / "index.html").read_text(encoding="utf-8")
    foot = home.split('<footer class="fx" id="fx">', 1)[1]
    assert "Listed in <a" in foot and 'class="lpill"' not in foot  # footer, every page: plain text links, no buttons
    assert 'class="listed on-dark"' in (dist / "developers/index.html").read_text(encoding="utf-8")  # the pills stay here
    assert 'href="/docs/chatgpt/#troubleshooting"' in (dist / "support/index.html").read_text(encoding="utf-8")
    for f in ("llms.txt", "sitemap.xml"):
        assert "https://universalpaper.org/docs/chatgpt/" in (dist / f).read_text(encoding="utf-8"), f
    agent = json.loads((dist / ".well-known/agent.json").read_text(encoding="utf-8"))
    assert agent["mcp"]["chatgptDirectory"] == d and agent["resources"]["chatgptGuide"].endswith("/docs/chatgpt/")


# ----------------------------------------------------------------------------- Research (not part of the language)
import research  # noqa: E402
import research_library  # noqa: E402

RESEARCH_NOTICE = "Research is not part of the Universal Paper language. It may grow, change, or be withdrawn. Agreements do not depend on it."
RESEARCH_PAGES = ["/research/"] + [f"/research/{e['slug']}/" for e in research_library.ENTRIES]
EXAMPLE = ROOT / "site/theme/research/example"
# the published fingerprints of the four example files (Reusable 003); they must never change
EXAMPLE_FINGERPRINTS = {
    "manifest.json": "sha256:44bb1bb2ebbbd0bd3e05f9c3f7b539c5057b43d194f56a027d458167d3d293ae",
    "trace-eligibility.json": "sha256:0da4824fb755d7c1acb3a7b85c21a11a063db5666adac06ac333fd057e262e38",
    "trace-fee.json": "sha256:c398d0b7052d0c4ee706011a41363091198a66a3c2906ba1130ceb97d52326d0",
    "trace-amendment.json": "sha256:5210769fdb99b09fe422cc202350117c5f77b369d1258a211029769558eee6df",
}
# the published fingerprints of the five files of Reusable 012 (explanations and the traces they cite); they must never change
EXPLANATION_FINGERPRINTS = {
    "explanation-fee.json": "sha256:4a4d0bf6892d661da46b30b852333959dabd5a5c832c1b9816ed052d3b28349a",
    "explanation-rate.json": "sha256:b7843805d27d86804d79e1b58eea45a03234c6427d50e01074ed18f295389cea",
    "explanation-prices.json": "sha256:7018a0dac8cd63b78865ff610f6a151d043942975a87f0995720e5edd6ae10f0",
    "trace-fee-claimed.json": "sha256:f20088bb40352e5b0bef366f526c488037b5cdddc0c0d30440f986d2d87a1af2",
    "trace-prices.json": "sha256:ae5062217db835669d061d2dbaebc3e542666ecfb53f9441c5ef60b72504bbcd",
}


def test_header_groups_on_every_page(dist):
    """Three dropdown groups (Language, Build, Research) plus FAQ, each button wired to its panel in one shared frame,
    and the same groups in the small-screen sheet. Research pages mark the Research group as current. The footer marks
    the page you are on and carries the short legal notice, which links the Terms of use."""
    for f in dist.rglob("*.html"):
        s = f.read_text(encoding="utf-8")
        if '<header class="hx" id="hx">' not in s:
            continue  # redirects and the framed Playground app
        head = s[s.index('<header class="hx" id="hx">'):s.index("</header>")]
        assert s.count('id="hx"') == 1 and s.count('id="fx"') == 1, f  # the header and footer script find them by id
        assert re.findall(r'aria-controls="(hx-\w+)"', head) == ["hx-language", "hx-build", "hx-research", "hx-sheet"], f
        for g in ("language", "build", "research"):
            assert f'<div class="hx-panel" id="hx-{g}" role="group" aria-label=' in head, f
        assert head.count('<div class="hx-drop" hidden><div class="hx-frame">') == 1 and head.count('<p class="hx-strip">') == 3, f
        assert '<li><a class="hx-t" href="/faq/"' in head and head.count('<details class="hx-g" name="hx-g"') == 3, f
        assert 'href="/research/"' in head and 'href="https://github.com/Uppercentile/universal-paper">GitHub' in head, f
        foot = s.split('<footer class="fx" id="fx">', 1)[1]
        assert '<h4>Project</h4> <ul>' in foot and 'href="/research/"' in foot and '<span class="fx-hl" aria-hidden="true">' in foot, f
        assert '<span class="fx-note"><b>Not legal advice.</b>' in foot and 'See the <a href="/terms/">Terms of use</a>' in foot, f
        assert "Uppercentile, the project's stewards and its contributors are not liable" in foot and "data-fx-top" in foot, f
    page = (dist / "research/trace-freshness/index.html").read_text(encoding="utf-8")
    assert 'aria-controls="hx-research" data-current="true"' in page and '<details class="hx-g" name="hx-g" open><summary>Research' in page
    spec = (dist / "spec/axioms/index.html").read_text(encoding="utf-8")
    assert 'aria-controls="hx-language" data-current="true"' in spec and 'class="hx-link" href="/spec/axioms/" aria-current="page"' in spec
    assert '<li><a href="/spec/axioms/" aria-current="page">Axioms</a></li>' in spec  # footer marks the page too
    css, js = (ROOT / "site/theme/site.css").read_text(encoding="utf-8"), (ROOT / "site/theme/site.js").read_text(encoding="utf-8")
    assert ".hx-drop {" in css and ".fx .fgrid {" in css and "nx-" not in css and ".menu-sheet" not in css
    assert "getElementById('hx')" in js and "getElementById('fx')" in js and "menuBtn" not in js
    # X stays beside Back to top at the right edge on every width; Back to top moves the focus only from the keyboard
    for page in (ROOT / "site/theme/pages").glob("*.html"):  # the old header id is gone; a script that looks for it throws on scroll
        assert "$('#nav')" not in page.read_text(encoding="utf-8"), page
    assert ".xlink { margin-left: 0" not in css and "if (e.detail === 0 && home) home.focus(" in js


def test_terms_protect_the_same_parties_as_the_footer(dist):
    """The footer notice and the Terms of use name the same parties in the warranty and liability protections."""
    terms = (dist / "terms" / "index.html").read_text(encoding="utf-8")
    body = terms.split("<main", 1)[1].split("</main>", 1)[0]
    who = "Uppercentile, the project’s stewards and its contributors"
    assert f"{who} make no warranties" in body and f"{who} are not liable to you" in body
    assert "no attorney-client relationship with Uppercentile, the project’s stewards or its contributors" in body
    assert "“The project’s stewards” means" in body and "“Its contributors” means" in body


def test_research_pages_carry_the_notice_and_files(dist):
    paths = sitemap_paths(dist)
    for p in RESEARCH_PAGES:
        assert p in paths, p
        s = page_file(dist, p).read_text(encoding="utf-8")
        notice = ('<div class="announce rs-notice" role="note" aria-label="Research notice"><div class="wrap"><span class="pill">Research</span>'
                  f"<span>{RESEARCH_NOTICE}</span></div></div>")
        assert notice in s.split("<header", 1)[0], p  # word for word, above the header
        assert '<meta name="robots" content="index,follow">' in s and "Preview only" not in s and "sample-" not in s, p
        assert "<style>" in s and ".rs-hero .display" in s, p
    for e in research_library.ENTRIES:
        s = page_file(dist, f"/research/{e['slug']}/").read_text(encoding="utf-8")
        assert f'data-research-kind="{e["kind"]}" data-research-number="{e["n"]}"' in s
        assert "/* A thin progress line while reading a note. */" in s  # research-read.js on every entry
        assert ("Research experiments: recompute the fingerprint of each example file" in s) == (e["kind"] == "experiment" and e.get("explorer") != "none")  # research.js on experiments with an explorer
        assert ('<script type="application/json" id="rs-data">' in s) == (e["kind"] == "experiment" and e.get("explorer") != "none")
        assert (dist / "research" / e["slug"] / "entry.json").is_file() and (dist / "research" / f"{e['slug']}.md").is_file()
        ld = [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)]
        crumbs = [x for x in ld if x["@type"] == "BreadcrumbList"]
        assert len(crumbs) == 1 and len(crumbs[0]["itemListElement"]) == 4
    index = (dist / "research/index.html").read_text(encoding="utf-8")
    assert "Research index: search, facets and views" in index and "window.RX_DATA=" in index and index.count('<li class="rx-row"') == len(research_library.ENTRIES)
    # the index's library: every entry a heading, one short line (its brief, at most 140 characters) and a preview that opens in place
    assert index.count('<h3 class="rx-t">') == index.count('<p class="rx-brief">') == index.count('<details class="rx-pv" name="rx-pv">') == len(research_library.ENTRIES)
    for x in json.loads((dist / "research/index.json").read_text(encoding="utf-8"))["entries"]:
        assert 1 <= len(x["brief"]) <= 140 and list(x).index("brief") == list(x).index("summary") + 1, x["number"]
        assert f'<p class="rx-brief">{html.escape(x["brief"], quote=True)}</p>' in index, x["number"]
    exp = (dist / "research/three-traces-recomputed/index.html").read_text(encoding="utf-8")
    assert '<p class="rs-result-v">Held in part</p>' in exp and "The repository&#39;s JavaScript engine was not run for this experiment." in exp
    cited = (dist / "research/three-answers-cited/index.html").read_text(encoding="utf-8")
    assert '<p class="rs-result-v">Held in part</p>' in cited and cited.count('role="tabpanel"') == 3 and cited.count('data-label="Change one detail"') == 3
    data = json.loads(re.search(r'<script type="application/json" id="rs-data">(.*?)</script>', cited, re.S).group(1).replace("<\\/", "</"))
    assert [x["fingerprint"] for x in data] == [EXPLANATION_FINGERPRINTS[f"explanation-{k}.json"] for k in ("fee", "rate", "prices")]
    assert all(x["change"]["path"] == ["answer"] and x["change"]["to"] != x["trace"]["answer"] for x in data)
    note = (dist / "research/cited-explanations/index.html").read_text(encoding="utf-8")
    assert 'class="rs-file rs-worked"' in note and "explanation-fee.json" in note and "summary.json" not in note
    # the research schemas live apart from the language's /schema/
    assert not list((dist / "schema").rglob("*research*")) and not (dist / "schema/entry.schema.json").exists()
    search = (dist / "assets/search-index.js").read_text(encoding="utf-8")
    for p in RESEARCH_PAGES:
        assert f'"u":"{p}"' in search, p


def test_research_example_files_are_served_byte_for_byte(dist):
    for name, fp in EXAMPLE_FINGERPRINTS.items():
        served = (dist / "research/query-test-vectors" / name).read_bytes()
        assert served == (EXAMPLE / name).read_bytes(), name
        assert content_hash(json.loads(served)) == fp, name
    for name, fp in EXPLANATION_FINGERPRINTS.items():
        served = (dist / "research/explanation-test-vectors" / name).read_bytes()
        assert served == (EXAMPLE / name).read_bytes(), name
        assert content_hash(json.loads(served)) == fp, name
    explain = json.loads((EXAMPLE / "explain.json").read_text(encoding="utf-8"))
    assert {f["name"]: f["fingerprint"] for f in explain["files"]} == EXPLANATION_FINGERPRINTS
    assert not (dist / "research/explanation-test-vectors/explain.json").exists()  # an input to the build, not a published file
    summary = json.loads((EXAMPLE / "summary.json").read_text(encoding="utf-8"))
    assert summary["manifest"]["fingerprint"] == EXAMPLE_FINGERPRINTS["manifest.json"]
    assert [t["fingerprint"] for t in summary["example"]["traces"]] == [EXAMPLE_FINGERPRINTS[f"trace-{q}.json"] for q in ("eligibility", "fee", "amendment")]


def test_research_trace_states_are_the_reference_engines():
    """Every state fingerprint the example traces name is the one the reference interpreter derives from the public bundle."""
    bundle = json.loads((ROOT / "examples/generative/bundle.json").read_text(encoding="utf-8"))
    derived = mcp_server.derive_state(bundle, "2027-03-01T00:00:00Z")
    state = {content_hash(bundle["chains"][c["chain"]][0]): c["state_hash"] for c in derived["chains"]}
    assert state["sha256:306149286ea760f5a855d1ea2ad9da8ed7a349a272d0d9ed0128c179c09fc3af"] == "sha256:c198cefe6c519bf30af389a71fb0bc346f5fd3906865d1662941b47db3e31424"
    for name in EXAMPLE_FINGERPRINTS:
        if name.startswith("trace-"):
            for s in json.loads((EXAMPLE / name).read_text(encoding="utf-8"))["state"]:
                assert state[s["chain"]] == s["fingerprint"], (name, s["chain"])
    for name in ("trace-fee-claimed.json", "trace-prices.json"):  # asked about other moments
        t = json.loads((EXAMPLE / name).read_text(encoding="utf-8"))
        then = {content_hash(bundle["chains"][c["chain"]][0]): c["state_hash"] for c in mcp_server.derive_state(bundle, t["inputs"]["at"])["chains"]}
        for s in t["state"]:
            assert then[s["chain"]] == s["fingerprint"], (name, s["chain"])


def test_research_explanation_citations_check_out():
    """Experiment 011's checks, rerun on the reference interpreter: every quotation is in the text render_text returns,
    every cited event is on its chain and accepted, the Mandate bound is the Mandate's, and every cited trace is the
    published file with that fingerprint."""
    bundle = json.loads((ROOT / "examples/generative/bundle.json").read_text(encoding="utf-8"))
    checked = mcp_server.validate_bundle(bundle)
    position = {c["chain_id"]: c["chain"] for c in checked["chains"]}
    events = {e["event_hash"]: (c["chain_id"], e) for c in checked["chains"] for e in c["events"]}
    mandates = {content_hash(m): m for m in bundle["mandates"]}
    seen = {"clause": 0, "event": 0, "mandate": 0, "trace": 0}
    for name in ("explanation-fee.json", "explanation-rate.json", "explanation-prices.json"):
        x = json.loads((EXAMPLE / name).read_text(encoding="utf-8"))
        for c in x["cites"]:
            seen[c["type"]] += 1
            if c["type"] == "clause":
                assert c["quote"] in mcp_server.render_text(bundle, position[c["chain"]]), (name, c["clause"])
            elif c["type"] == "event":
                chain, e = events[c["event"]]
                assert (chain, e["kind"], e["at"], e["accepted"]) == (c["chain"], c["kind"], c["at"], True), (name, c["event"])
            elif c["type"] == "mandate":
                assert mandates[c["fingerprint"]]["scope"]["terms"][c["term"]][c["param"]] == c["bound"], name
            else:
                path = c["url"].removeprefix("https://universalpaper.org/research/")
                folder, file = path.split("/")
                src = EXAMPLE / file
                assert folder in ("query-test-vectors", "explanation-test-vectors") and content_hash(json.loads(src.read_text(encoding="utf-8"))) == c["fingerprint"], (name, path)
        if x.get("action"):
            chain, e = events[x["action"]["event"]]
            assert (chain, e["kind"], e["at"], e["accepted"]) == (x["action"]["chain"], x["action"]["kind"], x["action"]["at"], x["action"]["accepted"]), name
    assert seen == {"clause": 4, "event": 5, "mandate": 1, "trace": 3}, seen


def _research_validator(dist):
    """A standard draft 2020-12 validator (jsonschema), with the five research schemas registered at their $id."""
    jsonschema = pytest.importorskip("jsonschema")
    referencing = pytest.importorskip("referencing")
    schemas = {n: json.loads((dist / "research/schema/0" / f"{n}.schema.json").read_text(encoding="utf-8"))
               for n in ("entry", "index", "query-manifest", "query-trace", "explanation")}
    registry = referencing.Registry().with_resources(
        (s["$id"], referencing.Resource.from_contents(s, default_specification=referencing.jsonschema.DRAFT202012)) for s in schemas.values())
    for s in schemas.values():
        jsonschema.Draft202012Validator.check_schema(s)  # each schema is itself valid draft 2020-12
    fmt = jsonschema.Draft202012Validator.FORMAT_CHECKER
    return {n: jsonschema.Draft202012Validator(s, registry=registry, format_checker=fmt) for n, s in schemas.items()}


def test_research_json_validates_against_its_schemas(dist):
    v = _research_validator(dist)
    for n, s in ((n, json.loads((dist / "research/schema/0" / f"{n}.schema.json").read_text(encoding="utf-8"))) for n in v):
        assert s["$id"] == f"https://universalpaper.org/research/schema/0/{n}.schema.json"  # served at its $id
        assert s["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    index = json.loads((dist / "research/index.json").read_text(encoding="utf-8"))
    errors = {"index.json": [e.message for e in v["index"].iter_errors(index)]}
    assert len(index["entries"]) == len(research_library.ENTRIES)
    for row in index["entries"]:
        full = json.loads((dist / "research" / row["slug"] / "entry.json").read_text(encoding="utf-8"))
        errors[f"{row['slug']}/entry.json"] = [e.message for e in v["entry"].iter_errors(full)]
        assert {k: full[k] for k in row} == row, row["slug"]  # each entry.json agrees with its row in the index
    vec = dist / "research/query-test-vectors"
    errors["manifest.json"] = [e.message for e in v["query-manifest"].iter_errors(json.loads((vec / "manifest.json").read_text()))]
    for q in ("eligibility", "fee", "amendment"):
        errors[f"trace-{q}.json"] = [e.message for e in v["query-trace"].iter_errors(json.loads((vec / f"trace-{q}.json").read_text()))]
    exp = dist / "research/explanation-test-vectors"
    for name in EXPLANATION_FINGERPRINTS:
        schema = "explanation" if name.startswith("explanation-") else "query-trace"
        errors[f"explanation-test-vectors/{name}"] = [e.message for e in v[schema].iter_errors(json.loads((exp / name).read_text()))]
    n = len(research_library.ENTRIES)
    assert len(errors) == 1 + n + 1 + 3 + 5 and not any(errors.values()), {k: x for k, x in errors.items() if x}
    assert set(index["schemas"].values()) == {s["$id"] for s in (json.loads(f.read_text(encoding="utf-8")) for f in (dist / "research/schema/0").glob("*.json"))}
    for k in ("summary.json",):
        json.loads((dist / "research/query-surfaces" / k).read_text(encoding="utf-8"))


def test_research_schemas_refuse_bad_records(dist):
    """The nine records validate.rb refuses are refused by a standard validator too."""
    v = _research_validator(dist)
    question = json.loads((dist / "research/who-may-name-questions/entry.json").read_text(encoding="utf-8"))
    note = json.loads((dist / "research/query-surfaces/entry.json").read_text(encoding="utf-8"))
    manifest = json.loads((dist / "research/query-test-vectors/manifest.json").read_text(encoding="utf-8"))
    explanation = json.loads((dist / "research/explanation-test-vectors/explanation-fee.json").read_text(encoding="utf-8"))
    bad = [("a question with status exploring", "entry", {**question, "status": "exploring"}),
           ("an unknown kind", "entry", {**question, "kind": "paper"}),
           ("four topics", "entry", {**question, "topics": ["queries", "fees", "pricing", "sealing"]}),
           ("an answered question with no answered_by", "entry", {**question, "status": "answered"}),
           ("a note with a parent", "entry", {**note, "parent": 2}),
           ("a manifest that names a new engine call", "query-manifest", {**manifest, "questions": [{**manifest["questions"][0], "call": "my_new_call"}]}),
           ("an explanation with no left_open list", "explanation", {k: x for k, x in explanation.items() if k != "left_open"}),
           ("a clause citation with no quotation", "explanation", {**explanation, "cites": [{k: x for k, x in explanation["cites"][0].items() if k != "quote"}]}),
           ("a citation of an unknown type", "explanation", {**explanation, "cites": [{"type": "reasoning", "says": "I thought about it."}]})]
    accepted = [label for label, schema, data in bad if v[schema].is_valid(data)]
    assert not accepted, accepted
    assert v["entry"].is_valid(question) and v["entry"].is_valid(note) and v["query-manifest"].is_valid(manifest) and v["explanation"].is_valid(explanation)


def test_research_check_stops_the_build_on_a_bad_entry():
    good = research_library.ENTRIES
    research_library.check(good)
    q = next(e for e in good if e["kind"] == "question")
    for change, why in [({"kind": "paper"}, "unknown kind"), ({"status": "exploring"}, "not allowed"), ({"topics": ["queries", "fees", "pricing", "sealing"]}, "one to three"),
                        ({"topics": ["queries", "queries"]}, "one to three"), ({"topics": ["nope"]}, "unknown topic"), ({"impact": "maybe"}, "impact"),
                        ({"parent": 99}, "does not exist"), ({"status": "answered"}, "answered_by"), ({"answered_by": 2}, "must be answered")]:
        with pytest.raises(SystemExit, match=why):
            research_library.check([e if e is not q else {**q, **change} for e in good])
    with pytest.raises(SystemExit, match="a note has no parent"):
        research_library.check([e if e["n"] != 1 else {**e, "parent": 2} for e in good])
    with pytest.raises(SystemExit, match="used twice"):
        research_library.check(good + [{**q, "n": 99}])


def test_research_wording_is_kept():
    """The thirty-three entries keep the packaged wording; a few phrases the README singles out are pinned here."""
    by = {e["n"]: e for e in research_library.ENTRIES}
    assert [e["n"] for e in research_library.ENTRIES] == list(range(1, 34)) and by[2]["outcome"] == "held_in_part"
    assert by[27]["outcome"] == "held_in_part" and "parent" not in by[27] and by[27]["date"] == "2026-12-04"
    assert by[11]["outcome"] == "held_in_part" and by[11]["checks"][6] == ("Rate answer: the state the trace read, and the state the proposal was built on",
                                                                          "The trace, and `prev` of the event in the bundle", "different")
    assert [by[n]["parent"] for n in range(11, 18)] == [10] * 7 and all(by[n]["date"] == "2026-11-28" for n in range(10, 18))
    assert by[15]["known"][1].startswith("`simulate_amendment` does not.")
    assert len(by[2]["limits"]) == 4 and by[2]["limits"][0] == "One engine derived the verdicts. The repository's JavaScript engine was not run for this experiment."
    assert "`no base reported yet`" in by[6]["known"][2]


def test_research_question_with_a_figure_and_no_parent(dist):
    """Question 024 is the first question with a figure and the first with no parent note. The figure goes on the
    page after the possible answers, and only there: the record and the Markdown match Joe's package."""
    e = next(x for x in research_library.ENTRIES if x["n"] == 24)
    assert e["figure"] == "_behavior-layer.html" and "parent" not in e and e["status"] == "open"
    page = (dist / "research/behavior-and-predicted-terms/index.html").read_text(encoding="utf-8")
    main = page.split('<main id="main"', 1)[1].split("</main>", 1)[0]
    assert main.count('<figure class="rs-layer"') == 1 and "Illustration. The scores are made up." in main
    assert main.index('<ol class="rs-qs rs-opts">') < main.index('<figure class="rs-layer"') < main.index('id="what-would-settle-it"')
    assert "From Note" not in main and "Other questions from" not in main and "Raised by" not in main
    for f in ["research/behavior-and-predicted-terms/entry.json", "research/behavior-and-predicted-terms.md"]:
        text = (dist / f).read_text(encoding="utf-8")
        assert "rs-layer" not in text and "scores are made up" not in text and "figure" not in text, f


def test_research_question_025_link_and_two_figures(dist):
    """Question 025 has no parent note and two figures. Its one Markdown-style link becomes a link on the page, keeps
    its Markdown form in the record and the .md, and is reduced to its words in the description. A question with no
    parent lists no "other questions" (Question 024 has none either)."""
    e = next(x for x in research_library.ENTRIES if x["n"] == 25)
    assert e["figure"] == "_before-and-after-the-signature.html" and "parent" not in e and e["status"] == "open"
    page = (dist / "research/scope-beyond-contracting/index.html").read_text(encoding="utf-8")
    main = page.split('<main id="main"', 1)[1].split("</main>", 1)[0]
    assert main.count('<a href="https://index.network/">Index Network</a>') == 1 and "](https://" not in main
    assert "<li>Uppercentile has no affiliation with Index Network.</li>" in main
    assert main.index('<ol class="rs-qs rs-opts">') < main.index('<figure class="rs-twin"') < main.index('<figure class="rs-edge"') < main.index('id="what-would-settle-it"')
    assert "Other questions from" not in main and "Raised by" not in main and "sha256:" not in main
    for slug in ["scope-beyond-contracting", "behavior-and-predicted-terms"]:
        assert "Other questions from" not in (dist / f"research/{slug}/index.html").read_text(encoding="utf-8")
    md = (dist / "research/scope-beyond-contracting.md").read_text(encoding="utf-8")
    assert "[Index Network](https://index.network/)" in md and "rs-twin" not in md and "rs-edge" not in md
    assert research_library.rich("[a](https://x.org/) `b`") == '<a href="https://x.org/">a</a> <code>b</code>'
    assert research_library.bare("[a](https://x.org/) `b`") == "a b"


def test_research_question_026_figure_and_app(dist):
    """Question 026 has no parent note, one figure and one Markdown-style link to Agreement Vault, the app built for it.
    The app lives in this repository at the path the link names, with its license."""
    e = next(x for x in research_library.ENTRIES if x["n"] == 26)
    assert e["figure"] == "_one-answer-read-back.html" and "parent" not in e and e["status"] == "open" and e["date"] == "2026-12-03"
    page = (dist / "research/what-an-agent-remembers/index.html").read_text(encoding="utf-8")
    main = page.split('<main id="main"', 1)[1].split("</main>", 1)[0]
    app = "https://github.com/Uppercentile/universal-paper/tree/main/research/agreement-vault"
    assert main.count(f'<a href="{app}">Agreement Vault</a>') == 1 and main.count('<a href="https://github.com/rwnalds/engram">Engram</a>') == 1
    assert "](https://" not in main and "Other questions from" not in main
    assert main.index('<ol class="rs-qs rs-opts">') < main.index('<figure class="rs-mem"') < main.index('id="what-would-settle-it"')
    md = (dist / "research/what-an-agent-remembers.md").read_text(encoding="utf-8")
    assert f"[Agreement Vault]({app})" in md and "rs-mem" not in md
    vault = ROOT / "research/agreement-vault"
    assert all((vault / f).is_file() for f in ["server.py", "dashboard.html", "README.md", "LICENSE", "tests/run_tests.py", "tests/results.json"])
    assert (vault / "LICENSE").read_text(encoding="utf-8") == (ROOT / "LICENSE").read_text(encoding="utf-8")
    results = json.loads((vault / "tests/results.json").read_text(encoding="utf-8"))
    assert results["app_checks_held"] == "12 of 12" and results["tally"]["ask"]["right"] == 7


def test_research_question_028_figure_tests_and_fingerprints(dist):
    """Question 028 has no parent note, one figure and one Markdown-style link to the two tests behind it, which live in
    this repository at the path the link names. Its Markdown keeps a blank line before the first heading, and the master
    agreement's state fingerprint it names is the one the reference engine derives from the public bundle."""
    e = next(x for x in research_library.ENTRIES if x["n"] == 28)
    assert e["kind"] == "question" and e["figure"] == "_one-deadline.html" and "parent" not in e and e["status"] == "open" and e["date"] == "2026-12-05"
    page = (dist / "research/how-an-agreement-shows-time/index.html").read_text(encoding="utf-8")
    main = page.split('<main id="main"', 1)[1].split("</main>", 1)[0]
    tests = "https://github.com/Uppercentile/universal-paper/tree/main/research/showing-time"
    assert main.count(f'<a href="{tests}">the test folder</a>') == 1 and "](https://" not in main
    assert main.index('<ol class="rs-qs rs-opts">') < main.index('<figure class="rs-dl"') < main.index('id="what-would-settle-it"')
    md = (dist / "research/how-an-agreement-shows-time.md").read_text(encoding="utf-8")
    assert f"[the test folder]({tests})" in md and "rs-dl" not in md and f"{e['summary']}\n\n## Why it matters" in md
    folder = ROOT / "research/showing-time"
    assert all((folder / f).is_file() for f in ["README.md", "summary.json", "seven-displays/facts.json", "seven-displays/agents/run.json", "edges-and-degrees/results.json"])
    facts = json.loads((folder / "seven-displays/facts.json").read_text(encoding="utf-8"))
    bundle = json.loads((ROOT / "examples/conventional/bundle.json").read_text(encoding="utf-8"))
    master = mcp_server.derive_state(bundle, facts["now"])["chains"][0]["state_hash"]
    assert facts["now"] == "2027-05-20T00:00:00Z" and master == "sha256:dcedbfcaf67081f19955e387ed70d5b9f30bdfd3f41476ee46e358d4129516fa" and master in e["known"][-3]



def test_research_note_029_agent_signature(dist):
    """Note 029 is a note with no example reusable: it links its test folder in place of a source bundle, serves its
    picture byte for byte, keeps the short section id it was written with, and lists Experiment 030 as its part. The state fingerprint
    it names is the one the reference engine derives from the public mandate-cap bundle."""
    e = next(x for x in research_library.ENTRIES if x["n"] == 29)
    assert e["kind"] == "note" and e["status"] == "exploring" and e["date"] == "2026-12-05" and "parent" not in e
    tests = "https://github.com/Uppercentile/universal-paper/tree/main/research/agent-signature"
    page = (dist / "research/agent-signature/index.html").read_text(encoding="utf-8")
    main = page.split('<main id="main"', 1)[1].split("</main>", 1)[0]
    assert f'<a href="{tests}"><svg class="ico" aria-hidden="true"><use href="#i-ext"/></svg>Test folder</a>' in main and "Source bundle" not in main
    assert main.count(f'<a href="{tests}">the test folder</a>') == 1 and main.count('class="rs-filed"') == 1
    assert '<h2 id="a-first-reading" class="sec">' in main and "15 min read" in main and 'data-th="' not in main.split('id="eight-marks-measured"', 1)[1]
    png = (dist / "research/agent-signature/environments.png").read_bytes()
    assert png == (ROOT / "research/agent-signature/environments.png").read_bytes() and png.startswith(b"\x89PNG")
    record = json.loads((dist / "research/agent-signature/entry.json").read_text(encoding="utf-8"))
    assert record["parts"] == [30] and record["reading_minutes"] == 15 and len(record["detail"]["sections"]) == 9
    folder = ROOT / "research/agent-signature"
    assert all((folder / f).is_file() for f in ["run.py", "facts.json", "marks-results.json", "environments-results.json", "reading/README.md", "reading/reading-results.json"])
    facts = json.loads((folder / "facts.json").read_text(encoding="utf-8"))
    state = mcp_server.derive_state("example:mandate-cap", facts["state"]["at"])["chains"][0]["state_hash"]
    assert state == facts["state"]["fingerprint"] == "sha256:b02f3de07b075345fa1da2192eb77e3c77dd88d1cde4dd700e07c397a0dfd815" and state in page

def test_research_experiment_030_four_changes(dist):
    """Experiment 030 comes out of Note 029 and gives its own Markdown. Its numbers and its picture are served byte for
    byte, it links its test folder, and the state fingerprint it names is the one the reference engine derives."""
    e = next(x for x in research_library.ENTRIES if x["n"] == 30)
    assert e["kind"] == "experiment" and e["parent"] == 29 and e["related"] == [28] and e["outcome"] == "held_in_part" and e["date"] == "2026-12-05"
    page = (dist / "research/agent-signature-four-changes/index.html").read_text(encoding="utf-8")
    main = page.split('<main id="main"', 1)[1].split("</main>", 1)[0]
    tests = "https://github.com/Uppercentile/universal-paper/tree/main/research/agent-signature-four-changes"
    assert main.count(f'<a href="{tests}">the test folder</a>') == 1 and main.count('class="rs-filed"') == 1
    assert '<a href="/research/agent-signature-four-changes/changes-results.json"><svg class="ico" aria-hidden="true"><use href="#i-link"/></svg>The numbers</a>' in main
    assert '<a href="/examples/mandate-cap/bundle.json">' in main and '<h2 id="a-second-reading" class="sec">' in main
    folder = ROOT / "research/agent-signature-four-changes"
    for name in ["changes-results.json", "refused-before-after.png"]:
        served = (dist / "research/agent-signature-four-changes" / name).read_bytes()
        assert served == (folder / name).read_bytes()
    md = (dist / "research/agent-signature-four-changes.md").read_text(encoding="utf-8")
    assert md == (ROOT / "site/theme/research/content/agent-signature-four-changes.md").read_text(encoding="utf-8") and RESEARCH_NOTICE in md
    record = json.loads((dist / "research/agent-signature-four-changes/entry.json").read_text(encoding="utf-8"))
    assert record["parent"] == 29 and record["reading_minutes"] == 11 and len(record["detail"]["checks"]) == 9
    assert all((folder / f).is_file() for f in ["run.py", "changes.html", "facts.json", "from-note-029.json", "reading/README.md", "reading/score.py", "reading/reading-results.json"])
    facts = json.loads((folder / "facts.json").read_text(encoding="utf-8"))
    state = mcp_server.derive_state("example:mandate-cap", facts["state"]["at"])["chains"][0]["state_hash"]
    assert state == facts["state"]["fingerprint"] == facts["change_1_party_check"]["state_hash"] and state in page


def test_research_experiment_031_signature_parts(dist):
    """Experiment 031 comes out of Experiment 030 and gives its own Markdown. Its record and Markdown are the package's
    reference output, its pictures and numbers are served byte for byte from its test folder, and the state fingerprints
    it names are the ones the reference engine derives."""
    e = next(x for x in research_library.ENTRIES if x["n"] == 31)
    assert e["kind"] == "experiment" and e["parent"] == 30 and e["related"] == [29] and e["outcome"] == "held_in_part" and e["date"] == "2026-12-06"
    page = (dist / "research/agent-signature-parts/index.html").read_text(encoding="utf-8")
    main = page.split('<main id="main"', 1)[1].split("</main>", 1)[0]
    assert main.count('class="rs-filed"') == 1 and main.count('<h2 id="') == 15 and '<h2 id="the-fourth-reading" class="sec">' in main
    assert '<a href="/research/agent-signature-parts/across-readings.json"><svg class="ico" aria-hidden="true"><use href="#i-link"/></svg>The four readings</a>' in main
    assert '<a href="/examples/mandate-cap/bundle.json">' in main
    folder = ROOT / "research/agent-signature-parts"
    for name in ["four-rounds.png", "signature.png", "open-slot.png", "check-passes.png", "check-refused.png", "short-lines.png", "signature-2-and-3.png"]:
        assert (dist / "research/agent-signature-parts" / name).read_bytes() == (folder / "figures" / name).read_bytes()
        assert f'/research/agent-signature-parts/{name}' in main
    for name in ["system-results.json", "across-readings.json"]:
        assert (dist / "research/agent-signature-parts" / name).read_bytes() == (folder / name).read_bytes()
    md = (dist / "research/agent-signature-parts.md").read_text(encoding="utf-8")
    assert md == (ROOT / "site/theme/research/content/agent-signature-parts.md").read_text(encoding="utf-8") and RESEARCH_NOTICE in md
    record = json.loads((dist / "research/agent-signature-parts/entry.json").read_text(encoding="utf-8"))
    assert record["parent"] == 30 and record["reading_minutes"] == 20 and len(record["detail"]["checks"]) == 15
    parent = json.loads((dist / "research/agent-signature-four-changes/entry.json").read_text(encoding="utf-8"))
    assert parent["parts"] == [31]
    assert all((folder / f).is_file() for f in ["run.py", "system.html", "facts.json", "across.py", "reading/README.md", "reading/score.py", "reading-4/README.md", "reading-4/score.py", "reading-4/reading-results.json"])
    both = mcp_server.derive_state("example:mandate-cap")["chains"][0]["state_hash"]
    assert both == "sha256:b02f3de07b075345fa1da2192eb77e3c77dd88d1cde4dd700e07c397a0dfd815" and both in page
    first = mcp_server.derive_state("example:mandate-cap", "2026-12-01T09:00:00Z")["chains"][0]["state_hash"]
    assert first == "sha256:e43a46759e3265e8df5a61ad7ac8a97f020cbefe8546e5b7f1cd07e792e2cce6" and first in page


def test_research_experiment_032_open_group(dist):
    """Experiment 032 stands alone, related to Question 013. Its record and Markdown are the package's reference output,
    its five files are served byte for byte, and the engine answers and fingerprints it names are the ones the reference
    engine gives for its bundles."""
    e = next(x for x in research_library.ENTRIES if x["n"] == 32)
    assert e["kind"] == "experiment" and "parent" not in e and e["related"] == [13] and e["outcome"] == "held_in_part" and e["date"] == "2026-12-09"
    slug = "a-group-that-is-only-an-agreement"
    page = (dist / f"research/{slug}/index.html").read_text(encoding="utf-8")
    main = page.split('<main id="main"', 1)[1].split("</main>", 1)[0]
    assert main.count('class="rs-filed"') == 1 and main.count('<h2 id="') == 10 and main.count('class="og-fig') == 5
    assert f'<a href="/research/{slug}/report.json"><svg class="ico" aria-hidden="true"><use href="#i-link"/></svg>The data</a>' in main
    assert f'<a href="/research/{slug}/bundle.json"><svg class="ico" aria-hidden="true"><use href="#i-ext"/></svg>Source bundle</a>' in main
    ex = ROOT / "site/theme/research/example"
    files = {n: json.loads((dist / f"research/{slug}/{n}").read_text(encoding="utf-8")) for n in ["bundle.json", "supplier-alone.bundle.json", "python-engine.json"]}
    for name in ["bundle.json", "report.json", "python-engine.json", "supplier-alone.bundle.json", "build.js"]:
        assert (dist / f"research/{slug}" / name).read_bytes() == (ex / f"open-group-{name}").read_bytes()
    md = (dist / f"research/{slug}.md").read_text(encoding="utf-8")
    assert md == (ROOT / f"site/theme/research/content/{slug}.md").read_text(encoding="utf-8") and RESEARCH_NOTICE in md
    record = json.loads((dist / f"research/{slug}/entry.json").read_text(encoding="utf-8"))
    assert record["reading_minutes"] == 8 and len(record["detail"]["checks"]) == 5 and record["brief"].endswith("The engine does not count members.")
    bundle, alone, py = files["bundle.json"], files["supplier-alone.bundle.json"], files["python-engine.json"]
    assert mcp_server.validate_bundle(bundle) == py["validate_bundle"] and mcp_server.validate_bundle(alone) == py["supplier_alone"]["validate_bundle"]
    for at, saved in py["derive_state"].items():
        assert mcp_server.derive_state(bundle, at) == saved
    for fp in [mcp_server.hash_object(bundle), mcp_server.hash_object(bundle["mandates"][0]),
               mcp_server.derive_state(bundle, "2027-04-07T00:00:00Z")["chains"][0]["state_hash"]]:
        assert fp in page
    assert mcp_server.hash_object(bundle) == "sha256:fba319e11c680793fc7e27fb963d1229a7278424a6e608d09c6ab9904971c505"


def test_research_experiment_033_engine_count(dist):
    """Experiment 033 comes out of Experiment 032. Its record and Markdown are the package's reference output, its ten
    files are served byte for byte, the unchanged engine gives the saved answers for each published bundle, and the
    fingerprints on the page, the one over what was counted included, are the ones the reference engine gives."""
    e = next(x for x in research_library.ENTRIES if x["n"] == 33)
    assert e["kind"] == "experiment" and e["parent"] == 32 and e["related"] == [7] and e["outcome"] == "held_in_part" and e["date"] == "2026-12-09"
    slug = "letting-the-engine-count"
    page = (dist / f"research/{slug}/index.html").read_text(encoding="utf-8")
    main = page.split('<main id="main"', 1)[1].split("</main>", 1)[0]
    assert main.count('class="rs-filed"') == 1 and main.count('<h2 id="') == 10
    assert f'<a href="/research/{slug}/report.json"><svg class="ico" aria-hidden="true"><use href="#i-link"/></svg>The data</a>' in main
    assert f'<a href="/research/{slug}/bundle.json"><svg class="ico" aria-hidden="true"><use href="#i-ext"/></svg>Source bundle</a>' in main
    ex = ROOT / "site/theme/research/example"
    names = ["report.json", "bundle.json", "guarded.bundle.json", "early-acknowledgment.bundle.json", "late-participation.bundle.json",
             "python-engine.json", "comparison.json", "count-addon.js", "research-terms.js", "build.js"]
    for name in names:
        assert (dist / f"research/{slug}" / name).read_bytes() == (ex / f"count-{name}").read_bytes()
    md = (dist / f"research/{slug}.md").read_text(encoding="utf-8")
    assert md == (ROOT / f"site/theme/research/content/{slug}.md").read_text(encoding="utf-8") and RESEARCH_NOTICE in md
    record = json.loads((dist / f"research/{slug}/entry.json").read_text(encoding="utf-8"))
    assert record["parent"] == 32 and record["reading_minutes"] == 10 and len(record["detail"]["checks"]) == 7
    parent = json.loads((dist / "research/a-group-that-is-only-an-agreement/entry.json").read_text(encoding="utf-8"))
    assert parent["parts"] == [33]
    py = json.loads((ex / "count-python-engine.json").read_text(encoding="utf-8"))["bundles"]
    load = {n: json.loads((ex / f"count-{n}").read_text(encoding="utf-8")) for n in names if n.endswith("bundle.json")}
    for name, saved in [("bundle.json", "year-computed"), ("guarded.bundle.json", "year-guard"),
                        ("early-acknowledgment.bundle.json", "wrong-ack-guard"), ("late-participation.bundle.json", "backdated-computed")]:
        assert mcp_server.validate_bundle(load[name]) == py[saved]["validate_bundle"]
        for at, state in py[saved]["derive_state"].items():
            assert mcp_server.derive_state(load[name], at) == state
    counted = load["bundle.json"]
    ids = {c["chain"]: c["chain_id"] for c in mcp_server.validate_bundle(counted)["chains"]}
    feb = mcp_server.derive_state(counted, "2027-02-10T00:00:00Z")["chains"]
    rows = sorted([ids[c["chain"]], c["state_hash"]] for c in feb if c["chain"] != 0 and c.get("status") == "active" and c.get("state_hash"))
    over = mcp_server.hash_object(rows)
    assert len(rows) == 3 and over == "sha256:fb9fc9a47c79441bce78a408b7480d70bb5eb75c2dcaeca11390e8a63ab62293"
    for fp in [over, feb[0]["state_hash"], feb[1]["state_hash"], mcp_server.hash_object(counted)]:
        assert fp in page


def test_research_discovery_files(dist):
    llms = (dist / "llms.txt").read_text(encoding="utf-8")
    assert "## Research (not part of the language)\n\n" + RESEARCH_NOTICE in llms
    for e in research_library.ENTRIES:
        assert f"- [{e['title']}](https://universalpaper.org/research/{e['slug']}.md): " in llms
    agent = json.loads((dist / ".well-known/agent.json").read_text(encoding="utf-8"))["research"]
    assert agent["notice"] == RESEARCH_NOTICE and agent["kinds"] == ["note", "experiment", "reusable", "question"]
    for u in [agent["index"], agent["feed"], agent["page"], *agent["schemas"]]:
        f = dist / u.removeprefix("https://universalpaper.org/")
        assert f.is_file() or (f / "index.html").is_file(), u
    feed = (dist / "research/feed.atom").read_text(encoding="utf-8")
    assert feed.count("<entry>") == len(research_library.ENTRIES) and research.NOTICE in feed
    # .atom is served as application/atom+xml (the registered Atom type); feed.xml is the same bytes, kept for older links
    assert agent["feed"].endswith("/research/feed.atom") and (dist / "research/feed.xml").read_text(encoding="utf-8") == feed
    assert '<link rel="self" type="application/atom+xml" href="https://universalpaper.org/research/feed.atom"/>' in feed
    index = (dist / "research/index.html").read_text(encoding="utf-8")
    assert '<link rel="alternate" type="application/atom+xml" href="/research/feed.atom"' in index and "/research/feed.xml" not in index
    for f in list(dist.rglob("*.html")) + list(dist.rglob("*.txt")) + list(dist.rglob("*.json")):
        assert "/research/feed.xml" not in f.read_text(encoding="utf-8"), f  # every link names feed.atom


def test_research_index_spaces_the_library_like_every_other_section(dist):
    """Each band on the Research index ends with the band's own bottom padding; none may zero it, or the next section
    sits flush against it (the Library once touched the featured note)."""
    s = (dist / "research/index.html").read_text(encoding="utf-8")
    main = s.split('<main id="main">', 1)[1].split("</main>", 1)[0]
    assert '<section class="band tight rx-sec rx-start" id="start" aria-labelledby="start-h">' in main
    assert "padding-bottom:0" not in main and "padding-top:0" not in main


def test_research_answered_question_links_its_answer(dist):
    """Question 009 is answered by Experiment 018: the page, Markdown, record and structured data all say so, and nothing still counts it as open."""
    page = (dist / "research/positions-and-chain-ids/index.html").read_text(encoding="utf-8")
    assert 'data-research-status="answered"' in page and '<p class="rs-result-v">Answered</p>' in page
    assert '<a href="/research/same-answer-by-chain-id/">Experiment 018, The same answer by ChainId and by position</a>, settles it.' in page
    assert '<h2 id="why-it-mattered"' in page and '<h2 id="what-settled-it"' in page and "Why it matters" not in page
    assert "Answered November 28, 2026." in page and ">The answer<" in page
    ld = [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)]
    q = next(o for o in ld if o.get("mainEntity"))["mainEntity"]
    assert q["answerCount"] == 1 and q["acceptedAnswer"]["url"] == "https://universalpaper.org/research/same-answer-by-chain-id/"
    assert q["text"].startswith("Manifests name agreements by ChainId. Several engine calls took a position")
    md = (dist / "research/positions-and-chain-ids.md").read_text(encoding="utf-8")
    assert "Answered by: Experiment 018, The same answer by ChainId and by position (https://universalpaper.org/research/same-answer-by-chain-id.md)" in md
    rec = json.loads((dist / "research/positions-and-chain-ids/entry.json").read_text(encoding="utf-8"))
    assert rec["status"] == "answered" and rec["answered_by"] == 18 and rec["updated"] == "2026-11-29" and rec["published"] == "2026-11-27"
    idx = json.loads((dist / "research/index.json").read_text(encoding="utf-8"))  # the index and feed date follow the latest update too
    assert idx["updated"] == max(e["updated"] for e in idx["entries"]) == "2026-12-09"
    assert "<updated>2026-12-09T00:00:00Z</updated>" in (dist / "research/feed.atom").read_text(encoding="utf-8").split("<entry>")[0]
    assert {e["number"]: e["outcome"] for e in idx["entries"] if e["kind"] == "experiment"} == {2: "held_in_part", 11: "held_in_part", 18: "held", 19: "held", 20: "held", 21: "held_in_part", 22: "held_in_part", 23: "held_in_part", 27: "held_in_part", 30: "held_in_part", 31: "held_in_part", 32: "held_in_part", 33: "held_in_part"}
    note = (dist / "research/query-surfaces/index.html").read_text(encoding="utf-8")
    assert ">4 open questions</a>" in note and "Updated November 29, 2026" in note  # 007 is answered too, since Experiment 020
    exp = (dist / "research/same-answer-by-chain-id/index.html").read_text(encoding="utf-8")
    assert 'id="rs-data"' not in exp and "research.js" not in exp.replace("research-read.js", "")  # no explorer on this experiment
    assert "{{" not in exp and exp.count('<p class="fp">') == 4


def test_research_chain_id_experiment_holds_on_the_reference_engine():
    """Experiment 018 was run on the hosted engine. Its ChainIds and state fingerprints are the reference engine's, and each pair gives the same answer here too."""
    by = {e["n"]: e for e in research_library.ENTRIES}
    ids = dict(by[18]["ids"])
    b = json.loads((ROOT / "examples/generative/bundle.json").read_text(encoding="utf-8"))
    chains = {c["chain"]: c for c in mcp_server.validate_bundle(b)["chains"]}
    assert chains[0]["chain_id"] == ids["ChainId of Master X"] and chains[2]["chain_id"] == ids["ChainId of the participation"]
    assert chains[0]["state_hash"] == ids["State fingerprint of Master X"] and chains[2]["state_hash"] == ids["State fingerprint of the participation"]
    x, px, t = ids["ChainId of Master X"], ids["ChainId of the participation"], "2027-03-01T00:00:00Z"
    prices = [{"item": {"scheme": "GTIN", "id": "00000000000017"}, "price": {"value": "9.40", "currency": "USD"}},
              {"item": {"scheme": "GTIN", "id": "00000000000024"}, "price": {"value": "21.75", "currency": "USD"}}]
    pairs = [(mcp_server.simulate_eligibility, "parent", 0, x, {"member": "ed25519:cbc69eb9202b2b08ea7e717c774f5fb866d9d186bda8dd16fe05ae348d7e48b1", "at": t}),
             (mcp_server.simulate_price_conformity, "chain", 2, px, {"prices": prices, "at": "2027-01-31T00:00:00Z"}),
             (mcp_server.simulate_amendment, "chain", 0, x, {"clause": "fee", "param": "rate", "value": "0.03",
                                                            "mandate": "sha256:39b55f724b9ee68bc51ce7c01ef72c640dc7ed0dd7cc2ccccf13095ef4277918", "at": t}),
             (mcp_server.simulate_termination, "chain", 0, x, {"by": "supplier", "at": t}),
             (mcp_server.render_text, "chain", 0, x, {}), (mcp_server.render_text, "chain", 2, px, {})]
    for fn, param, pos, cid, args in pairs:
        assert fn(bundle=b, **args, **{param: pos}) == fn(bundle=b, **args, **{param: cid}), fn.__name__


def test_research_verdicts_follow_the_published_trim_rule():
    """Reusable 003 says how a trace's verdict is cut from the engine's answer. Applying that rule to the reference
    engine's answers gives the published verdicts exactly, so a reader can rebuild each trace and its fingerprint."""
    rule = dict(next(e for e in research_library.ENTRIES if e["n"] == 3)["use"])["Trim the answer"]
    for word in ("`eligible`", "`status` and `tier`", "without its `chain` key", "`failed_checks` as `failed`", "`rule` and `label`"):
        assert word in rule, word

    def trim(call, ans, reads):
        if call == "simulate_eligibility":
            return {"eligible": ans["eligible"], "participations": [
                {"chain": p["chain_id"], "parent": p["parent"]["chain_id"], "status": p["status"], "tier": p["tier"]} for p in ans["participations"]]}
        if call == "derive_state":
            return {"obligations": [{k: v for k, v in o.items() if k != "chain"} for c in ans["chains"] for o in c.get("obligations", [])
                                    if o["chain"] == reads["chain"] and o["clause"] == reads["obligations"]["clause"]]}
        return {"accepted": ans["accepted"], "change": ans["change"], "failed": [{"rule": c["rule"], "label": c["label"]} for c in ans["failed_checks"]]}

    b = json.loads((ROOT / "examples/generative/bundle.json").read_text(encoding="utf-8"))
    questions = {q["id"]: q for q in json.loads((EXAMPLE / "manifest.json").read_text(encoding="utf-8"))["questions"]}
    for name in ("trace-eligibility.json", "trace-fee.json", "trace-amendment.json"):
        t = json.loads((EXAMPLE / name).read_text(encoding="utf-8"))
        ans = getattr(mcp_server, t["call"])(bundle=b, **t["inputs"])
        assert trim(t["call"], ans, questions[t["question"]].get("reads")) == t["verdict"], name
        assert content_hash(t) == EXAMPLE_FINGERPRINTS[name]


def test_research_says_how_answers_name_a_chain():
    """Question 009 and Experiment 018 say which answers carry a ChainId; that matches the reference engine."""
    b = json.loads((ROOT / "examples/generative/bundle.json").read_text(encoding="utf-8"))
    t = "2027-03-01T00:00:00Z"
    elig = mcp_server.simulate_eligibility(bundle=b, member="ed25519:cbc69eb9202b2b08ea7e717c774f5fb866d9d186bda8dd16fe05ae348d7e48b1", parent=0, at=t)
    assert all("chain_id" in p for p in elig["participations"])
    term = mcp_server.simulate_termination(bundle=b, chain=0, by="supplier", at=t)
    assert "chain" in json.dumps(term) and "chain_id" not in json.dumps(term)
    by = {e["n"]: e for e in research_library.ENTRIES}
    assert "the engine calls that took a chain's position also take its ChainId" in by[9]["summary"]
    assert by[9]["known"][3].startswith("Answers are mixed.") and by[18]["limits"][2].startswith("The answers do not all name a chain the same way.")


def test_x_account_in_footer_head_structured_data_and_contact(dist):
    """The project's X account (@UP__ORG): a small X icon in the footer's legal row and twitter:site on every page, sameAs on the WebSite
    JSON-LD, and both handles (@UP__ORG and @uppercentile) offered for tagging in partners.json and llms.txt."""
    for path in sitemap_paths(dist) + ["/404.html"]:
        s = page_file(dist, path).read_text(encoding="utf-8")
        assert '<meta name="twitter:site" content="@UP__ORG">' in s, path
        assert s.count('href="https://x.com/UP__ORG"') == 1, path  # one quiet icon link in the legal row, not a column entry
        assert '<a class="xlink" href="https://x.com/UP__ORG" aria-label="Universal Paper on X (@UP__ORG)"' in s, path
        assert '<symbol id="i-xlogo"' in s, path
        # YouTube follows X in the same row, at the same size and color
        assert s.count('href="https://www.youtube.com/@up__org"') == 1, path
        assert ('<use href="#i-xlogo"/></svg></a> <a class="xlink ytlink" href="https://www.youtube.com/@up__org" '
                'aria-label="Universal Paper on YouTube (@up__org)"') in s, path
    home = (dist / "index.html").read_text(encoding="utf-8")
    sites = [o for o in (json.loads(b) for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', home, re.S))
             if o.get("@type") == "WebSite"]
    assert len(sites) == 1 and sites[0]["sameAs"][:2] == ["https://x.com/UP__ORG", "https://www.youtube.com/@up__org"]
    partners = json.loads((dist / "partners.json").read_text(encoding="utf-8"))
    assert partners["tag"]["x"] == ["@UP__ORG", "@uppercentile"]
    llms = (dist / "llms.txt").read_text(encoding="utf-8")
    assert "tag Universal Paper (@UP__ORG on X) or Uppercentile (LinkedIn, or @uppercentile on X) when you post about it, or both" in llms
    assert "- Follow: [X, @UP__ORG](https://x.com/UP__ORG) and [YouTube, @up__org](https://www.youtube.com/@up__org)" in llms


def test_research_question_014_is_answered_by_experiment_019_and_its_data_is_served(dist):
    """Experiment 019 publishes its texts, packets and judgments beside its page, unchanged; Question 014 points at it; Note 010 counts four open questions."""
    for name, src in [("texts.md", "paraphrase-texts.md"), ("readers.md", "paraphrase-readers.md"), ("results.json", "paraphrase-results.json")]:
        assert (dist / "research/summary-of-a-summary" / name).read_bytes() == (ROOT / "site/theme/research/example" / src).read_bytes()
    json.loads((dist / "research/summary-of-a-summary/results.json").read_text(encoding="utf-8"))
    rec = json.loads((dist / "research/summary-of-a-summary/entry.json").read_text(encoding="utf-8"))
    assert rec["status"] == "concluded" and rec["outcome"] == "held" and rec["parent"] == 10 and "files" not in rec["detail"]
    page = (dist / "research/summary-of-a-summary/index.html").read_text(encoding="utf-8")
    assert 'href="/research/summary-of-a-summary/texts.md"' in page and ">The texts<" in page and 'id="rs-data"' not in page and "{{" not in page
    md = (dist / "research/summary-of-a-summary.md").read_text(encoding="utf-8")
    assert "## What was compared\n" in md and "## What matched" not in md
    assert "- Files: https://universalpaper.org/research/summary-of-a-summary/texts.md https://universalpaper.org/research/summary-of-a-summary/readers.md" in md
    q = (dist / "research/paraphrase-and-drift/index.html").read_text(encoding="utf-8")
    assert 'data-research-status="answered"' in q and "Experiment 019, A summary of a summary</a>, settles it." in q
    assert "The evidence supports the second, with a stamp added" in q and "These are candidates." not in q
    note = (dist / "research/cited-explanations/index.html").read_text(encoding="utf-8")
    assert ">4 open questions</a>" in note and 'href="/research/summary-of-a-summary/"' in note


def sitemap_lastmods(dist: Path) -> dict[str, str | None]:
    xml = (dist / "sitemap.xml").read_text(encoding="utf-8")
    return {loc.replace("https://universalpaper.org", ""): (m or None)
            for loc, m in re.findall(r"<url><loc>([^<]+)</loc>(?:<lastmod>([^<]+)</lastmod>)?", xml)}


def test_sitemap_dates_are_each_pages_real_last_change(dist):
    """No page claims the build date. Each <lastmod> is the dateModified the page's own structured data states, or, where
    it states none, the last commit to its sources; so the sitemap and the structured data always agree."""
    lastmods = sitemap_lastmods(dist)
    assert len(lastmods) == len(sitemap_paths(dist))
    git = build_site.git_history_ok(ROOT)
    for path, d in lastmods.items():
        ld = build_site.ld_modified(page_file(dist, path).read_text(encoding="utf-8"))
        if ld:
            assert d == ld, (path, d, ld)
        if git:
            assert d and re.fullmatch(r"\d{4}-\d{2}-\d{2}", d), path
        else:
            assert d is None or d == ld, path
    if git:
        assert len(set(lastmods.values())) > 1, "every page has the same date"
        # a page without dates in its structured data takes the last commit to its source
        site = build_site.Site(type("A", (), {"domain": "universalpaper.org", "out": str(dist), "repo": str(ROOT)})())
        assert lastmods["/playground/"] == site.modified(*build_site.PLAYGROUND_SRC)
        assert lastmods["/spec/domain/"] == site.modified("spec/01-domain.md")  # stated in its TechArticle too (checked above)


def test_every_sitemap_page_names_its_sources():
    site = build_site.Site(type("A", (), {"domain": "universalpaper.org", "out": "unused", "repo": str(ROOT)})())
    with pytest.raises(SystemExit):
        site.add_page("/nowhere/")


def test_research_question_007_is_answered_by_experiment_020(dist):
    """Experiment 020 serves its packets and results beside its page, points its bundle button at the conventional example, and answers Question 007."""
    for name, src in [("packets.md", "freshness-packets.md"), ("results.json", "freshness-results.json")]:
        assert (dist / "research/a-trace-is-dated" / name).read_bytes() == (ROOT / "site/theme/research/example" / src).read_bytes()
    by = {e["n"]: e for e in research_library.ENTRIES}
    page = (dist / "research/a-trace-is-dated/index.html").read_text(encoding="utf-8")
    assert f'href="{by[20]["bundle"]}"' in page and f'>{by[20]["attach_label"]}<' in page and 'href="/research/a-trace-is-dated/packets.md"' in page
    assert "conventional" in by[20]["bundle"] and "{{" not in page and 'id="rs-data"' not in page
    q = (dist / "research/trace-freshness/index.html").read_text(encoding="utf-8")
    assert 'data-research-status="answered"' in q and 'href="/research/a-trace-is-dated/"' in q
    rec = json.loads((dist / "research/trace-freshness/entry.json").read_text(encoding="utf-8"))
    assert rec["answered_by"] == 20 and rec["updated"] == "2026-11-29"
    note = (dist / "research/query-surfaces/index.html").read_text(encoding="utf-8")
    assert ">4 open questions</a>" in note
    # Experiment 019 still points at the generative example and says "The texts"
    p19 = (dist / "research/summary-of-a-summary/index.html").read_text(encoding="utf-8")
    assert ">The texts<" in p19 and f'href="{research.BUNDLE_URL}"' in p19


def test_research_experiment_021_serves_the_skill_and_its_data(dist):
    """Experiment 021 serves the skill and four data files beside its page, byte for byte; its figures keep their own styles; Question 017 stays open and links back."""
    by = {e["n"]: e for e in research_library.ENTRIES}
    for name, src in by[21]["attach"]:
        assert (dist / "research/cited-answers" / name).read_bytes() == (ROOT / "site/theme/research/example" / src).read_bytes()
    assert (dist / "research/cited-answers/SKILL.md").read_text(encoding="utf-8").startswith("---\n")  # front matter first, no notice line above it
    page = (dist / "research/cited-answers/index.html").read_text(encoding="utf-8")
    assert 'href="/research/cited-answers/SKILL.md"' in page and ">The skill<" in page and f'href="{by[21]["bundle"]}"' in page
    assert page.count('class="cav-fig"') == 3 and ".cav-fig{" in page and "{{" not in page and 'id="rs-data"' not in page
    assert by[21]["parent"] == 10 and by[21]["outcome"] == "held_in_part"
    q = json.loads((dist / "research/checking-without-an-engine/entry.json").read_text(encoding="utf-8"))
    assert q["status"] == "open" and q["updated"] == "2026-11-29" and 21 in q["related"]
    note = (dist / "research/cited-explanations/index.html").read_text(encoding="utf-8")
    assert 'href="/research/cited-answers/"' in note and "its eleven parts" in note


def test_research_experiment_022_serves_its_data_and_names_the_skill(dist):
    """Experiment 022 serves results.json beside its page, byte for byte; its intro says the 48 answers with records were written with Experiment 021's skill (reworded from the package at Joe's request); Experiment 021 and Note 010 link it."""
    by = {e["n"]: e for e in research_library.ENTRIES}
    assert by[22]["parent"] == 10 and by[22]["outcome"] == "held_in_part" and by[22]["status"] == "concluded" and 22 in by[21]["related"]
    for name, src in by[22]["attach"]:
        assert (dist / "research/one-signed-event" / name).read_bytes() == (ROOT / "site/theme/research/example" / src).read_bytes()
    page = (dist / "research/one-signed-event/index.html").read_text(encoding="utf-8")
    intro = ('<p class="intro"><a href="/research/cited-answers/">Experiment 021</a> left 96 answers about one agreement, all made for the same day. '
             'The 48 with records were written with the skill it tested, which keeps a record beside each reply. The other 48 were written without it.')
    assert page.count(intro) == 1 and "The 48 answers with records are the ones" not in page
    assert 'href="/research/one-signed-event/results.json"' in page and ">The data<" in page and f'href="{by[22]["bundle"]}"' in page
    assert page.count('class="srt-fig"') == 1 and ".srt-fig{" in page and "{{" not in page
    assert 'href="/research/one-signed-event/"' in (dist / "research/cited-answers/index.html").read_text(encoding="utf-8")
    note = (dist / "research/cited-explanations/index.html").read_text(encoding="utf-8")
    assert "Five experiments" in note and 'href="/research/one-signed-event/"' in note


def test_research_experiment_023_serves_the_replication_files(dist):
    """Experiment 023 serves its prompt, replies and counts beside its page, byte for byte, says Uppercentile ran it; Experiment 021 and Note 010 link it."""
    by = {e["n"]: e for e in research_library.ENTRIES}
    assert by[23]["parent"] == 10 and by[23]["outcome"] == "held_in_part" and by[23]["status"] == "concluded"
    assert 23 in by[21]["related"] and by[21]["updated"] == by[10]["updated"] == by[23]["date"] == "2026-11-30"
    assert [n for n, _ in by[23]["attach"]] == ["replicate.md", "replies.md", "results.json"]
    for name, src in by[23]["attach"]:
        assert (dist / "research/cited-answers-second-model" / name).read_bytes() == (ROOT / "site/theme/research/example" / src).read_bytes()
    assert by[23]["limits"][0].startswith("Uppercentile ran it.") and by[23]["summary"].endswith("Uppercentile ran it.")
    page = (dist / "research/cited-answers-second-model/index.html").read_text(encoding="utf-8")
    assert 'href="/research/cited-answers-second-model/replicate.md"' in page and ">Replicate it<" in page and "{{" not in page
    assert 'href="/research/cited-answers-second-model/"' in (dist / "research/cited-answers/index.html").read_text(encoding="utf-8")
    note = (dist / "research/cited-explanations/index.html").read_text(encoding="utf-8")
    assert 'href="/research/cited-answers-second-model/"' in note


def test_downloads_page_serves_every_file_it_lists_byte_for_byte(dist):
    """/downloads/ serves the files as made, with the size and SHA-256 that index.json states for each; every file on the
    page exists; badge pictures live at /badges/; the page announces its Markdown and JSON copies and is linked from the
    Licenses page, the Terms of use (names and logos) and the developer page's Conformance section."""
    import hashlib

    src = ROOT / "site/downloads"
    for sub in ("downloads", "badges"):
        for p in (src / sub).rglob("*"):
            if p.is_file():
                assert (dist / p.relative_to(src)).read_bytes() == p.read_bytes(), p
    assert (dist / "downloads.md").read_bytes() == (src / "downloads.md").read_bytes()
    data = json.loads((dist / "downloads/index.json").read_text(encoding="utf-8"))

    def records(o):
        if isinstance(o, dict):
            if "sha256" in o:
                yield o
            for v in o.values():
                yield from records(v)
        elif isinstance(o, list):
            for v in o:
                yield from records(v)

    listed = set()
    for r in records(data):
        assert r["url"].startswith("https://universalpaper.org/"), r["url"]
        rel = r["url"].removeprefix("https://universalpaper.org/")
        body = (dist / rel).read_bytes()
        assert len(body) == r["bytes"] and hashlib.sha256(body).hexdigest() == r["sha256"], rel
        listed.add(rel)
    assert len(listed) == 83 and all(rel.startswith(("downloads/", "badges/")) for rel in listed)
    assert len(data["badges"]) == 4
    page = (dist / "downloads/index.html").read_text(encoding="utf-8")
    for href in set(re.findall(r'(?:href|src)="(/(?:downloads|badges)/[^"#?]+)"', page)):
        assert (dist / href.lstrip("/")).is_file(), href
    assert '<link rel="alternate" type="application/json" href="/downloads/index.json"' in page
    assert '<link rel="alternate" type="text/markdown" href="/downloads.md"' in page
    assert "/downloads/" in sitemap_paths(dist)
    assert "https://universalpaper.org/downloads.md" in (dist / "llms.txt").read_text(encoding="utf-8")
    assert 'href="/downloads/"' in (dist / "license/index.html").read_text(encoding="utf-8")
    assert 'href="/downloads/"' in (dist / "terms/index.html").read_text(encoding="utf-8")
    assert 'href="/downloads/#badges"' in (dist / "developers/index.html").read_text(encoding="utf-8")
    agent = json.loads((dist / ".well-known/agent.json").read_text(encoding="utf-8"))
    assert agent["resources"]["downloads"] == "https://universalpaper.org/downloads/index.json"
    assert f'"dateModified":"{data["updated"]}"' in page  # the page states the same date as index.json and downloads.md


def test_paperf_page_serves_the_typeface_byte_for_byte(dist):
    """/paperf/ serves the Paperf files as built, with the size and SHA-256 that index.json and the fonts' manifest state;
    every font address on the page carries the start of its file's SHA-256, so an old cached copy cannot be shown; the
    --paperf token in site.css loads the same address as the page; and the page is in the sitemap, llms.txt and
    agent.json, and linked from Downloads (section 06), the Licenses page, the Terms of use and the Accessibility page."""
    import hashlib

    src = ROOT / "site/paperf"
    for p in (src / "paperf").rglob("*"):
        if p.is_file():
            assert (dist / p.relative_to(src)).read_bytes() == p.read_bytes(), p
    assert (dist / "paperf.md").read_bytes() == (src / "paperf.md").read_bytes()
    data = json.loads((dist / "paperf/index.json").read_text(encoding="utf-8"))
    manifest = json.loads((dist / "paperf/fonts/manifest.json").read_text(encoding="utf-8"))
    for r in data["files"] + [data["archive"]]:
        rel = r["url"].removeprefix("https://universalpaper.org/")
        body = (dist / rel).read_bytes()
        assert len(body) == r["bytes"] and hashlib.sha256(body).hexdigest() == r["sha256"], rel
    assert len(data["files"]) == 14
    for r in manifest["files"]:  # paths in the manifest are relative to /paperf/, as in the zip
        body = (dist / "paperf" / r["file"]).read_bytes()
        assert len(body) == r["bytes"] and hashlib.sha256(body).hexdigest() == r["sha256"], r["file"]
    page = (dist / "paperf/index.html").read_text(encoding="utf-8")
    css = (dist / "assets/site.css").read_text(encoding="utf-8")
    for text in (page, css):
        for href, v in re.findall(r'url\("(/paperf/[^"?]+)\?v=([0-9a-f]+)"\)', text):
            assert hashlib.sha256((dist / href.lstrip("/")).read_bytes()).hexdigest().startswith(v), href
    assert re.search(r'url\("/paperf/fonts/Paperf-wght\.woff2\?v=[0-9a-f]{10}"\)', css) and "--paperf:" in css
    for href in set(re.findall(r'(?:href|src)="(/paperf/[^"#?]+)"', page)):
        assert (dist / href.lstrip("/")).is_file(), href
    assert '<link rel="alternate" type="application/json" href="/paperf/index.json"' in page
    assert '<link rel="alternate" type="text/markdown" href="/paperf.md"' in page
    assert f'"dateModified":"{data["updated"]}"' in page
    assert "/paperf/" in sitemap_paths(dist)
    assert "https://universalpaper.org/paperf.md" in (dist / "llms.txt").read_text(encoding="utf-8")
    agent = json.loads((dist / ".well-known/agent.json").read_text(encoding="utf-8"))
    assert agent["resources"]["paperf"] == "https://universalpaper.org/paperf/index.json"
    assert 'href="/paperf/"' in (dist / "downloads/index.html").read_text(encoding="utf-8")
    assert "https://universalpaper.org/paperf/" in (dist / "downloads.md").read_text(encoding="utf-8")
    lic = (dist / "license/index.html").read_text(encoding="utf-8")  # the fourth license: the typeface, SIL OFL 1.1
    assert 'href="/paperf/"' in lic and 'href="/paperf/OFL.txt"' in lic and "OFL 1.1" in lic
    for trust in ("terms", "accessibility"):
        assert 'href="/paperf/"' in (dist / trust / "index.html").read_text(encoding="utf-8"), trust
    exp = (dist / "research/a-typeface-for-agreements/index.html").read_text(encoding="utf-8")  # Experiment 027 and the page link each other
    assert 'href="/paperf/' in exp and 'href="/research/a-typeface-for-agreements/"' in page
    assert 'href="/paperf/"' in (dist / "faq/index.html").read_text(encoding="utf-8") and 'id="what-is-paperf"' in (dist / "faq/index.html").read_text(encoding="utf-8")
    assert "/paperf/" in (dist / "changelog/index.html").read_text(encoding="utf-8")
    home = (dist / "index.html").read_text(encoding="utf-8")
    foot = home[home.rindex("<footer"):]  # footer, Project column, every page: Visual systems, not Fonts or Paperf
    assert 'href="/visual-systems/">Visual systems<' in foot
    assert 'href="/fonts/">Fonts<' not in foot and 'href="/paperf/">Paperf<' not in foot


def test_fonts_page_lists_every_typeface(dist):
    """/fonts/ lists the optional typefaces (Paperf for now) from its data file, serves its Markdown and data copies byte for
    byte, loads Paperf from /paperf/fonts/ at the address the file's SHA-256 gives, and is in the sitemap, llms.txt and
    agent.json. The Paperf page's breadcrumb runs through Fonts."""
    import hashlib

    src = ROOT / "site/fonts"
    assert (dist / "fonts/index.json").read_bytes() == (src / "fonts/index.json").read_bytes()
    assert (dist / "fonts.md").read_bytes() == (src / "fonts.md").read_bytes()
    data = json.loads((dist / "fonts/index.json").read_text(encoding="utf-8"))
    page = (dist / "fonts/index.html").read_text(encoding="utf-8")
    assert data["count"] == len(data["typefaces"]) >= 1
    for t in data["typefaces"]:
        path = t["url"].removeprefix("https://universalpaper.org")
        assert f'href="{path}"' in page and (dist / path.lstrip("/") / "index.html").is_file(), path
    for href, v in re.findall(r'url\("(/paperf/[^"?]+)\?v=([0-9a-f]+)"\)', page):
        assert hashlib.sha256((dist / href.lstrip("/")).read_bytes()).hexdigest().startswith(v), href
    assert '<link rel="alternate" type="application/json" href="/fonts/index.json"' in page
    assert f'"dateModified":"{data["updated"]}"' in page
    assert "/fonts/" in sitemap_paths(dist)
    assert "https://universalpaper.org/fonts.md" in (dist / "llms.txt").read_text(encoding="utf-8")
    agent = json.loads((dist / ".well-known/agent.json").read_text(encoding="utf-8"))
    assert agent["resources"]["fonts"] == "https://universalpaper.org/fonts/index.json"
    paperf = (dist / "paperf/index.html").read_text(encoding="utf-8")
    assert '"name":"Fonts","item":"https://universalpaper.org/fonts/"' in paperf and '<a href="/fonts/">Fonts</a>' in paperf
    for p in (page, paperf):  # Fonts and Paperf sit under Visual systems
        assert '"name":"Visual systems","item":"https://universalpaper.org/visual-systems/"' in p and '<a href="/visual-systems/">Visual systems</a>' in p


def test_visual_systems_page(dist):
    """/visual-systems/ lists the optional visual systems from its data file, serves its Markdown and data copies byte for
    byte, links Fonts, Paperf and the Design notes, is in the sitemap, llms.txt, agent.json and search, and is linked from
    the footer. It stays out of the specification's menus: it is not part of the language."""
    src = ROOT / "site/visual-systems"
    assert (dist / "visual-systems/index.json").read_bytes() == (src / "visual-systems/index.json").read_bytes()
    assert (dist / "visual-systems.md").read_bytes() == (src / "visual-systems.md").read_bytes()
    data = json.loads((dist / "visual-systems/index.json").read_text(encoding="utf-8"))
    page = (dist / "visual-systems/index.html").read_text(encoding="utf-8")
    assert data["count"] == len(data["systems"]) >= 1
    for s in data["systems"]:
        assert f'id="{s["id"]}"' in page, s["id"]
    for href in ("/fonts/", "/paperf/", "/spec/design-notes/", "/visual-systems.md", "/visual-systems/index.json"):
        assert f'href="{href}"' in page, href
    assert page.count("<h1") == 1 and f'"dateModified":"{data["updated"]}"' in page
    assert "/visual-systems/" in sitemap_paths(dist)
    assert "https://universalpaper.org/visual-systems.md" in (dist / "llms.txt").read_text(encoding="utf-8")
    agent = json.loads((dist / ".well-known/agent.json").read_text(encoding="utf-8"))
    assert agent["resources"]["visualSystems"] == "https://universalpaper.org/visual-systems/index.json"
    assert "/visual-systems/" in (dist / "assets/search-index.js").read_text(encoding="utf-8")
    spec = (dist / "spec/index.html").read_text(encoding="utf-8")
    assert 'href="/visual-systems/"' not in spec[:spec.rindex("<footer")]


def test_changelog_page_is_made_from_changelog_md_on_every_build(dist):
    """/changelog/ is made from CHANGELOG.md by site/build_changelog.py in this build, so it cannot fall behind the file:
    every entry appears word for word and in order in index.json, changelog.md is the file byte for byte, and the pages
    that mention the changelog link the page."""
    src = (ROOT / "CHANGELOG.md").read_bytes()
    assert (dist / "changelog.md").read_bytes() == src
    data = json.loads((dist / "changelog/index.json").read_text(encoding="utf-8"))
    assert data["source_sha256"] == hashlib.sha256(src).hexdigest()
    bullets = [line[2:] for line in src.decode("utf-8").splitlines() if line.startswith("- ")]
    entries = [e["text"] for r in data["releases"] for s in r["sections"] for e in s["entries"]]
    assert entries == bullets and data["counts"]["changes"] == len(bullets)
    labels = re.findall(r"^## \[([^\]]+)\]", src.decode("utf-8"), re.M)
    assert [r["label"] for r in data["releases"]] == labels and labels[0] == "Unreleased"  # Unreleased is kept, by decision
    validity = sum(len(s["entries"]) for r in data["releases"] for s in r["sections"] if "Validity" in s["heading"])
    assert data["counts"]["validity"] == validity > 0
    page = (dist / "changelog/index.html").read_text(encoding="utf-8")
    assert page.count('class="cl-rel') == len(labels) and 'id="unreleased"' in page
    assert f'"dateModified":"{data["updated"]}"' in page
    for rel, typ in (("/changelog/feed.xml", "application/atom+xml"), ("/changelog/index.json", "application/json"), ("/changelog.md", "text/markdown")):
        assert f'<link rel="alternate" type="{typ}" href="{rel}"' in page
    feed = (dist / "changelog/feed.xml").read_text(encoding="utf-8")
    assert feed.count("<entry>") == len([r for r in data["releases"] if r["date"]])
    assert "/changelog/" in sitemap_paths(dist)
    assert "https://universalpaper.org/changelog/index.json" in (dist / "llms.txt").read_text(encoding="utf-8")
    agent = json.loads((dist / ".well-known/agent.json").read_text(encoding="utf-8"))
    assert agent["resources"]["changelog"] == "https://universalpaper.org/changelog/index.json"
    for path in ("security/", "faq/", "ai-disclosure/", "spec/neutrality-charter/"):
        html_text = (dist / path / "index.html").read_text(encoding="utf-8")
        assert re.search(r'href="(?:https://universalpaper\.org)?/changelog/"', html_text), path
        assert "blob/main/CHANGELOG.md" not in html_text, path
    assert 'href="/changelog/"' not in page[page.rindex("<footer"):]  # no footer link, by decision


def test_affiliation_statement_is_served_unchanged_and_every_listing_shows_its_hash(dist):
    """Neutrality charter, section 3: the steward's statement is served byte for byte, the charter text links it but never
    states its hash, and every page that lists it shows the hash the reference canonicalizer gives (what `up hash` prints)."""
    src = ROOT / "affiliations" / "statement.json"
    served = dist / "affiliations" / "statement.json"
    assert served.read_bytes() == src.read_bytes()
    h = content_hash(json.loads(served.read_text(encoding="utf-8")))
    charter = (ROOT / "spec" / "08-neutrality-charter.md").read_text(encoding="utf-8")
    assert "](/affiliations/statement.json)" in charter and "sha256:" not in charter
    assert "sha256:" not in (dist / "spec" / "neutrality-charter.md").read_text(encoding="utf-8")
    page = (dist / "spec" / "neutrality-charter" / "index.html").read_text(encoding="utf-8")
    hashes = re.findall(r'<p class="ch-hash">.*?<code>(sha256:[0-9a-f]{64})</code>.*?up hash.*?hash_object.*?</p>', page, re.S)
    assert hashes == [h]
    legal = (dist / "legal" / "index.html").read_text(encoding="utf-8")
    assert 'href="/affiliations/statement.json"' in legal and f"<code>{h}</code>" in legal and "hash_object" in legal
    assert f"Hash: {h}." in (dist / "llms.txt").read_text(encoding="utf-8")
    agent = json.loads((dist / ".well-known" / "agent.json").read_text(encoding="utf-8"))
    assert agent["resources"]["affiliations"] == {"url": "https://universalpaper.org/affiliations/statement.json", "hash": h}


def test_charter_status_comes_from_the_charter_table(dist):
    """The charter's own status table (what GitHub shows) drives the page's panel and hero line, so the two never differ."""
    src = (ROOT / "spec" / "08-neutrality-charter.md").read_text(encoding="utf-8")
    table = re.findall(r"^\| \[\d\. .+?\]\(#[^)]+\) \| (In place|Partly in place|Open|Scope) \|", src, re.M)
    page = (dist / "spec" / "neutrality-charter" / "index.html").read_text(encoding="utf-8")
    shown = re.findall(r'<span class="ch-st ch-\w+"><i aria-hidden="true"></i>([^<]+)</span>', page)
    assert table == shown and len(table) == 6
    counted = [s for s in table if s != "Scope"]
    assert f">{counted.count('In place')} of {len(counted)} in place</span>" in page
    assert "<table" not in page.split('<article class="prose">')[1].split("</article>")[0]
    assert "Draft for the steward" not in page and "draft for the steward" not in src
    # the hero's status line gives the counts; the panel does not repeat them in words
    top = re.search(r'<div class="ch-led-top">(.*?)</div>', page, re.S).group(1)
    assert " in place" not in top and "As of" in top


def test_glossary_is_made_from_its_data_on_every_build(dist):
    """/glossary/ is made from site/content/glossary.json by site/build_glossary.py in this build: every word is on the
    page, in index.json and in glossary.md, it sits in the Language menu (desktop and phone) under Understand, the pages
    that point to it link it, it never calls its entries terms, and it has no footer link."""
    data = json.loads((ROOT / "site/content/glossary.json").read_text(encoding="utf-8"))
    ids = [w["id"] for w in data["words"]]
    assert len(ids) == len(set(ids))
    page = (dist / "glossary/index.html").read_text(encoding="utf-8")
    main = page[page.index('<main id="main">'):page.index("</main>")]
    assert all(f'<article class="gl-e" id="{i}"' in main for i in ids) and main.count('class="gl-e"') == len(ids)
    assert 'class="announce gl-notice"' in page and data["notice"] in page
    assert '"@type":"DefinedTermSet"' in page and f'"dateModified":"{data["updated"]}"' in page
    for rel, typ in (("/glossary/index.json", "application/json"), ("/glossary.md", "text/markdown")):
        assert f'<link rel="alternate" type="{typ}" href="{rel}"' in page
    js = json.loads((dist / "glossary/index.json").read_text(encoding="utf-8"))
    assert [w["id"] for w in js["words"]] == ids and js["count"]["all"] == len(ids)
    md = (dist / "glossary.md").read_text(encoding="utf-8")
    assert all(f"https://universalpaper.org/glossary/#{i}" in md for i in ids)
    # Court examples: industry words and standards only, cited by citation (no case name), folded until opened.
    decs = {d["id"] for d in data.get("decisions", [])}
    quoted = [(w, c) for w in data["words"] for c in w.get("court", [])]
    assert all(w["standing"] != "language" and c["decision"] in decs for w, c in quoted)
    assert all("name" not in d for d in data.get("decisions", []))
    if quoted:
        assert 'data-gl-v="court"' in main and main.count('<details class="gl-ns gl-ct">') == len(quoted)
        assert [d["id"] for d in js["decisions"]] == [d["id"] for d in data["decisions"]]
    assert not re.search(r"\b(?:third|second) version\b", page + md + json.dumps(js), re.I)
    header = page[page.index('<header class="hx"'):page.index("</header>")]
    assert '<a class="hx-link" href="/glossary/" aria-current="page"><b>Glossary</b>' in header
    assert '<a href="/glossary/" aria-current="page"><b>Glossary</b> <span>The words, one line each</span></a> <a href="/spec/neutrality-charter/">' in header  # small-screen sheet, Language
    assert "/glossary/" in sitemap_paths(dist)
    assert "https://universalpaper.org/glossary/index.json" in (dist / "llms.txt").read_text(encoding="utf-8")
    agent = json.loads((dist / ".well-known/agent.json").read_text(encoding="utf-8"))
    assert agent["resources"]["glossary"] == "https://universalpaper.org/glossary/index.json"
    search = (dist / "assets/search-index.js").read_text(encoding="utf-8")
    assert '"/glossary/"' in search
    for path in ("spec/", "faq/", "ai-disclosure/"):
        other = (dist / path / "index.html").read_text(encoding="utf-8")
        body = other[other.index('<main id="main">'):other.index("</main>")]
        assert 'href="/glossary/"' in body, path
    assert 'href="/glossary/"' not in page[page.rindex("<footer"):page.rindex("</footer>")]  # no footer link, by decision


def test_learn_section_is_made_from_its_answers_and_linked(dist):
    """/learn/ is made from site/learn/ by site/build_learn.py in this build: the hub and one page per answer file, each
    with its Markdown copy, plus /learn.md and /learn/index.json. It is not in the header; the FAQ page's "Start here"
    band and the footer's Project column (after FAQ) lead to it. Definitions come from the site glossary. Videos are plain
    links to YouTube: no page loads anything from another site, so no embed and no youtube-nocookie address."""
    import build_learn

    slugs = [a["slug"] for a in build_learn.ARTICLES]
    assert len(slugs) == 7 and len(set(slugs)) == 7
    hub = (dist / "learn/index.html").read_text(encoding="utf-8")
    js = json.loads((dist / "learn/index.json").read_text(encoding="utf-8"))
    assert [a["slug"] for a in js["answers"]] == slugs
    md = (dist / "learn.md").read_text(encoding="utf-8")
    glossary = {w["id"]: w["plain"].replace("`", "") for w in json.loads((ROOT / "site/content/glossary.json").read_text(encoding="utf-8"))["words"]}
    paths = sitemap_paths(dist)
    assert "/learn/" in paths and hub.count("<h1") == 1
    for a in js["answers"]:
        page = (dist / "learn" / a["slug"] / "index.html").read_text(encoding="utf-8")
        assert page.count("<h1") == 1 and f'<link rel="alternate" type="text/markdown" href="/learn/{a["slug"]}.md"' in page
        assert '"@type":"FAQPage"' in page and '"@type":"BreadcrumbList"' in page and '<meta property="og:type" content="article">' in page
        assert (dist / "learn" / f'{a["slug"]}.md').read_text(encoding="utf-8").startswith("# " + a["question"])
        assert f'href="/learn/{a["slug"]}/"' in hub and a["url"] in md and f'/learn/{a["slug"]}/' in paths
        assert all(g["definition"] == glossary[g["url"].rsplit("#", 1)[1]] for g in a["glossary"])
    for f in [dist / "learn/assets/learn.js", *(dist / "learn").rglob("*.html")]:  # the videos' structured data may name the embed address
        s = re.sub(r'<script type="application/ld\+json">.*?</script>', "", f.read_text(encoding="utf-8"), flags=re.S)
        assert "youtube-nocookie" not in s and "<iframe" not in s and "createElement('iframe')" not in s, f
    header = hub[hub.index('<header class="hx"'):hub.index("</header>")]
    assert 'href="/learn/"' not in header  # not in the header, by decision
    faq = (dist / "faq/index.html").read_text(encoding="utf-8")
    assert faq.index('class="wrap fq-hero"') < faq.index('class="wrap faq-start"') < faq.index('id="faqList"')
    assert 'href="/learn/"' in faq[faq.index("<main"):faq.index("</main>")] and "Start with Learn" not in faq
    # The short Learn videos (under two minutes) are called videos, not films. The word itself is not banned elsewhere.
    assert all(v["seconds"] < 120 for v in build_learn.VIDEOS.values())
    assert f'href="#videos">{len(build_learn.VIDEOS)} videos</a>' in hub and hub.count('<span class="lc-video-k">Video <span>') >= len(build_learn.VIDEOS)
    footer = faq[faq.rindex("<footer"):faq.rindex("</footer>")]
    assert '<li><a href="/faq/" aria-current="page">FAQ</a></li> <li><a href="/learn/">Learn</a></li>' in footer
    assert "https://universalpaper.org/learn/index.json" in (dist / "llms.txt").read_text(encoding="utf-8")
    agent = json.loads((dist / ".well-known/agent.json").read_text(encoding="utf-8"))
    assert agent["resources"]["learn"] == "https://universalpaper.org/learn/index.json"
    assert '"/learn/"' in (dist / "assets/search-index.js").read_text(encoding="utf-8")
    # Findability: every answer is in llms-full.txt, the FAQ answers a Learn answer cites point to it, the AI disclosure
    # lists the section, and each Article carries an image and its glossary words.
    full = (dist / "llms-full.txt").read_text(encoding="utf-8")
    assert all(f'<!-- source: {a["url"]} -->' in full for a in js["answers"])
    faq_main = faq[faq.index("<main"):faq.index("</main>")]
    for a in build_learn.ARTICLES:
        for src in a["sources"]:
            if src["url"].startswith("/faq/#"):
                assert f'Longer answer: <a href="{a["url"]}">' in faq_main, (a["slug"], src["url"])
    assert 'href="/learn/"' in (dist / "ai-disclosure/index.html").read_text(encoding="utf-8")
    page = (dist / "learn" / slugs[0] / "index.html").read_text(encoding="utf-8")
    art = next(json.loads(m) for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S) if '"Article"' in m)
    assert art["image"]["url"].endswith("/assets/og-image.png") and art["isAccessibleForFree"] is True and art["keywords"]


def test_faq_hero_search_shows_answers_as_you_type(dist):
    """The FAQ hero is set like Research's: the search has a results panel under it, fed by FAQ_DATA in the page (every
    answer, plus Learn's answers), and the topics are listed beside it, each linking to its section."""
    faq = (dist / "faq/index.html").read_text(encoding="utf-8")
    assert '<input id="faqq" type="search"' in faq and 'aria-controls="fq-quick"' in faq and '<div class="fq-quick" id="fq-quick" hidden></div>' in faq
    data = json.loads(re.search(r"window\.FAQ_DATA=(\{.*?\});</script>", faq).group(1))
    ids = re.findall(r'<details class="qa" id="([^"]+)"', faq)
    assert [e["id"] for e in data["faq"]] == ids and all(e["q"] and e["a"] for e in data["faq"])
    assert len(data["learn"]) == 7 and all(e["u"].startswith("/learn/") for e in data["learn"])
    groups = re.findall(r'<section class="faqg" id="([^"]+)"', faq)
    cats = faq[faq.index('id="faqCats">'):]
    assert re.findall(r'<a class="ccard c-\w+" href="#([^"]+)">', cats[:cats.index("</div>")]) == groups  # every topic, as the colored cards
    assert faq.index('class="wrap fq-hero"') < faq.index('class="wrap faq-start"') < faq.index('id="faqCats"') < faq.index('id="faqList"')
    pop = faq[faq.index('id="fq-pop-h"'):]
    pop = re.findall(r'<a href="#([^"]+)" data-open=', pop[:pop.index("</ol>")])
    assert pop == build_site.FAQ_POPULAR and set(pop) <= set(ids)  # popular questions, not the topics a second time
    assert 2 < len(pop) < 5  # three or four (Joe)
    assert all(f'<button type="button" data-q="{t}">{t}</button>' in faq for t in build_site.FAQ_SHORTCUTS) and "Popular searches" not in faq
    assert "history.replaceState" in faq and "repair(" in faq and "'/'" in faq  # shared ?q=, typo repair, the slash key


def test_change_process_page_is_made_from_its_copy_and_linked(dist):
    """/change-process/ is made from site/content/change-process.html in this build, with /change-process.md as the same
    copy. It sits in every trust page's side navigation as the eighth entry but not in the footer, Support, CONTRIBUTING,
    the neutrality charter, llms.txt, agent.json and the sitemap point to it, and its copy keeps the project's rules."""
    import build_change_process as CP

    content = CP.CONTENT.read_text(encoding="utf-8")
    assert CP.check(content) == []
    page = (dist / "change-process/index.html").read_text(encoding="utf-8")
    main = page[page.index('<main id="main">'):page.index("</main>")]
    assert page.count("<h1") == 1 and '<link rel="alternate" type="text/markdown" href="/change-process.md"' in page
    assert f'"dateModified":"{CP.ISO}"' in page
    assert main.count('class="ex ') == 4 and main.count('<h2 id=') == 7 and 'id="for-ai-agents"' in main
    md = (dist / "change-process.md").read_text(encoding="utf-8")
    assert md == CP.markdown(content) and "<" not in md and md.startswith("# How a change is made\n")
    entry = '<a href="/change-process/"><span class="n">08</span>How a change is made</a>'
    for p in TRUST:
        s = (dist / p.strip("/") / "index.html").read_text(encoding="utf-8")
        assert s.count(entry) == 2, p  # the side navigation and its phone copy
    assert page.count('<a href="/change-process/" aria-current="page"><span class="n">08</span>') == 2
    home = (dist / "index.html").read_text(encoding="utf-8")
    assert 'href="/change-process/"' not in home[home.index("<footer"):]
    assert 'href="/change-process/"' in (dist / "support/index.html").read_text(encoding="utf-8")
    assert 'href="/change-process/#for-ai-agents"' in (dist / "support/index.html").read_text(encoding="utf-8")
    assert "universalpaper.org/change-process/" in (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")
    assert "universalpaper.org/change-process/" in (ROOT / "spec/08-neutrality-charter.md").read_text(encoding="utf-8")
    llms, sitemap = (dist / "llms.txt").read_text(encoding="utf-8"), (dist / "sitemap.xml").read_text(encoding="utf-8")
    assert "https://universalpaper.org/change-process.md" in llms and "<loc>https://universalpaper.org/change-process/</loc>" in sitemap
    agent = json.loads((dist / ".well-known/agent.json").read_text(encoding="utf-8"))["resources"]
    assert agent["changeProcess"] == "https://universalpaper.org/change-process/"
    text = html.unescape(re.sub(r"<[^>]+>", " ", main))
    assert "There is no guaranteed response time." in text and not re.search(r"within \d+ (?:working |business )?days", text)


def test_lagora_verification_file(dist):
    """The Agora's site-ownership check reads /.well-known/lagora-verification.txt: only the code, nothing else."""
    assert (dist / ".well-known/lagora-verification.txt").read_bytes() == b"9GrqleIMZEwtNrq1rFApFjHJ"
