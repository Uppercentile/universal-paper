"""/verify/ and the status badge (/badge/up-badge.js): the four example records read as the package's JavaScript run
said, recomputed here with the Python reference engine; the badge's engine is the one the Playground ships; and the
links to Verify (footer, Learn, FAQ, llms.txt, sitemap) are in place."""

import json
import sys
from pathlib import Path

import pytest

from universal_paper.canon import content_hash
from universal_paper.engine import Bundle, Evaluator

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "site" / "verify" / "examples"
DAYS = ["2026-06-25T00:00:00Z", "2026-12-09T00:00:00Z", "2027-03-01T00:00:00Z", "2029-08-01T00:00:00Z"]
# (ChainId prefix, every event accepted, status on each of DAYS), from the package's make-examples.js run (facts.json)
FACTS = {
    "standing": [
        ("sha256:8c09cdc4", True, ["executed", "active", "active", "expired"]),
        ("sha256:0deee658", True, ["none", "active", "active", "expired"]),
    ],
    "noticed": [
        ("sha256:8c09cdc4", True, ["executed", "active", "terminated", "terminated"]),
        ("sha256:0deee658", True, ["none", "active", "suspended", "expired"]),
    ],
    "proposed": [("sha256:13e41735", True, ["none", "proposed", "lapsed", "lapsed"])],
    "altered": [("sha256:ca6fb784", False, ["none"] * 4), ("sha256:0deee658", False, ["none"] * 4)],
}


@pytest.mark.parametrize("name", sorted(FACTS))
def test_example_records_read_as_the_page_says(name):
    b = Bundle(json.loads((EXAMPLES / f"{name}.json").read_text(encoding="utf-8")))
    ev = Evaluator(b)
    got = []
    for ch in b.chain_list:
        cid = content_hash(ch[0])
        steps = ev.run(cid)
        got.append((cid[:15], all(s.accepted for s in steps), [ev.status(cid, t) for t in DAYS]))
    assert got == FACTS[name]


@pytest.fixture(scope="module")
def dist(tmp_path_factory):
    sys.path.insert(0, str(ROOT / "site"))
    import build_site

    out = tmp_path_factory.mktemp("site")
    argv = sys.argv
    sys.argv = ["build_site.py", "--out", str(out)]
    try:
        build_site.main()
    finally:
        sys.argv = argv
    return out


def test_verify_page_and_badge(dist):
    assert (dist / "badge" / "up-badge.js").read_bytes() == (ROOT / "site" / "badge" / "up-badge.js").read_bytes()
    # the badge loads the engine from beside itself: the same engine the Playground runs, made from explorer/src
    assert (dist / "badge" / "up-engine.js").read_bytes() == (dist / "playground" / "assets" / "up-engine.js").read_bytes()
    for name in FACTS:
        assert (dist / "verify" / "examples" / f"{name}.json").is_file()
    page = (dist / "verify" / "index.html").read_text(encoding="utf-8")
    for src in ("/badge/up-engine.js?v=", "/badge/up-badge.js?v=", "/verify/verify.js?v=", "/verify/verify.css?v="):
        assert src in page, src
    assert '<a href="/verify/" aria-current="page">Verify</a>' in page
    assert (dist / "verify.md").read_text(encoding="utf-8") == (ROOT / "site" / "verify" / "verify.md").read_text(encoding="utf-8")
    pg = (dist / "playground" / "index.html").read_text(encoding="utf-8")
    assert (
        pg.index('<script src="/playground/assets/up-engine.js')
        < pg.index('<script src="/badge/up-badge.js')
        < pg.index('<script src="/playground/assets/playground.js')
    )
    assert '<up-badge id="pg-badge"' in pg


def test_links_to_verify(dist):
    home = (dist / "index.html").read_text(encoding="utf-8")
    assert '<li><a href="/learn/">Learn</a></li> <li><a href="/verify/">Verify</a></li>' in home
    assert 'class="ccard c-sun has-go" href="/verify/"' in (dist / "learn" / "index.html").read_text(encoding="utf-8")
    faq = (dist / "faq" / "index.html").read_text(encoding="utf-8")
    assert 'open <a href="/verify/">Verify</a>. Your browser checks every signature' in faq
    assert "https://universalpaper.org/verify/" in (dist / "llms.txt").read_text(encoding="utf-8")
    assert "<loc>https://universalpaper.org/verify/</loc>" in (dist / "sitemap.xml").read_text(encoding="utf-8")
