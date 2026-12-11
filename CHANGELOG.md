# Changelog

All notable changes to the specification, the Term library, and the reference implementations. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Until 1.0, a change to the spec may change what is valid and the hashes of Term definitions. Such changes are marked **Validity**.

## [Unreleased]

### Changed

- Hosted MCP server: `GET /robots.txt` welcomes crawlers, and a GET of `/mcp` that does not ask for `text/event-stream` (a browser, crawler or link checker) now gets 405 with a pointer to the docs at once, instead of an event stream that sent nothing and never ended. MCP clients are unaffected. The server now reports an icon in `serverInfo`, and `server.json` lists the same icon for the MCP Registry. No change to any tool.
- MCP Server Card (the SEP-1649 proposal, not final) at `/.well-known/mcp/server-card.json`, on both mcp.universalpaper.org and universalpaper.org: the endpoint, packages and every tool with its title, description and read-only annotations, readable before connecting. A test keeps the two copies equal.
- API catalog (RFC 9727) at `/.well-known/api-catalog` on both hosts: a linkset for the MCP endpoint with its Server Card, docs and health check. The hosted server serves it as `application/linkset+json` and sends an RFC 8288 `Link: rel="api-catalog"` header on `/` and the catalog; GitHub Pages can't set headers, so every site page links the catalog in its `<head>`. A test keeps the two copies equal.
- New trust page `/ai-disclosure/`: Universal Paper in one page for AI systems (identity, specification, Terms, engines, MCP tools, standards, licenses, privacy, facts to keep straight), linked in every footer, llms.txt, agent.json and the sitemap.
- robots.txt on both hosts states Content Signals (`search=yes, ai-input=yes, ai-train=yes`) in every group.
- New page `/changelog/`: this changelog on the site, with the same words, made from `CHANGELOG.md` on every site build by `site/build_changelog.py`, plus `/changelog/index.json` (every release and change as data, with changes marked Validity flagged), an Atom feed at `/changelog/feed.xml` and `/changelog.md`. Listed in the sitemap, the search, llms.txt and agent.json; the Security, FAQ, AI disclosure and neutrality charter pages link it.
- New page `/glossary/`: 79 words used in Universal Paper and around it, one plain description each, grouped by subject, with search, a filter by kind (the language, other standards, industry words) and an A to Z view. Each language word links to the section of the specification that defines it; each industry word says whether the language expresses it, computes it, partly covers it or does not cover it. Nineteen industry words carry a folded court example: a sentence from a public United States court decision, cited by its reporter citation with no company named, and an "In court" view lists the eight decisions. Court quotations show usage and define nothing. It explains words and defines nothing, and the specification wins where they differ. Made from `site/content/glossary.json` on every site build by `site/build_glossary.py`, with `/glossary/index.json` (every word as data) and `/glossary.md`. In the Language menu under Understand, the sitemap, the search, llms.txt and agent.json; the specification index, the FAQ answer "What is a Term?" and the AI disclosure page link it. No change to the language.
- Neutrality charter: wording fixes, and a proposal or review without an affiliation disclosure is no longer considered.
- Neutrality charter: the status line "draft for the steward's review [PROVISIONAL]" is removed. The charter now opens with a table of where each commitment stands (3 of 5 in place, 1 partly in place, 1 open), so GitHub and the site say the same thing; the site draws that table as the page's panel and header status line, and the build stops if the table's summary sentence disagrees with its rows. The specification as a whole remains the UP/0.1-draft working draft, and the provisional notes in sections 4 and 5 stay.
- Steward's affiliation statement (neutrality charter, section 3) published unchanged at `/affiliations/statement.json`, as of 2026-11-30, with the hash `sha256:3f8d88c84cd2d899114721c2ed3cd54092614d611580f71a4ccf2215ff878ff8`. The charter links it in place of "to be published by the steward"; the charter page, the Legal page, llms.txt and agent.json show the hash beside the link, and anyone can recompute it with `up hash` or the `hash_object` tool. A test keeps the served file byte for byte equal to the source and every listed hash equal to the file's.
- New page `/change-process/`, "How a change is made": how to suggest a change, with four made-up examples, what to send, how a change is checked (tests, model review, human review), who decides (the steward), and where the decision is recorded (in its pull request). Made from `site/content/change-process.html` on every site build by `site/build_change_process.py`, with `/change-process.md`. Listed with the trust pages in their side navigation, in the sitemap, the search, llms.txt and agent.json; Support and CONTRIBUTING link it. Neutrality charter section 4 and Design notes question 3: wording only, the steward decides and the steps are on that page. No change to the language.
- Research: new Question 024, "Can a counterparty's behavior predict the terms it will sign?" (`/research/behavior-and-predicted-terms/`), open, with five candidate answers and a figure. Question pages can now carry a figure after the possible answers; it is on the page only, not in the JSON or Markdown. No change to the language.
- Research: new Question 025, "Is the language scoped too tightly to contracting?" (`/research/scope-beyond-contracting/`), open, with five candidate answers and two figures. A Research fact may now carry a link written `[text](https://...)`; the page shows it as a link and the JSON and Markdown keep it as written. No change to the language.
- Research: new Question 026, "What should an agent remember about an agreement?" (`/research/what-an-agent-remembers/`), open, with five candidate answers and a figure. Agreement Vault, the small memory-vault app built and tested for it, is at `research/agreement-vault/` (Apache-2.0); it is a research prototype and not part of the language. No change to the language.
- New page `/paperf/`: Paperf 0.410, the optional typeface made to express Universal Paper agreements, Term by Term, with codes, amounts and fingerprints drawn so that each character reads as itself. Six weights and a variable font (TrueType and WOFF2), served from this site under the SIL Open Font License 1.1, with `/paperf.md` and `/paperf/index.json` (a SHA-256 for every file). It is based on Funnel Sans and never changes a character, so text and fingerprints are the same in any typeface. Its sources, build and tests are in their own repository, https://github.com/Uppercentile/paperf. The site's stylesheet has a `--paperf` token for setting agreement text; the site's own words stay in its own typefaces. In the sitemap, the search, llms.txt and agent.json; the Fonts page, Downloads, Licenses, Terms of use, Accessibility and a new FAQ section link it. No change to the language.
- New page `/fonts/`: the optional typefaces for Universal Paper agreements, one card for each (Paperf for now) with its figures read from the typeface's own data file, a type tester, and `/fonts.md` and `/fonts/index.json`. It sits under Visual systems, and the Paperf page's breadcrumb runs through it. In the sitemap, the search, llms.txt and agent.json. No change to the language.
- New page `/visual-systems/`: the optional systems for how an agreement is shown to a person (type, character forms, icons, color and time), each with its status and what has been tested, and a live check that switches each layer off while the seven values an agent reads stay the same. Icons has no set yet and shows a marked sketch. With `/visual-systems.md` and `/visual-systems/index.json`. Fonts and Paperf now sit under it in the breadcrumb, and the footer's Project column links Visual systems in place of Fonts; Design notes moves to the Protocol column, beside the rest of the specification. In the sitemap, the search, llms.txt and agent.json. No change to the language.
- New page `/verify/`: check an agreement record in the browser. Drop in a bundle, give its address or pick one of four made-up examples, and the JavaScript engine says where the agreement stands on any day (status, dates, parties, price, history, state fingerprint), with the three checks it ran. Nothing is uploaded. `/badge/up-badge.js` shows the same answer as a status badge on any page with one line of HTML; it loads the engine from beside itself (`/badge/up-engine.js`, made from `explorer/src` on every build, like the Playground's). The Playground carries the badge at the top of its sheet. "Verified" means the record is whole and every signature matches a key in it; it does not say who holds a key. With `/verify.md`. In the footer's Project column, Learn's "Go deeper", the FAQ answer on holding the same agreement, the sitemap, the search and llms.txt. No change to the language.
- Research: new Experiment 027, "A typeface for agreements" (`/research/a-typeface-for-agreements/`), held in part: Paperf set beside nine other typefaces and read back by two text recognizers at print and screen sizes. An experiment that publishes its own files no longer needs a parent note. No change to the language.
- Research: new Question 028, "How should an agreement show its time?" (`/research/how-an-agreement-shows-time/`), open, with six candidate answers and a figure: three ways an answer about time gets lost between the engine and the reader, from two tests on one made-up agreement. The tests, their scripts and every answer are at `research/showing-time/`. Research Markdown now leaves a blank line between the summary and the first heading. No change to the language.
- Research: new Note 029, "An agent's signature that shows its Mandate" (`/research/agent-signature/`), exploring: a display for a signature made by an agent, with its Mandate and limits in view, from nine measured drawings, five measured settings, 14 hypothetical acts through the engine and a first reading by six agents. The tests, their scripts and every answer are at `research/agent-signature/`. A note may now stand without an example reusable and link its test folder. No change to the language.
- Research: new Experiment 030, "Four changes to an agent's signature" (`/research/agent-signature-four-changes/`), held in part: the four changes Note 029's first reading asked for (a line for the check on a party's own signature, both ends of a range in words, the end date answered, warning color only where something failed), measured before and after and read by four agents. The tests, their scripts and every answer are at `research/agent-signature-four-changes/`. An experiment may now give its own Markdown. No change to the language.
- Research: new Experiment 031, "An agent's signature, in four parts" (`/research/agent-signature-parts/`), held in part: the agent signature display from Note 029 and Experiment 030 over three rounds of rework and two more readings by agents, now in four parts (the signature, an open slot for a signature not yet given, a check before signing, and a short line). In the fourth reading 308 of 312 answers were right; half the readers still rank the agent's signature higher. The tests, their scripts and every answer are at `research/agent-signature-parts/`. No change to the language.
- Research: new Experiment 032, "A purchasing group that is only an agreement" (`/research/a-group-that-is-only-an-agreement/`), held in part: a buying group built from one open offer, one Mandate and an agent, run through a made-up year. Five members joined with one signature each and the price stepped down twice, three acts outside the Mandate were refused, and two engines agree on all 37 events. The engine does not count members, so each step down rests on the supplier's agent. The bundle, the build script and both engines' answers are published beside the entry. No change to the language.
- Research: new Experiment 033, "Letting the engine count the members" (`/research/letting-the-engine-count/`), held in part, from Experiment 032: a prototype add-on of 70 lines and three prototype Terms let the JavaScript engine count members and set the tier. The year needs 23 signed events instead of 37 and the prices come out the same; the cost is that a price moves with no state fingerprint moving, one price needs every chain, a late participation changes a past price, and an engine without the add-on gives no price. The bundles, the add-on, the prototype Terms and both engines' answers are published beside the entry. Nothing is proposed. No change to the language.
- Research: the `/research/` page is rebuilt. A hero with the search and a figure of how the experiments came out (held, held in part, did not hold), four counts and the three latest results; Note 001 as the place to start; a table of the evidence by subject, showing where nothing has been run; and the library, where each entry has a short line under its title and a preview that opens in place. Search tolerates a typo, reads section headings and marks matches; new filters for result, what an entry is built on (`?built=A9`) and thread, a threads view, and more than one topic at a time. The ground rules and definitions follow, folded. Every entry may now carry an optional `brief` (140 characters at most) beside its unchanged `summary`, in `index.json` and `entry.json`; the entry schema allows it. Existing addresses and anchors keep working. No change to the language.
- Research page on phones: the library's controls take three tidy rows (the kinds in one scrolling line, the search, then Filters, Sort and List/Threads), and a search from the top of the page puts its results first: the search moves up under the header, and the figure, counts, Start here and Evidence fold away until the search is cleared.

## [0.1.4] - 2026-11-28

### Changed

- MCP tools: every parameter that names a chain (`chain` on `simulate_amendment`, `simulate_price_conformity`, `simulate_termination` and `render_text`; `parent` on `simulate_eligibility`) now accepts the chain's ChainId (`"sha256:…"`, as traces and research manifests name agreements) as well as its position. Positions work as before, and both give the same answer. This settles the engine-interface side of Research Question 009. No change to the spec or to what any tool computes.
- MCP tools: `hash_object`'s `obj` and `simulate_amendment`'s `value` now declare their JSON types in the input schema, and a test checks that every tool parameter has a type. `obj`'s description no longer says null is accepted: as spec 01 §1 says, Universal Paper JSON has no null and no fractional numbers. No change to what any tool accepts or computes.

## [0.1.3] - 2026-11-27

### Added

- Optional Legal Context Protocol integration, outside the language: `docs/integrations/legal-context-protocol.md`, a reference adapter in `integrations/lcp/`, worked examples in `examples/integrations/lcp/`, and an optional page at universalpaper.org/integrations/. No change to the spec, schemas, fingerprints, Terms or engines.
- Optional Verifiable Credentials convention, outside the language: `docs/integrations/verifiable-credentials.md`, a payload-shape helper and two unsigned example payloads (roster participation snapshot, role proof) in `examples/integrations/vc/`, and an optional page at universalpaper.org/integrations/verifiable-credentials/. No change to the spec, schemas, fingerprints, Terms or engines.
- Optional Fingerprint Coordination convention, outside the language: `docs/integrations/fingerprint-coordination.md`, a reference helper (`up_fpc.py`: structural diffs, Derived Profiles, engine-checked Proposal seeds), JSON Schemas, worked examples, `regenerate.py --check`, and a static simulated demo from public examples in `examples/integrations/fingerprint-coordination/`, plus an optional page at universalpaper.org/integrations/fingerprint-coordination/. The demo has a predictive-redline playthrough of one seed driven by `demo/scenario.json` (HowTo JSON-LD, static fallback). No change to the spec, schemas, fingerprints, Terms or engines.

### Changed

- MCP tools: every tool now has a short title for people (for example "Validate a bundle"), set on the tool and in its annotations, so clients can show it in place of the function name. A test checks it. No change to what any tool computes.

## [0.1.2] - 2026-11-24

### Changed

- MCP tools: every parameter now has a description in its input schema (format, structure and valid values, e.g. a bundle as an object, JSON text or `"example:<name>"`), and every tool description says when to use it rather than a named sibling tool and what it needs first. A test checks both. No change to what any tool computes.

## [0.1.1] - 2026-11-24

### Added

- MCP tool `simulate_amendment`: one call checks a proposed change to one clause parameter against the agent's Mandate (A9). Every tool also accepts `"example:<name>"` as its bundle. New example bundle `examples/mandate-cap`.
- MCP tools `simulate_price_conformity`, `simulate_termination` and `simulate_eligibility` (`src/universal_paper/whatif.py`): whether prices conform to a member's contract prices in its attested tier; whether a party may terminate now, when it takes effect and what is still owed; whether a member is an active participant at a time. Read-only, computed by the reference interpreter. New example bundle `examples/what-if`.
- One-click installs for the hosted MCP server (Add to Cursor, Install in VS Code) on the developer page and in the README, plus `llms-install.md`.

With these, the PyPI packages and the MCP Registry entry match the hosted endpoint: 13 tools.

## [0.1.0] - 2026-11-24

Version 0.1.0 is the first release to PyPI. Pre-release audit. Details and rationale for every item are in [AUDIT.md](AUDIT.md).

### Added

- The official MCP server, released three ways: a hosted, stateless endpoint (`up-mcp --hosted`, `Dockerfile`, served at `https://mcp.universalpaper.org/mcp`), the `universal-paper-mcp` package on PyPI (`uvx universal-paper-mcp`), and an MCP Registry entry `io.github.Uppercentile/universal-paper` (`server.json`). The hosted mode never reads file paths, keeps no access logs and only counts calls per tool name (`/stats`).
- `release.yml` publishes both packages to PyPI with trusted publishing and `server.json` to the MCP Registry on a `v*` tag; `deploy-mcp.yml` deploys the endpoint to Fly.io. See `deploy/README.md`.
- MCP sections on the developer page, in `llms.txt` and in `partners.json`.

### Changed (Validity)

- Every Term parameter and every claim data field is checked against its declared type, in both engines (A1; spec 05 §2.4). Spec 01 §2 defines the type expressions and the bounds: Period count 1 to 10 000, Rounding scale 0 to 18, Decimal strings at most 64 characters, years 0001 to 9999.
- Ed25519 verification is strict and identical in both engines: lowercase hex, canonical encodings, S < L, and keys of small order are invalid (spec 01 §1.3).
- Canonical JSON rejects lone surrogates and non-ASCII keys, and canonicalizes integral numbers such as `100.0` as integers (spec 01 §1.1).
- Window renewals are computed directly from the original end (`eₖ = end + k × period`), with no month-end drift (spec 04 §3.1).
- New structural type `Name` for clause and option names. The Admin-Fee, Tiers, and Tier-Selection definitions changed, so their hashes changed. Example bundles and traces were regenerated.
- Malformed Mandates are not covered; a proposal's `expires` must be a Time; seal salts must be 64 lowercase hex characters.
- A Bundle that holds two versions of one chain is invalid (spec 01 §12).

### Fixed

- Evaluators could hang on a renewal period of zero length.
- Python decimal arithmetic was rounded to 28 digits in valuations and fee sums; it is now exact, as the spec requires and as the JavaScript engine already was.
- Time parsing and formatting differed between engines (seconds or minutes of 60, years before 1000, non-ASCII digits, trailing newlines).
- Rendered dates depended on the process locale.
- The CLI no longer prints tracebacks on bad input, and rejects duplicate JSON keys and NaN.
- An installed package now includes the Term library.

### Added

- `up-mcp`, a read-only MCP server over the reference interpreter (validate, derive, check an event, simulate under a Mandate, render, hash, Terms, examples). Optional dependency: `pip install 'universal-paper[mcp]'`.
- Tests for all sixteen Terms and every claim type, cross-engine differential tests, Hypothesis fuzz tests, RFC 8032 vectors, CLI tests, and one regression test per audit finding.
- Term definition hashes in `spec/06-terms/README.md`.
- CI workflow, Dependabot, issue and pull request templates, `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, ruff and mypy configuration, and package metadata.

## [0.1.0.dev0] - 2026-11-22

First working draft: specification `UP/0.1-draft`, sixteen-Term library, JSON Schemas, Python reference interpreter and CLI, worked examples with traces, the Explorer with a second engine in JavaScript, and conformance tests between the two.
