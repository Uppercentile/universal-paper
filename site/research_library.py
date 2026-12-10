"""The Research library: the kinds, the topics, the statuses and every entry, as data (ported from library.rb).

Research is not part of the Universal Paper language. Nothing here is a Term, an Event kind or a rule.

Entries are data. Add one by adding a dict to ENTRIES; the index, the JSON records, the feed, the schemas and the
structured data all follow from it (site/research.py). A note or an experiment also needs a content file in
site/theme/research/content/<slug>.html; a reusable or a question is generated from its fields.
In text fields, `backticks` mark code. They are kept in JSON and Markdown and become <code> in HTML.
"""
from __future__ import annotations

import datetime
import html

# Four kinds of entry. Fixed, like the topics: (id, name, plural, definition)
KINDS = [
    ("note", "Note", "Notes", "An idea argued in full, with a worked example."),
    ("experiment", "Experiment", "Experiments", "Something that was run: a claim, a method, a result, and what it did not show."),
    ("reusable", "Reusable", "Reusables", "Files published to build on: manifests, traces, test vectors and schemas."),
    ("question", "Question", "Questions", "An open problem, stated so that someone can settle it."),
]
# Topics are a fixed list. An entry has one primary topic (the first) and at most two more: (id, name, definition)
TOPICS = [
    ("queries", "Queries and discovery", "Asking an agreement a question, and finding agreements to ask."),
    ("fingerprints", "Fingerprints and state", "Content hashes, state fingerprints, and what two parties can prove they share."),
    ("mandates", "Mandates and agents", "What an agent may do for a party, and how others check it."),
    ("fees", "Fees and reporting", "Administrative fees, sales reports, and the duties they create."),
    ("pricing", "Pricing and tiers", "Contract prices, tier selection, and price conformity."),
    ("membership", "Membership and eligibility", "Participations, rosters, and who an agreement covers."),
    ("sealing", "Sealed values", "Keeping values private while every party checks the same paper."),
    ("lifecycle", "Amendments and lifecycle", "Proposals, amendments, renewal and termination."),
    ("engines", "Engines and conformance", "Engines, traces, and showing that two engines agree."),
]
WORK = ["note", "experiment", "reusable"]
# id: (label, meaning, CSS modifier, the kinds that may carry it)
STATUS = {
    "open": ("Open", "A question with no answer yet.", " open", ["question"]),
    "answered": ("Answered", "A question that another entry settles. It links to the answer.", " done", ["question"]),
    "exploring": ("Exploring", "Early work with an example you can check.", "", WORK),
    "prototype": ("Prototype", "Running code you can try.", " proto", WORK),
    "concluded": ("Concluded", "Finished. The result is recorded, and the limits say what was not tested.", " done", WORK),
    "withdrawn": ("Withdrawn", "No longer pursued. The entry says why.", " gone", WORK + ["question"]),
}
IMPACT = {"none": "No change to the language", "proposes": "Would change the language"}
OUTCOME = {"held": "Held", "held_in_part": "Held in part", "did_not_hold": "Did not hold", "inconclusive": "Inconclusive"}
DAY = "2026-11-27"
DAY2 = "2026-11-28"
DAY3 = "2026-11-29"
DAY4 = "2026-11-30"
DAY5 = "2026-12-01"
DAY6 = "2026-12-02"
DAY7 = "2026-12-03"
DAY8 = "2026-12-04"
DAY9 = "2026-12-05"
DAY10 = "2026-12-06"
DAY11 = "2026-12-09"

ENTRIES: list[dict] = [
    dict(n=1, kind="note", slug="query-surfaces", title="Agreements as query surfaces",
         nav="Query surfaces",
         lede="The signed agreement is the interface. A party names the questions it will answer, and anyone holding the bytes can compute the answer and show it is the same one.",
         desc="Research note: a signed agreement names the questions it will answer. Anyone with the bytes runs an engine and gets a trace a second engine can recompute.",
         summary="A signed agreement names the questions it will answer. Anyone with the bytes runs an engine and gets a trace that a second engine can recompute.",
         topics=["queries", "fingerprints", "mandates"], status="exploring", impact="none", date=DAY, updated=DAY3,
         built_on=["simulate_eligibility", "derive_state", "simulate_amendment", "UP:Admin-Fee", "A9"], featured=True,
         summary_json=True, example="Example manifest"),

    dict(n=2, kind="experiment", slug="three-traces-recomputed", parent=1, related=[3, 6], title="Three traces, recomputed",
         desc="Research experiment: three answers from one agreement, each fingerprinted by separate implementations. The fingerprints matched. One part is untested.",
         summary="Three answers from one agreement, each fingerprinted by separate implementations of the fingerprint rule. The fingerprints matched. The verdicts came from one engine.",
         lede="Three questions were put to one example agreement. Every fingerprint that was computed more than once came out the same. One part of the claim is still untested.",
         topics=["engines", "fingerprints", "queries"], status="concluded", impact="none", date=DAY, updated=DAY3,
         built_on=["simulate_eligibility", "derive_state", "simulate_amendment", "hash_object", "validate_bundle"],
         claim="Given the same bytes, separate implementations compute the same fingerprints for a manifest, a state and a trace.",
         method=["Took the public generative example bundle and named three questions about one agreement in it, Master X.",
                 "Ran each question on the hosted reference engine at `2027-03-01T00:00:00Z` and recorded the verdict and the state fingerprints it returned.",
                 "Built a trace for each answer and fingerprinted it with a script written for this experiment.",
                 "Fingerprinted the manifest three ways: with the engine's `hash_object`, with the script, and with code that runs in the page.",
                 "Compared the state fingerprint of Master X with the one in the trace file committed to the repository."],
         outcome="held_in_part",
         result="Every fingerprint that was computed more than once came out the same. The verdicts were computed once, by one engine, so this does not yet show a second engine reaching the same answers.",
         checks=[("Manifest fingerprint", "Hosted engine (`hash_object`), a separate script, code in the page", "equal"),
                 ("Three trace fingerprints", "A separate script, code in the page", "equal"),
                 ("State fingerprint of Master X", "Hosted engine, trace file in the repository", "equal"),
                 ("Three verdicts", "Hosted reference engine only", "not_compared")],
         limits=["One engine derived the verdicts. The repository's JavaScript engine was not run for this experiment.",
                 "The hosted engine and the trace file in the repository both come from the Python reference interpreter. Their agreement shows a stable result, not an independent one.",
                 "One bundle, one moment in time, three questions.",
                 "The command line shown for the reference interpreter is taken from its source. It was not run for this experiment."]),

    dict(n=3, kind="reusable", slug="query-test-vectors", parent=1, related=[2], title="A query manifest and three traces",
         nav="Query test vectors", desc="Reusable research files: an example query manifest and three traces, each with its fingerprint, for testing an engine or a fingerprint routine.",
         summary="The example manifest and its three traces as separate files, each with its fingerprint, for testing an engine or a fingerprint routine.",
         lede="Four small files and two schemas. Use them to check that your code computes the same fingerprints, and that your engine reaches the same verdicts.",
         topics=["queries", "fingerprints", "engines"], status="exploring", impact="none", date=DAY, updated=DAY3,
         built_on=["simulate_eligibility", "derive_state", "simulate_amendment", "hash_object"],
         license="CC0-1.0", simulated=True, show="manifest.json",
         before=[("Simulated", "The parties are hypothetical, and no party signed the manifest."),
                 ("Research formats", "The two formats are not part of the Universal Paper language and may change."),
                 ("Free to reuse", "The files are CC0 1.0. No credit is required.")],
         source_html="The manifest was derived from <a href=\"BUNDLE_URL\">the generative example bundle</a> in the repository. The verdicts and state fingerprints in the traces are the values the hosted reference engine returned on November 27, 2026, asked about <code>2027-03-01T00:00:00Z</code>. <a href=\"/research/three-traces-recomputed/\">Experiment 002</a> says how they were checked and what was not checked.",
         source_md="Derived from the generative example bundle in the repository (BUNDLE_URL). The verdicts and state fingerprints are the values the hosted reference engine returned on November 27, 2026, asked about 2027-03-01T00:00:00Z.",
         use=[("Check your fingerprint code", "Canonicalize each file (RFC 8785), hash it with SHA-256, and compare with the fingerprint listed beside it."),
              ("Check your engine", "Load the source bundle, run the call a trace names with the inputs it lists, trim the answer as the next item says, and compare your verdict and state fingerprints with the trace."),
              ("Trim the answer", "A verdict keeps only part of the engine's answer. `simulate_eligibility`: keep `eligible`, and for each participation keep `chain` and `parent` as ChainIds, `status` and `tier`. `derive_state`: keep the obligations of the chain the manifest names (found by its ChainId in `validate_bundle`) whose `clause` is the one the question reads, each without its `chain` key. `simulate_amendment`: keep `accepted` and `change`, and keep `failed_checks` as `failed`, with only `rule` and `label` for each. The trace's `state` lists the ChainId and state fingerprint of the manifest's agreement, then of each participation the verdict names."),
              ("Check a format", "Validate the manifest and the traces against the two schemas.")]),

    dict(n=4, kind="question", slug="who-may-name-questions", parent=1, title="Who may name the questions an agreement answers?",
         short="Who may name an agreement's questions?",
         summary="A manifest lists the questions an agreement will answer. It is not settled whether one party may publish one for an agreement that several parties share.",
         topics=["queries"], status="open", impact="none", date=DAY, built_on=[],
         why="A manifest cannot change what an agreement means, so a wrong one does no harm to the agreement. It can still mislead. A reader may take a list of questions as something every party stands behind, when only one of them wrote it.",
         known=["The example manifest is unsigned. Its `named_by` field names the aggregator, and nothing proves the aggregator wrote it.",
                "A signed manifest would use the same Ed25519 signature the language uses everywhere else, so signing one needs no new mechanism.",
                "Every call a manifest can name is one that any holder of the bytes can already run. A manifest grants no access."],
         options=[("Any one party", "Each party publishes its own manifest and signs it. A reader sees whose it is."),
                  ("All parties together", "A manifest counts only when every party to the agreement has signed it."),
                  ("Anyone", "A manifest is only a list. Readers decide which lists they trust.")],
         settle="A rule a reader can apply to decide which manifests to honor, tried on an agreement with three or more parties who want different questions answered."),

    dict(n=5, kind="question", slug="how-much-may-a-question-select", parent=1, title="How much may a named question select?",
         summary="The `reads` field picks one part of an engine result. If it grows filters and conditions, the manifest turns into a query language.",
         topics=["queries", "engines"], status="open", impact="none", date=DAY, built_on=["derive_state"],
         why="Note 001 promises to add nothing to the language. A manifest that can filter, join and compare would be a second language beside the first, with its own bugs and its own disagreements between engines.",
         known=["One of the three example questions uses `reads`. It selects the obligations of one clause, `fee`, from the state that `derive_state` returns.",
                "The other two questions need no selection, because `simulate_eligibility` and `simulate_amendment` return only the answer.",
                "Two engines have to apply a selection the same way. If they do not, their trace fingerprints differ even when they agree on the state."],
         options=[("A fixed short list", "A manifest may select by chain and by clause, and nothing else."),
                  ("No selection", "Drop `reads`. A question that needs part of a state waits for an engine call that returns only that part.")],
         settle="Ten more realistic questions written against the public example bundles, counted by how many need a selection that `reads` cannot express today."),

    dict(n=6, kind="question", slug="wording-in-the-fingerprint", parent=1, related=[2], title="Should an engine's wording be inside a trace fingerprint?",
         short="Engine wording inside a trace fingerprint?",
         summary="The example verdicts leave out the engine's explanatory sentences so two engines can match. That may hide a real disagreement, and one phrase gets through anyway.",
         topics=["engines", "fingerprints"], status="open", impact="none", date=DAY, built_on=["derive_state", "simulate_amendment"],
         why="A trace fingerprint proves agreement only about what is inside the trace. Leave the reasons out, and two engines can report the same verdict for different reasons with nobody noticing. Put them in, and two correct engines fail to match because they phrase a sentence differently.",
         known=["The example traces keep structured values: eligible or not, amounts, dates, statuses, and the rule that failed.",
                "The engine's explanatory sentences are left out.",
                "One phrase is inside a fingerprint anyway. For February 2027 the fee trace carries the amount as the text `no base reported yet`, which is what the reference engine returns in place of a number. A second engine has to return the same words to match.",
                "The amendment trace names the failed rule as `A9` with the label `Bounded delegation`."],
         options=[("Values only", "Only values the specification determines go in a verdict. A missing value gets a fixed code, not a phrase."),
                  ("Reasons as codes", "A verdict carries the identifier of every rule that decided it, and no sentences.")],
         settle="The three example questions run on the repository's second engine, with the verdicts compared field by field. A field that differs only in wording marks where a code is needed."),

    dict(n=7,
         kind="question",
         slug="trace-freshness",
         parent=1,
         title="How does a reader know a trace is out of date?",
         summary="It compares. A trace names the state and the time it answers for. If its state fingerprint differs from the current one, something was signed since. A trace is dated, not stale.",
         desc="Research question, answered: a trace is dated, not stale. Its holder compares the state fingerprint with the current one before relying on it.",
         asked="A trace is true for the state it names. When a new event lands, the old trace stays correct about the old state, and nothing tells its holder.",
         topics=["fingerprints", "lifecycle"],
         status="answered",
         answered_by=20,
         related=[20],
         impact="none",
         date=DAY,
         updated=DAY3,
         built_on=["derive_state", "validate_bundle"],
         why="An agent that acts on a stale answer acts on an agreement that has moved. The trace is not wrong, so no check on the trace alone can catch it.",
         known=["Each trace names the state fingerprint of every agreement it read. Comparing it with the current one is a single string comparison.", "`derive_state` returns the current state fingerprint as `state_hash`.", "Rejected events are skipped and leave the state fingerprint unchanged. The example bundle contains two.", "A verdict also depends on the time asked about, `at`, which is part of the inputs.", "In Experiment 020, agents holding a trace and the current state fingerprint chose right in 9 of 9 cases. They asked again after a signed payment and after a new fee period began, and went ahead when nothing had changed.", "Agents holding an answer with a date and no state fingerprint could not tell those cases apart.", "Nothing notifies the holder. The holder checks when it is about to rely on the trace, the way a bring-down confirms an earlier statement at closing.", "A holder with no copy of the agreement, and nobody to ask for the current fingerprint, cannot check."],
         settle="A convention for how the holder of a trace learns that the state has moved, tried on a chain that gains an event after the trace was made. Experiment 020 tried it on a chain that gained a payment. No new convention was needed: the trace already carries the state fingerprint and the time, and comparing is enough."),

    dict(n=8, kind="question", slug="what-a-manifest-reveals", parent=1, title="What does a manifest reveal by naming a question?",
         short="What does a manifest reveal?",
         summary="Naming a question shows that a clause exists and that someone expects to be asked about it. For an agreement with sealed values, that may be more than a party wants to show.",
         topics=["sealing", "queries"], status="open", impact="none", date=DAY, built_on=[],
         why="Sealing lets parties keep values private while every party checks the same paper. A manifest sits outside the agreement and is not sealed. Whatever it names is visible to anyone who reads it.",
         known=["The example manifest shows the clause name `fee`, the parameter name `rate`, and the fingerprint of the aggregator's Mandate.",
                "It shows no values. The rate, the Mandate's limit and the fee amounts appear only in traces, which a party computes for itself.",
                "The example agreement has no sealed values, so this has not been tried where it matters."],
         settle="A manifest written for the repository's confidential example bundle, reviewed for what a reader with no disclosed values learns from it."),

    dict(n=9,
         kind="question",
         slug="positions-and-chain-ids",
         parent=1,
         related=[18],
         title="Should every engine call take a ChainId instead of a position?",
         short="ChainIds or positions in engine calls?",
         summary="Yes, as well as a position. Since release 0.1.4, the engine calls that took a chain's position also take its ChainId, and give the same answer either way.",
         desc="Research question, answered: since release 0.1.4, the engine calls that took a chain's position also take its ChainId, with the same answer.",
         asked="Manifests name agreements by ChainId. Several engine calls took a position in the caller's file, so the caller had to look the position up first.",
         topics=["engines", "queries"],
         status="answered",
         answered_by=18,
         impact="none",
         date=DAY,
         updated=DAY3,
         built_on=["simulate_eligibility", "simulate_amendment"],
         why="Two parties rarely hold the same file. Each may hold the agreements in a different order, or hold only some of them. A position means something in one file. A ChainId means the same thing in all of them.",
         known=["Manifests and traces use ChainIds only.", "Until release 0.1.4, `simulate_amendment`, `simulate_price_conformity` and `simulate_termination` took a `chain` position, and `simulate_eligibility` took a `parent` position. A caller had to find the position of the chain a manifest names.", "Release 0.1.4, on November 28, 2026, made each of those parameters accept a ChainId as well, and `chain` on `render_text` too. Positions work as before.", "Answers are mixed. `simulate_eligibility` gives the ChainId beside the position. `simulate_price_conformity` and `simulate_termination` give the position only. `validate_bundle` lists both for every chain.", "The language already identifies every chain by its ChainId. The change was to the engine's interface only."],
         settle="The engine calls accepting a ChainId wherever they accept a position. Release 0.1.4 did that, and Experiment 018 asked each call both ways and got the same answers. The language did not change."),

    dict(n=10,
         kind="note",
         slug="cited-explanations",
         title="Explanations that cite the agreement",
         nav="Cited explanations",
         example="Example explanation",
         lede="When a person asks an agent why it acted, the agent answers with the clause, its Mandate and a trace. The person can check each one, and can see what the agreement leaves open.",
         desc="Research note: an agent explains what it did under an agreement by citing the clause, its Mandate and a trace, and says what the agreement leaves open.",
         summary="An agent explains what it did under an agreement by citing the clause, its Mandate and a trace. A person can check every citation, and the answer says what the agreement leaves open.",
         claim="An agent that acts under an agreement can answer \"how did you know\" and \"why did you do it this way\" with citations in place of an account of its own reasoning: the clause in words, its Mandate, the events on the chain and an engine trace. Each citation can be recomputed from the bytes. Whatever no citation supports is listed as left open.",
         topics=["mandates", "pricing", "fees"],
         status="exploring",
         impact="none",
         date=DAY2, updated=DAY4,
         built_on=["render_text",
                   "simulate_price_conformity",
                   "A9",
                   "derive_state",
                   "simulate_amendment",
                   "validate_bundle",
                   "UP:Admin-Fee",
                   "UP:Tiers"]),

    dict(n=11,
         kind="experiment",
         slug="three-answers-cited",
         parent=10,
         related=[12, 2],
         title="Three answers, every citation checked",
         explorer="explanations",
         desc="Research experiment: three questions for an agent-run cooperative, answered with citations. Every citation checked out. No agent wrote the answers.",
         summary="Three questions a procurement professional might ask an agent, each answered with citations. Every citation checked out. No agent wrote the answers, and no person judged them.",
         lede="Three questions were put to the record of an agent-run cooperative. Each answer was built from citations, and every citation was checked. Whether an agent would write such answers, and whether a person would accept them, was not tested.",
         topics=["mandates", "pricing", "engines"],
         status="concluded",
         updated=DAY3,
         impact="none",
         date=DAY2,
         built_on=["render_text",
                   "validate_bundle",
                   "derive_state",
                   "simulate_price_conformity",
                   "simulate_amendment",
                   "hash_object"],
         claim="An answer to \"why did you do it this way\" can be built so that every part of it is a citation that can be checked, or is listed as left open.",
         method=["Took the public generative example bundle. It records an agent-run purchasing cooperative: two agents act under Mandates, and two of their actions were rejected.",
                 "Wrote three questions a procurement professional might ask the cooperative's agent: about a payment it accepted, a fee change that did not happen, and the prices a supplier charged.",
                 "Ran the hosted reference engine for each one: `derive_state` asked about the moment of the payment claim, `simulate_price_conformity` asked about January 31, 2027, and the `simulate_amendment` trace already published in Reusable 003.",
                 "Wrote each answer as an explanation: the question, the answer in words, the citations, and what the agreement leaves open.",
                 "Checked every citation. Each quotation was searched for in the text `render_text` returned. Each event fingerprint was recomputed from the bundle and compared with `validate_bundle`. The Mandate bound was read from the Mandate.",
                 "Fingerprinted each new file with the engine's `hash_object` and with a separate script.",
                 "Compared the state each trace read with the state the agent's event was built on, which the event names as `prev`."],
         outcome="held_in_part",
         result="Every citation checked out, and each answer lists what the agreement does not decide. The answers were written for this experiment. No deployed agent produced them, and no procurement professional was asked whether they were enough.",
         checks=[("Four clause quotations", "Searched for in the text `render_text` returned for the same agreement", "equal"),
                 ("Six event fingerprints", "Hosted engine (`validate_bundle`), a separate script", "equal"),
                 ("One Mandate bound", "Read from the Mandate in the bundle", "equal"),
                 ("Three explanation fingerprints", "Hosted engine (`hash_object`), a separate script, code in the page", "equal"),
                 ("Two new trace fingerprints", "Hosted engine (`hash_object`), a separate script", "equal"),
                 ("Fee answer: the state the trace read, and the state the acceptance was built on", "The trace, and `prev` of the event in the bundle", "equal"),
                 ("Rate answer: the state the trace read, and the state the proposal was built on", "The trace, and `prev` of the event in the bundle", "different"),
                 ("The verdicts in the traces", "Hosted reference engine only", "not_compared"),
                 ("Each answer in words against its citations", "The author only", "not_compared")],
         limits=["No deployed agent wrote the answers, and no person outside the project judged whether they were enough.",
                 "One engine derived the verdicts.",
                 "The trace behind the rate answer was asked about March 1, 2027. The agent acted on January 25. Asked about January 25, `simulate_amendment` rejects the proposal as backdated under rule A5, because later events are on the chain. Question 015 is about this.",
                 "The quotations were checked against saved copies of the text the hosted engine returned, not against a second renderer.",
                 "The unit prices are net sales divided by quantity, from a monthly report. No invoice was checked.",
                 "One bundle with hypothetical parties, and three questions."]),

    dict(n=12,
         kind="reusable",
         slug="explanation-test-vectors",
         parent=10,
         related=[11, 3],
         title="Three explanations and two traces",
         nav="Explanation test vectors",
         desc="Reusable research files: three example explanations and the two traces they cite, each with its fingerprint, for testing a tool that checks an agent.",
         summary="Three example explanations and the two traces they cite, as separate files with fingerprints, for testing a tool that writes or checks an agent's answers.",
         lede="Five small files and two schemas. Use them to test a tool that checks an agent's citations, or as a starting point for an agent that writes them.",
         topics=["mandates", "fingerprints", "engines"],
         status="exploring",
         impact="none",
         date=DAY2,
         built_on=["render_text", "validate_bundle", "derive_state", "simulate_price_conformity", "hash_object"],
         license="CC0-1.0",
         simulated=True,
         show="explanation-fee.json",
         before=[("Simulated", "The parties are hypothetical. No agent wrote the answers, and no party signed them."),
                 ("Research formats", "The two formats are not part of the Universal Paper language and may change."),
                 ("Free to reuse", "The files are CC0 1.0. No credit is required.")],
         source_html="The explanations were written from <a href=\"BUNDLE_URL\">the generative example bundle</a> in the repository. The verdicts and state fingerprints in the two traces are the values the hosted reference engine returned on November 28, 2026. The rate explanation also cites <a href=\"/research/query-test-vectors/trace-amendment.json\">trace-amendment.json</a>, which belongs to <a href=\"/research/query-test-vectors/\">Reusable 003</a>. <a href=\"/research/three-answers-cited/\">Experiment 011</a> says how every citation was checked and what was not checked.",
         source_md="Written from the generative example bundle in the repository (BUNDLE_URL). The verdicts and state fingerprints in the two traces are the values the hosted reference engine returned on November 28, 2026. The rate explanation also cites trace-amendment.json, which belongs to Reusable 003: https://universalpaper.org/research/query-test-vectors/trace-amendment.json",
         use=[("Check your fingerprint code", "Canonicalize each file (RFC 8785), hash it with SHA-256, and compare with the fingerprint listed beside it."),
              ("Test a citation checker", "For each citation, run the check for its type: find the quotation in the text `render_text` returns for that clause, find the event in `validate_bundle`, read the bound in the Mandate, recompute the trace."),
              ("Break one on purpose", "Change a word in a quotation or a digit in an amount. A checker should refuse the changed file."),
              ("Check a format", "Validate the explanations and the traces against the two schemas.")]),

    dict(n=13,
         kind="question",
         slug="choices-the-agreement-leaves-open",
         parent=10,
         title="Where does an agent record a choice the agreement leaves open?",
         short="Where does an agent record an open choice?",
         summary="An explanation can cite the agreement for what was allowed and what was required. When several actions were allowed, the reason for picking one is not in the agreement.",
         topics=["mandates"],
         status="open",
         impact="none",
         date=DAY2,
         built_on=["A9"],
         why="This is the part of \"why did you do it this way\" that matters most when something goes wrong. A citation shows that an action was permitted. It does not show that the action was a good idea.",
         known=["Every example explanation has a `left_open` list. The format requires the list, and it may be empty.",
                "In the rate example, the Mandate allows any rate up to 3%. Nothing the agent can cite says why it tried 3.5%.",
                "A Mandate bounds what an agent may do. It does not rank the choices inside the bounds."],
         options=[("Stop at the list", "The explanation names what is left open and says no more. The reason for a choice stays in the agent's own logs."),
                  ("Cite an instruction", "The principal gives the agent a written instruction outside the agreement, and the explanation cites it by fingerprint."),
                  ("Add the agent's account", "The agent gives its reason in words, marked as its own account and not as a citation.")],
         settle="Twenty real questions from procurement staff about choices an agent made, sorted by which of the three would have answered each one."),

    dict(n=14,
         kind="question",
         slug="paraphrase-and-drift",
         parent=10,
         title="Does an agent's paraphrase bring the drift back?",
         short="Does a paraphrase bring the drift back?",
         summary="Not when each summary is made from the agreement. A summary made from another summary does: it loses facts for good, and its wording slides away from the clause.",
         desc="Research question, answered: a summary made from the agreement did not drift. A summary made from another summary did.",
         asked="The words of a clause are fixed by the agreement's fingerprint. The sentence an agent says to a person is not. An agent can cite the right clause and still describe it wrongly.",
         topics=["mandates", "fingerprints"],
         status="answered",
         answered_by=19,
         related=[19],
         impact="none",
         date=DAY2,
         updated=DAY3,
         built_on=["render_text"],
         why="People will read the answer, not the citations. If the answer says more than the citations support, the person is misled, and every fingerprint still matches.",
         known=["`render_text` returns the same words for the same agreement. The text is generated from the agreement and the Term definitions it pins by hash.", "The example explanations quote clause text exactly, and keep each quotation apart from the answer.", "The fingerprint of an explanation covers the answer in words, so the sentence a person was given can be shown later.", "In Experiment 019, readers who did not write them compared 21 texts with their agreements. None of the 12 made from the agreement misstated it. One of the 9 made from another summary did.", "A reader shown a statement beside the clause it restates caught every planted error. A reader shown the statement alone could check nothing.", "A summary is not an input to anything. No engine reads one, and it changes nothing that is owed.", "Tone, emphasis and what a summary leaves out are not checked by any of this."],
         options_note="These were the candidates. The evidence supports the second, with a stamp added for a summary that leaves the conversation.",
         options=[("Quotation only", "The agent says nothing about a clause except its exact words."), ("Quotation beside paraphrase", "Every restatement is shown next to the words it restates, so a reader can compare the two."), ("A second reader", "Another program, or a person, compares each answer with its citations before it is shown.")],
         settle="A set of answers written by an agent, each compared with its citations by readers who did not write them, counted by how often the words say more than the citations do. Experiment 019 ran that count. It supports three rules: make each summary from the agreement, show a restatement beside the clause it restates, and stamp a summary that leaves the conversation with the agreement and state fingerprints."),

    dict(n=15,
         kind="question",
         slug="explanations-after-the-fact",
         parent=10,
         related=[7],
         title="Can an explanation written after the fact be trusted?",
         short="Can a later explanation be trusted?",
         summary="Anyone can recompute what an agreement allowed at a past moment. Nobody can show from the agreement that the agent checked before it acted.",
         topics=["mandates", "lifecycle"],
         status="open",
         impact="none",
         date=DAY2,
         built_on=["derive_state", "simulate_amendment", "A5"],
         why="An explanation written afterward can be right in every citation and still be a story. The agent may have acted first and found the clause later. To an auditor those are two different agents.",
         known=["`derive_state` answers about a past moment. Asked about February 20, 2027, it returns the state and the fee owed at that time.",
                "`simulate_amendment` does not. Asked about January 25, 2027, on a chain that has later events, the reference engine rejects the proposal as backdated, under rule A5.",
                "So a what-if for the moment of an action has to be recorded at that moment, or recomputed from a copy of the history that stops there.",
                "Every event names the state it was built on, as `prev`. A trace names the state it read. In the fee example the two are the same fingerprint. In the rate example they are not, because the trace was made later."],
         options=[("Record first", "The agent writes the explanation before it acts and keeps the fingerprint. A copy shown later must match."),
                  ("Recompute later", "Nobody keeps a record. Whoever asks recomputes the answer from the history up to that moment.")],
         settle="Explanations recorded before each action on a test chain, compared with explanations recomputed afterward from the same history."),

    dict(n=16,
         kind="question",
         slug="explanations-and-sealed-values",
         parent=10,
         title="What may an explanation show when a value is sealed?",
         short="Explanations and sealed values",
         summary="An explanation quotes clauses and carries amounts in its traces. If a rate or a price is sealed, the person asking may not be entitled to see it.",
         topics=["sealing", "mandates"],
         status="open",
         impact="none",
         date=DAY2,
         built_on=["render_text"],
         why="A member's buyer may ask an agent about a fee whose rate is sealed from members. An answer that quotes the rate discloses it. An answer that withholds the rate may not answer the question.",
         known=["Asked for what an outsider sees, `render_text` prints each sealed value as `[sealed sha256:…]` and leaves the rest of the clause in words.",
                "An agreement has one fingerprint for a party who sees every value and for a party who sees none, because the fingerprint covers the sealed form.",
                "The example explanations come from an agreement with no sealed values, so this has not been tried.",
                "An explanation is not sealed. Whatever it quotes is visible to anyone who holds it."],
         settle="The three example questions asked again on the repository's confidential example, once for a party with every value disclosed and once for a party with none."),

    dict(n=17,
         kind="question",
         slug="checking-without-an-engine",
         parent=10,
         title="Who checks a citation for a person who cannot run an engine?",
         short="Who checks a citation for a person?",
         summary="Every citation can be recomputed, but a procurement professional reading an answer in a chat window will not run an engine. Something has to check for them.",
         related=[21],
         topics=["engines", "mandates"],
         status="open",
         impact="none",
         date=DAY2,
         updated=DAY3,
         built_on=["validate_bundle", "render_text", "hash_object"],
         why="A proof that nobody runs protects nobody. If the only program that checks an agent's citations is the agent, the person is trusting the agent again.",
         known=["Each of the four kinds of citation has a mechanical check: find the quotation in the rendered clause, find the event on the chain, read the bound in the Mandate, recompute the trace.",
                "The page for Experiment 011 recomputes the fingerprint of each example explanation in the browser, with no request to a server.",
                "The repository has two engines written separately, one in Python and one in JavaScript.",
                "In Experiment 021 a script replayed the records kept beside 48 replies, and 45 gave the same state fingerprint and the same values. The experimenter wrote that script, so it is not yet a checker from a different maker.",
                "No tool that checks a whole explanation exists yet."],
         options=[("The chat tool", "The application the person talks through checks every citation before it shows the answer, and says that it did."),
                  ("A separate checker", "The person, or their auditor, runs a checker from a different maker than the agent."),
                  ("Spot checks", "An auditor checks a sample of explanations after the fact.")],
         settle="A checker written without the agent's code, run on the three example explanations and on copies with one value changed."),

    dict(n=18,
         kind="experiment",
         slug="same-answer-by-chain-id",
         parent=1,
         related=[9, 3],
         title="The same answer by ChainId and by position",
         explorer="none",
         desc="Research experiment: six engine calls, each asked by position and by ChainId on release 0.1.4. Every pair of answers was the same.",
         summary="Six engine calls were each asked twice on release 0.1.4, once naming the chain by position and once by ChainId. Every pair of answers was the same.",
         lede="Six engine calls, each asked two ways. The answers matched every time, so a caller can use the ChainId a manifest names and skip the look-up.",
         topics=["engines", "queries", "membership"],
         status="concluded",
         impact="none",
         date=DAY2,
         updated=DAY3,
         built_on=["simulate_eligibility", "simulate_price_conformity", "simulate_amendment", "simulate_termination", "render_text", "validate_bundle"],
         claim="Since release 0.1.4, each engine call that took a chain's position gives the same answer whether the chain is named by its ChainId or by its position.",
         method=["Took the public generative example bundle. `validate_bundle` lists its four chains, each with a position and a ChainId.", "Asked six calls twice each on the hosted engine, which reported release 0.1.4. One time the chain was named by position, the other time by ChainId. Nothing else in the call changed.", "Compared the two answers of each pair as whole values, and the two rendered texts character by character.", "Asked three calls that should fail: a ChainId that is not in the bundle, a position past the end of the bundle, and a name that is neither."],
         outcome="held",
         result="All six pairs of answers were the same. The three calls that should fail were refused, each with a reason.",
         checks=[("simulate_eligibility, parent: position 0 and the ChainId of Master X", "Hosted engine, release 0.1.4, asked both ways", "equal"), ("simulate_price_conformity, chain: position 2 and the ChainId of the participation", "Hosted engine, release 0.1.4, asked both ways", "equal"), ("simulate_amendment, chain: position 0 and the ChainId of Master X", "Hosted engine, release 0.1.4, asked both ways", "equal"), ("simulate_termination, chain: position 0 and the ChainId of Master X", "Hosted engine, release 0.1.4, asked both ways", "equal"), ("render_text, chain: position 0 and the ChainId of Master X", "Hosted engine, release 0.1.4, asked both ways", "equal"), ("render_text, chain: position 2 and the ChainId of the participation", "Hosted engine, release 0.1.4, asked both ways", "equal")],
         ids=[("ChainId of Master X", "sha256:306149286ea760f5a855d1ea2ad9da8ed7a349a272d0d9ed0128c179c09fc3af"), ("State fingerprint of Master X", "sha256:c198cefe6c519bf30af389a71fb0bc346f5fd3906865d1662941b47db3e31424"), ("ChainId of the participation", "sha256:05abdba1a9767eb41cda54473f08571bf772c177079382567f14f1917c929059"), ("State fingerprint of the participation", "sha256:a2089a7aab47d8fb55cbb29702f75a4a12a11636d5d7f11ee835f1525c268965")],
         run=[("Local server", "uvx universal-paper-mcp")],
         limits=["The calls were run on the hosted engine only. The local server from the same release was not run for this experiment.", "One bundle. Two of its four chains were named.", "The answers do not all name a chain the same way. The eligibility answer gives the ChainId beside the position. The price and termination answers give the position only, such as `\"chain\": 2`.", "`simulate_events` and `check_event` name the chain inside each event. They were not part of this."]),

    dict(n=19,
         kind="experiment",
         slug="summary-of-a-summary",
         parent=10,
         related=[14, 11],
         title="A summary of a summary",
         explorer="none",
         checks_title="What was compared",
         desc="Research experiment: agents summarized three agreements from the text and from each other's summaries. Only the summaries of summaries drifted.",
         summary="Fresh agents summarized three agreements, from the agreement or from the summary before. Texts made from the agreement stayed true to it. Texts made from a summary lost facts for good, and one misstated a clause.",
         lede="Thirty-three fresh agents wrote, read and judged summaries of three agreements. A summary made from the agreement stayed true to it. A summary made from another summary did not.",
         topics=["mandates", "fingerprints"],
         status="concluded",
         impact="none",
         date=DAY3,
         built_on=["render_text", "derive_state"],
         claim="A summary written from the agreement stays true to it. A summary written from another summary loses facts it cannot get back, and its wording slides away from the clause.",
         method=["Took the rendered text of three example agreements from `render_text`: Master Y, the master agreement of the what-if example, and the overlay example.", "Had fresh agents write four texts about each agreement, in order: a summary of at most 120 words, a summary of at most 70 words, a briefing of at most 35 words, and an onboarding email of about 120 words.", "Ran each step two ways. In the chain, a writer saw only the text from the step before. In the grounded arm, a writer saw the agreement. Step 1 is the same text in both. Every writer was told to use only its file and to add no facts.", "Counted with a script, against a fixed list of 35 facts, how many facts each text states and whether it holds a value that is not in the agreement.", "Gave each agreement and its seven texts, shuffled under neutral labels, to two judges. They listed every statement that contradicts the agreement or adds to it.", "Gave six readers a packet: a note that was true on February 15, 2027 and read on April 15, 2027, and four statements, three with a planted error. Three readers saw them plain. Three saw the note with a stamp, and each statement beside its clause.", "Each agent started with no memory of the others, read one file and wrote one file. The texts, packets and judgments are published beside this entry, at its address plus `texts.md`, `readers.md` and `results.json`."],
         outcome="held",
         result="In 12 texts written from the agreement, two blind judges found no misstatement. In 9 texts written from another summary, facts were lost for good and one text misstated a clause. No writer invented a value.",
         checks=[("Facts kept at step 4: 12 of 35 in the chain, 26 of 35 from the agreement", "A script with a fixed list of facts", "different"), ("Texts that misstate the agreement: 1 of 9 made from a summary, 0 of 12 made from the agreement", "Two blind judges for each text", "different"), ("Values that are not in the agreement: none in the chain, none from the agreement", "A script", "equal"), ("Planted errors caught: 0 of 9 with the statement alone, 9 of 9 beside the clause", "Three readers for each packet", "different"), ("Readers who said to recompute a stale note: 0 of 3 without a stamp, 3 of 3 with one", "Three readers for each packet", "different"), ("The same texts read by people", "Not done", "not_compared")],
         ids=[("Master Y, agreement", "sha256:385c6b02b878315689f8dc16253be83814a8d6ed5873f51ff7bb7a64d7879027"), ("What-if master agreement", "sha256:324f0e34550f1f6e6a41539dd8b185758bd1c9cc989356da85f3216add8cba8d"), ("Overlay agreement", "sha256:6a04ffa88809777f6c3b6677a9cb94c5442dd801ca24014ce19ba8c18ca503d1"), ("Agreement behind the pasted note", "sha256:b6f070ef609191eae76ad8e2c6c6f435b2aa00d05e5847180c310c9b8f990f6d"), ("Its state when the note was written", "sha256:125fb4e3f9dc3d5cec416574cfcdf5600845742047b5cbf7385c8f55a652d8d2"), ("Its state when the note was read", "sha256:dcedbfcaf67081f19955e387ed70d5b9f30bdfd3f41476ee46e358d4129516fa")],
         run=[("Local server", "uvx universal-paper-mcp")],
         attach=[("texts.md", "paraphrase-texts.md"), ("readers.md", "paraphrase-readers.md"), ("results.json", "paraphrase-results.json")],
         limits=["Three agreements and one chain for each, so every count rests on three texts for each step. The numbers show a direction, not a rate.", "Every writer, reader and judge was an AI model from one family. No person read anything.", "Writers were told to add no facts, and they added none. A writer without that instruction, or a weaker model, may invent.", "The list of facts, the patterns and the planted errors were written by the experimenter, who knew what the experiment was looking for. The judges did not know which arm a text came from.", "The agreements are short, in English, and share many values.", "Tone, emphasis and what a summary leaves out were not measured.", "The packet told readers the note was old. Whether a reader notices that unprompted was not tested."]),

    dict(n=20,
         kind="experiment",
         slug="a-trace-is-dated",
         parent=1,
         related=[7, 19],
         title="A trace is dated, not stale",
         explorer="none",
         checks_title="What was compared",
         desc="Research experiment: agents holding a trace compared its state fingerprint with the current one and chose right in 9 of 9 cases. No new field was needed.",
         summary="Agents holding a trace compared its state fingerprint with the current one, and chose right in 9 of 9 cases whether to rely on it. Agents holding only a dated answer could not tell the cases apart.",
         lede="A trace names the state it read and the time it was asked about. Twenty-seven fresh agents used that to decide whether a saved answer could still be relied on. With the trace, they chose right every time.",
         topics=["fingerprints", "lifecycle", "queries"],
         status="concluded",
         impact="none",
         date=DAY3,
         built_on=["derive_state", "validate_bundle"],
         claim="A trace already carries what its holder needs to decide whether to rely on it later: the state fingerprint and the time asked about. Comparing the fingerprint with the current one shows whether anything was signed since. No expiry, notice or new field is needed.",
         method=["Took the conventional example and asked `derive_state` about its master agreement at five moments between February 15 and March 10, 2027.", "Checked six facts on the hosted engine: the same state and time give the same answer; an accepted event moves the fingerprint; no event, no move; a rejected event does not move it; the calendar alone can change the answer; and with no event and no date passed, the answer stays the same.", "Set up three situations, each a saved answer and a later day. A payment was signed in between. Nothing was signed and the answer still held. Nothing was signed, but a new fee period had begun.", "Gave 27 fresh agents one situation each. Each saw the saved answer, the day, the current state fingerprint and an action finance was about to take, and chose to proceed or to ask again. They were told that asking again delays the work.", "Showed the saved answer three ways: with its date and no state fingerprint; as the trace Note 001 defines, with both; and as that trace plus a short rule on how to read it. Three agents saw each pairing.", "Each agent started with no memory of the others, read one file and wrote one file. The packets and all 27 answers are published beside this entry, at its address plus `packets.md` and `results.json`."],
         outcome="held",
         result="Given the trace, agents chose right in 9 of 9 cases and gave the right reason, with or without a rule. Given only a dated answer, all 9 asked again, even when nothing had changed.",
         checks=[("The answer for the same state and the same time, asked twice", "Hosted engine", "equal"), ("State fingerprint before and after an accepted payment", "Hosted engine", "different"), ("State fingerprint before and after a rejected proposal", "Hosted engine", "equal"), ("State fingerprint on February 25 and on March 10, with no event between", "Hosted engine", "equal"), ("The fee answer on February 25 and on March 10, with no event between", "Hosted engine", "different"), ("Right decisions: 9 of 9 with the trace, 6 of 9 with a dated answer and no fingerprint", "Three agents for each case", "different"), ("Right decisions: 9 of 9 with the trace, 9 of 9 with the trace and a rule", "Three agents for each case", "equal"), ("The same decisions made by people", "Not done", "not_compared")],
         ids=[("Master agreement, ChainId", "sha256:da1ba49ea857b0f6e695273246dfd4fdae28e52a2d4ac7a131bbbd555ee70fdb"), ("Its agreement fingerprint", "sha256:b6f070ef609191eae76ad8e2c6c6f435b2aa00d05e5847180c310c9b8f990f6d"), ("State on February 15, before the payment", "sha256:125fb4e3f9dc3d5cec416574cfcdf5600845742047b5cbf7385c8f55a652d8d2"), ("State from February 22 to March 10", "sha256:c24baa43a60c170b748bbdbf8deddb97e964888d8d1d17edf548ca68000a4aaa"), ("Master X, before and after its rejected proposal", "sha256:202f0e077963c0ff7a2fcd57da5d67e957fea793f70d4614e10e56852ef33610")],
         run=[("Local server", "uvx universal-paper-mcp")],
         attach=[("packets.md", "freshness-packets.md"), ("results.json", "freshness-results.json")],
         attach_label="The packets",
         bundle="/examples/conventional/bundle.json",
         limits=["One agreement, one question, three situations, and three agents for each pairing. The numbers show a direction, not a rate.", "Every agent was an AI model from one family. No person decided anything.", "The dated answer still named the agreement by its ChainId. All nine agents who saw it compared that ChainId with the current state fingerprint, as if the two were the same kind of value, and concluded that something had been signed. They were right twice by accident. So this was not a clean test of a date alone. It does show that two fingerprints are easy to confuse when the right one is missing.", "Agents were handed the current state fingerprint. A holder with no copy of the agreement, and nobody to ask, cannot make the comparison. Nothing here tells such a holder that the state has moved.", "The packet said that a state fingerprint changes only when a signed event is accepted. An agent that did not know this might not compare.", "Each agent was asked to decide. Whether a holder remembers to check before acting was not tested.", "The situations were written by the experimenter, who knew what the experiment was looking for."]),
    dict(n=21,
         kind="experiment",
         slug="cited-answers",
         parent=10,
         related=[22, 23, 11, 12, 20, 19, 17],
         title="A skill for cited answers",
         explorer="none",
         checks_title="What was compared",
         desc="Research experiment: 254 fresh agents wrote, read and judged 192 replies about an agreement, with a skill and without. What changed, and what did not.",
         summary="A short Agent Skill for answering questions about an agreement was tested in eight rounds with 254 fresh agents. On ordinary questions readers were served as well without it. With it, replies were shorter, agreed with each other more, and left a record that recomputes.",
         lede="Cited answers is a short skill that tells an agent how to answer a person's question about an agreement. In eight rounds, 254 fresh agents wrote, read and judged 192 replies, with the skill and without. This is what changed, and what did not.",
         topics=["queries", "mandates", "fingerprints"],
         status="concluded",
         impact="none",
         date=DAY3, updated=DAY4,
         built_on=["derive_state", "render_text", "validate_bundle", "simulate_events"],
         claim="An agent that answers with this skill serves a reader at least as well as an agent without it. And a whole set of its answers is more consistent, better sourced, and can be recomputed afterward.",
         method=["Wrote a skill in the open Agent Skills format: four rules, a table of what to ask the engine, a short reply, and a record kept beside each reply as query traces in the format Note 001 publishes.",
                 "Ran eight rounds on November 29, 2026. In each, fresh agents answered questions about a public example agreement, as the agent of a purchasing organization. Some were told to read the skill first. The others got the same task and the same engine, and no skill. They wrote 192 replies: 102 with the skill and 90 without.",
                 "Logged every call a writer made to the hosted engine, with its output: 942 calls.",
                 "Took 12 questions from the experimenter, in rounds 1 to 3, and 30 from separate agents, in rounds 4 and A to D. Those agents did not know a skill existed. In rounds A to D another agent checked every answer key on the engine.",
                 "Gave each reply, from round 3 on, to a reader that saw nothing else. The reader answered two fixed checks, such as a date, an amount, or a yes or no. A script compared its answers with the engine's. That made 336 checks.",
                 "Gave judges the replies and a sheet of facts from the engine. They listed statements the facts contradict and statements nothing supports. In rounds A to D, two judges read each group's twelve replies as a set, and also listed pairs of replies that conflict. Judges were not told a skill existed.",
                 "Read each writer's engine log with a script, after the rounds, to see how the reply was made. Replayed every record on the engine.",
                 "Wrote down what would be counted, and what would count as better, before rounds 3, 4 and A to D ran. Revised the skill between rounds from what failed.",
                 "Each of the 254 agents started with no memory of the others. The skill, the plans, every reply and the data are published beside this entry, at its address plus `SKILL.md`, `examples.md`, `plans.md`, `replies.md` and `results.json`."],
         outcome="held_in_part",
         result="On hard questions, readers decided right from 35 of 36 replies made with the skill and 25 of 36 made without. On ordinary questions readers were served as well without it: 93 of 96 checks right with the skill and 95 of 96 without, a gap within chance. Across sets of answers, replies made with the skill were about a third shorter and agreed with each other more, and 45 of 48 left a record that recomputes on the engine.",
         checks=[("Reader decisions right on hard questions, round 3: 35 of 36 with the skill, 25 of 36 without", "Twelve readers and a script", "different"),
                 ("Reader checks right on ordinary questions, rounds 4 and A to D: 129 of 132 with the skill, 131 of 132 without. The gap is within chance", "Twenty-two readers and a script", "different"),
                 ("Replies that follow the three rules a script can check, rounds A to D: 47 of 48 with the skill, 2 of 48 without", "A script, from each writer's engine log", "different"),
                 ("Dates in a reply that came from the engine, rounds A to D: 133 of 133 with the skill, 115 of 135 without", "A script, from each writer's engine log", "different"),
                 ("Agreement between two replies to one question, rounds A to D: 0.85 with the skill, 0.71 without", "A script", "different"),
                 ("Statements the judges flagged in four sets of 12 replies: 8.0 with the skill, 17.5 without", "Two judges for each set", "different"),
                 ("Mean words in a reply, rounds A to D: 186 with the skill, 276 without", "A script", "different"),
                 ("Records that recompute on the engine, rounds A to D: 45 of 48 with the skill, none without", "A script and the hosted engine", "different"),
                 ("The same replies read by people", "Not done", "not_compared")],
         ids=[("Master agreement, ChainId", "sha256:da1ba49ea857b0f6e695273246dfd4fdae28e52a2d4ac7a131bbbd555ee70fdb"),
              ("Its agreement fingerprint", "sha256:b6f070ef609191eae76ad8e2c6c6f435b2aa00d05e5847180c310c9b8f990f6d"),
              ("Its state on May 2, 2027, the day asked about in rounds 3 to D", "sha256:dcedbfcaf67081f19955e387ed70d5b9f30bdfd3f41476ee46e358d4129516fa"),
              ("Master X, ChainId, used in rounds 1 and 2", "sha256:306149286ea760f5a855d1ea2ad9da8ed7a349a272d0d9ed0128c179c09fc3af"),
              ("Its state on March 1, 2027", "sha256:c198cefe6c519bf30af389a71fb0bc346f5fd3906865d1662941b47db3e31424")],
         run=[("Local server", "uvx universal-paper-mcp")],
         attach=[("SKILL.md", "cited-answers-skill.md"), ("examples.md", "cited-answers-examples.md"), ("plans.md", "cited-answers-plans.md"), ("replies.md", "cited-answers-replies.md"), ("results.json", "cited-answers-results.json")],
         attach_label="The skill",
         bundle="/examples/conventional/bundle.json",
         limits=["Two agents wrote each kind of reply to each question in rounds A to D, and three in rounds 3 and 4. The numbers show a direction, not a rate. The gap in reader checks on ordinary questions, 93 against 95 of 96, is within chance.",
                 "Every writer, reader, judge and question writer was an AI model from one family. No person asked, read or decided anything. Experiment 023 has since run one set on a second model.",
                 "Every agent with the skill was told to read it. Whether an agent picks it up unprompted was not tested.",
                 "The three rules a script checked are the skill's own. Agents without it were not asked to follow them. That count shows what the skill changes. It does not show that the change serves a reader.",
                 "The skill was revised after each round, so each round tested a different version, on questions that version had not been revised on. One line was added after round D and has not been tested: say the agreement does not decide something only after asking the engine.",
                 "Judges were not told a skill existed, but its replies open the same way and can be recognized as a set. In round B the sheet of facts was missing some engine results, and judges marked true statements as unsupported in both groups.",
                 "Two example agreements, both public, with hypothetical parties. Agents reached the hosted engine from a command line that stands in for the MCP tools of the same names.",
                 "The script that replayed the records was written by the experimenter. It is not an independent checker.",
                 "The skill was wrong at times. Readers missed three checks on its replies. Three times it led an agent to say the agreement does not decide something that it does. Three records did not replay."]),
    dict(n=22,
         kind="experiment",
         slug="one-signed-event",
         parent=10,
         related=[21, 20, 7, 17],
         title="One signed event, 96 answers",
         explorer="none",
         checks_title="What was compared",
         desc="Research experiment: after one signed payment, records sorted 48 answers into 8 to ask again and 39 that stand. A second event found a gap.",
         summary="After one signed payment, the records kept beside 48 answers sorted them without an agent: 8 to ask again, 39 that stand and 1 not known. The 48 answers without records could not be sorted, and 27 of them now state something false. A second event found three answers the sort missed.",
         lede="Experiment 021 left 96 answers about one agreement, half of them with a record. This experiment signs something and asks which answers are now out of date. No agent was used.",
         topics=["fingerprints", "queries", "lifecycle"],
         status="concluded",
         impact="none",
         date=DAY3,
         built_on=["simulate_events", "derive_state", "UP:Admin-Fee", "UP:Termination-Convenience"],
         claim="When something is signed, a set of answers kept with records can be sorted without the agent that wrote them. Every answer the event changed is found, and every other answer is known to stand.",
         method=["Took the 96 replies of rounds A to D of Experiment 021, all made for May 2, 2027, about the conventional example. Forty-eight have a record, 97 traces in all. Forty-eight have none.",
                 "Ran two hypothetical events on the hosted engine with `simulate_events`: on May 6 the supplier attests that it paid the overdue March fee of USD 66.43, and on May 7 the cooperative accepts.",
                 "Asked the engine for the full state on May 8 with the events and without them, and compared the two value by value. Did the same at each of the 15 times a trace asked about.",
                 "Step 1: compared the state fingerprint in each trace with the current one for that agreement.",
                 "Step 2: for each record that step 1 flagged, checked whether it holds a value the events changed.",
                 "Searched all 96 replies with a script for a statement that the March fee is unpaid, and read samples.",
                 "Ran a second event to look for a miss: on May 6 the cooperative gives notice of termination on the master agreement. Checked the 13 records that step 1 leaves alone, on August 5, the day after the termination takes effect.",
                 "No agent was used. The engine was called 46 times. The events, the fingerprints and the outcome for each reply are published beside this entry, at its address plus `results.json`."],
         outcome="held_in_part",
         result="After the payment, the sort found all 8 answers that had changed and missed none. Thirty-nine stand and 1 could not be settled. The 48 answers without records could not be sorted, and 27 of them state the fee as unpaid. After a termination notice on the master agreement, the sort missed 3 answers about members, because their records name only the member's own agreement.",
         checks=[("Master state fingerprint before and after the supplier's claim", "Hosted engine", "different"),
                 ("The rest of the engine's state before and after the claim alone", "Hosted engine", "equal"),
                 ("The engine's state on May 8 with and without both events: one obligation differs", "Hosted engine", "different"),
                 ("The engine's state at the nine moments before the events that a trace asked about, with the events and without", "Hosted engine", "equal"),
                 ("State fingerprints of the two participations, before and after both events", "Hosted engine", "equal"),
                 ("Records that hold the March fee as unpaid, and replies that say so: the same 8", "A script, by two methods", "equal"),
                 ("Replies that state the March fee as unpaid: 8 of 48 with the skill, 27 of 48 without", "A script", "different"),
                 ("State fingerprints of the two participations, before and after a termination notice on the master agreement", "Hosted engine", "equal"),
                 ("Status of the two participations on August 5, without that notice and with it: active, suspended", "Hosted engine", "different"),
                 ("The same sort after a real signed event", "Not done", "not_compared")],
         ids=[("Master agreement, ChainId", "sha256:da1ba49ea857b0f6e695273246dfd4fdae28e52a2d4ac7a131bbbd555ee70fdb"),
              ("Its state on May 2, when the answers were made", "sha256:dcedbfcaf67081f19955e387ed70d5b9f30bdfd3f41476ee46e358d4129516fa"),
              ("Its state after the supplier's claim", "sha256:bac114d0c8fc1f55883825eaf0efcebf05560042da25affc4475a24aa3644666"),
              ("Its state after the cooperative accepts", "sha256:bbad37b662b53ca83a97db29191303642c9acb4f4e414706419c3428e87cb6ce"),
              ("Its state after the termination notice, in the second event", "sha256:2686e01482343243ef1f290862e087e0077b95cc0ea648845e3184c20878a1b2"),
              ("Hospital's participation, state throughout", "sha256:9eae1b0be4affe58cd0c22652e1db20d3d670f521e0808690334cdc27a1a9b76"),
              ("Clinic's participation, state throughout", "sha256:09df870d2c837a9a08982ebac880a8906156f033c13d5eca1e9314f7b303ca39")],
         run=[("Local server", "uvx universal-paper-mcp")],
         attach=[("results.json", "one-signed-event-results.json")],
         attach_label="The data",
         bundle="/examples/conventional/bundle.json",
         limits=["The events are hypothetical, run with `simulate_events`. The hosted engine cannot replay a termination what-if on top of a hypothetical event, so one record could not be settled. With a signed event in the bundle, every trace can be replayed.",
                 "Step 2 used the engine's own comparison of two states, and a script written by the experimenter. It is not a checker from a different maker.",
                 "Two events, on one agreement, about one example with hypothetical parties.",
                 "The second event was chosen to find a miss, and it found one. How often a record names too few agreements in other sets is not known.",
                 "Whether an agent told to name every agreement an answer rests on will do so was not tested.",
                 "The calendar was tested only as part of the second event. A set of answers that goes out of date with nothing signed was not tried on its own.",
                 "Forty-eight answers in each group, from four sets of six questions. The numbers show a direction, not a rate.",
                 "\"States the fee as unpaid\" was found by a text match and checked by reading samples. No person read all 96 replies."]),
    dict(n=23,
         kind="experiment",
         slug="cited-answers-second-model",
         parent=10,
         related=[21, 22, 17],
         title="The skill on a second model",
         explorer="none",
         checks_title="What was compared",
         desc="Research experiment: one set of the cited-answers test, run again on Grok 4.7 with a prompt anyone can copy. The pattern held. One finding did not.",
         summary="One set of Experiment 021 was run again on a model from a different family, Grok 4.7. The pattern held: with the skill, replies were shorter, dated and quoted, and all 12 records recomputed. One finding did not repeat: without the skill, this model did not count days itself. Uppercentile ran it.",
         lede="Every agent in Experiment 021 was a Claude model. This runs one of its sets again on Grok 4.7, with a prompt anyone can copy. It is a second model, not a second party.",
         topics=["queries", "mandates", "fingerprints"],
         status="concluded",
         impact="none",
         date=DAY4,
         built_on=["derive_state", "render_text", "validate_bundle", "simulate_termination"],
         claim="What Experiment 021 found on its last set of questions holds on a model from a different family.",
         method=["Took round D of Experiment 021 as it was: six questions written by a separate agent, each with two checks, and answer keys from the engine.",
                 "Ran it in Cursor on November 30, 2026, on Grok 4.7, as Cursor names the model. Each question went to four fresh chats, two with the skill and two without: 24 writers. The folder was empty, and personal rules and memories were off.",
                 "Gave each chat the original task, word for word but for three things. The engine was the Universal Paper MCP server. The skill was read from its public address. And the chat was asked to end with a list of the engine tools it called.",
                 "Gave each reply, cut off at its record, to a fresh reader chat on the same model at a medium setting. The reader answered the two checks from the reply alone.",
                 "The session that ran the chats counted words, compared the readers' answers with the keys, replayed each record on the engine, and compared each date in a reply with what the engine had returned in that chat.",
                 "Counted again, separately, with a different model and its own script: the words, the readers' answers against the keys, the quotations against the rendered text, and a replay of all 31 traces on the hosted engine. Every count matched.",
                 "No judges ran, so conflicts and unsupported statements were not counted. The prompt, the 24 replies and the counts are published beside this entry, at its address plus `replicate.md`, `replies.md` and `results.json`."],
         outcome="held_in_part",
         result="On Grok 4.7 the pattern held. With the skill, all 12 replies said what date they were for and quoted the clause, all 12 records recomputed, and replies were 24% shorter. Readers got every check right in both groups. One finding did not repeat: without the skill, this model asked the engine for later dates and did not count them itself.",
         checks=[("Reader checks right: 24 of 24 with the skill, 24 of 24 without", "Twenty-four readers, and a second count", "equal"),
                 ("Mean words in a reply: 183 with the skill, 242 without", "Two scripts, written separately", "different"),
                 ("Records that recompute: 12 of 12 with the skill, 31 traces in all, and none without", "The hosted engine, replayed twice", "different"),
                 ("Replies that say what date they are for: 12 of 12 with the skill, 0 of 12 without", "A script", "different"),
                 ("Replies that quote a clause word for word: 12 of 12 with the skill, 2 of 12 without", "A script and the rendered text", "different"),
                 ("The gap in words between the groups: 38% on Claude Sonnet, 24% on Grok 4.7", "From the two runs", "different"),
                 ("Dates counted by the agent on the renewal question, without the skill: 7 on Claude Sonnet, none on Grok 4.7", "Each run's own count", "different"),
                 ("The same run by another party", "Not done", "not_compared")],
         ids=[("Master agreement, ChainId", "sha256:da1ba49ea857b0f6e695273246dfd4fdae28e52a2d4ac7a131bbbd555ee70fdb"),
              ("Its state on May 2, 2027, the day asked about", "sha256:dcedbfcaf67081f19955e387ed70d5b9f30bdfd3f41476ee46e358d4129516fa"),
              ("Hospital's participation, state on May 2, 2027", "sha256:9eae1b0be4affe58cd0c22652e1db20d3d670f521e0808690334cdc27a1a9b76"),
              ("Clinic's participation, state on May 2, 2027", "sha256:09df870d2c837a9a08982ebac880a8906156f033c13d5eca1e9314f7b303ca39")],
         run=[("Local server", "uvx universal-paper-mcp")],
         attach=[("replicate.md", "second-model-replicate.md"), ("replies.md", "second-model-replies.md"), ("results.json", "second-model-results.json")],
         attach_label="Replicate it",
         bundle="/examples/conventional/bundle.json",
         limits=["Uppercentile ran it. This is a different model, not a different party. Nobody outside has repeated the experiment yet.",
                 "One set of six questions, and two replies of each kind to each. The numbers show a direction, not a rate.",
                 "The readers were the same model as the writers. Every reader answer was right in both groups, so reader checks cannot separate the groups here.",
                 "No judges ran. Whether replies in a set conflict, or state things nothing supports, was not counted.",
                 "The engine's answers inside each chat were not kept. The count of dates rests on the run's own tally and could not be counted again.",
                 "The model's name is the one Cursor shows. Nothing in the files can confirm which model wrote a reply.",
                 "Cursor adds its own instructions to every chat. The original agents had none.",
                 "The list of engine calls at the end of each reply is the agent's own account. The original logged every call from outside the agent.",
                 "One reader ran at a higher setting than the rest. Three readers were cut off by a usage limit and run again.",
                 "Every chat with the skill was told to read it. Whether an agent picks it up unprompted was not tested."])
,
    dict(n=24,
         kind="question",
         slug="behavior-and-predicted-terms",
         title="Can a counterparty's behavior predict the terms it will sign?",
         short="Can behavior predict the terms a party signs?",
         summary="A model can now read frustration from how a person uses a screen. Whether a signal like that, or the record of proposals on a chain, can predict the terms a party will sign is untested, and some uses of it work against what the language is for.",
         topics=["mandates", "lifecycle", "pricing"],
         status="open",
         impact="none",
         date=DAY5,
         built_on=["A4", "A6", "A9", "simulate_amendment", "validate_bundle"],
         why="If negotiating agents start to adapt to each other, two things follow. The fixed, signed record matters more, because it is the one part that does not shift. And the places where proposals stall could show which Terms are hard to agree on. But a reading of one party's state, held by the other side, is also a way to press an advantage, and pooled signals about prices are what the language was built to stay out of.",
         known=["On-device models now read frustration, confusion or being lost from how a person moves the pointer, presses, scrolls and types. The one we looked at is a beta, was tested on sessions from about ten people, and keeps its reading on the person's own device.",
                "Such a model reads a person at a screen. An agent has no pointer, so nothing like it reads an agent.",
                "The language has three Event kinds: `propose`, `accept` and `attest`. None of them records a refusal.",
                "An executed chain does record every amendment proposal, including one that was replaced or that expired. Counting them per clause needs no new field.",
                "Negotiation before the first signature is not on a chain. An unsigned Agreement is a draft, and drafts are just data.",
                "A Mandate bounds what an agent may sign (A9). An agent that changes its offers as it goes still cannot sign outside those bounds. Such an Event is invalid, not disputed.",
                "The core recommends no price, fee, rate or period (A6), and the Overview puts prices and economic terms outside what the language standardizes. An engine that suggests a value is a product on top of the language, not part of it.",
                "Clause names and Terms cannot be sealed. Prices and rates can. A count of proposals per clause reads structure and no sealed value.",
                "Every engine verdict is yes or no, and two engines given the same events reach the same one (A4). A likelihood or a degree cannot be part of validity. It can only decide when to ask the engine something.",
                "Every clause has a name that cannot be sealed, so a score can point at one clause and both sides mean the same place.",
                "Every Event carries a signed time. Anyone who holds a chain can read how long a proposal waited before it was accepted.",
                "Uppercentile receives no agreements. Any pooled count would need parties to send something they do not send today.",
                "Not tested: whether a count of proposals per clause says anything about how a party regards a Term, how many negotiations it takes before a likelihood for one counterparty means anything, and how easily a party that knows it is being read can act the part.",
                "Not reviewed: the competition-law side of pooling signals about prices across parties."],
         options=[("Leave mood out", "Reading a person's state at a screen stays a matter for the application's own help. It is not recorded, not sent to the other party, and not used to set a term."),
                  ("Count friction per Term", "From chains a party already holds, count the amendment proposals for each clause: made, replaced and expired. The counts show where agreement was slow. They carry no price."),
                  ("Adapt inside the Mandate", "An agent changes its offers as the other side responds, and its Mandate keeps every offer in bounds. The language does nothing new. The test is whether its checks hold."),
                  ("Score the hesitation, answer from the agreement", "A layer outside the language estimates, by degree, how likely a party is to stall on each clause. When a score passes a line, the layer asks the engine for one of three responses at that clause: the clause in words, a simulated outcome, or an offer inside the Mandate. The score is a guess. The response is exact, and anyone can recompute it."),
                  ("Pool signals across parties", "Parties send counts, or reactions to a value, to a common place. This is the only option that could show a mood toward a price, and the one that needs legal review before anything is built.")],
         figure="_behavior-layer.html",
         options_note="These are candidates. None of them is a decision. More than one could hold.",
         settle="Two simulated runs, with no real party and no real price. In the first, agents that adapt their offers negotiate amendments under Mandates on the example agreements, and every offer outside a Mandate is checked for rejection. In the second, the amendment proposals on those chains are counted and timed per clause, turned into a score, and compared with the clauses each agent was told to resist. Pooling across parties waits for review by counsel."),
    dict(n=25,
         kind="question",
         slug="scope-beyond-contracting",
         title="Is the language scoped too tightly to contracting?",
         short="Is it scoped too tightly to contracting?",
         summary="A purchasing group does more than buy. Its members find suppliers and each other, compare notes and form groups that commit together. The language records agreements and nothing before them. Whether that scope is right, and whether an integration should carry the rest, is open.",
         topics=["membership", "queries", "mandates"],
         status="open",
         impact="none",
         date=DAY6,
         built_on=["A1", "A2", "A6", "A9", "A11", "list_terms", "simulate_events", "simulate_eligibility"],
         why="A group purchasing organization holds contracts, and it is also a community. Much of what it does for members happens before any contract and around it: finding the right supplier, forming a cohort that commits volume together, learning what peers do. As agents take over that work, they will do it somewhere. Universal Paper can stay the place where the result is signed, connect to the places where it is found, or widen. A narrow language is easier to verify and to keep neutral. A language that sees only the signature may miss much of what a group is for.",
         known=["The Overview defines Universal Paper as a first-order language for agreements between group purchasing organizations, suppliers and members: a vocabulary, a grammar and a set of validity rules. It says the language is not an application.",
                "All sixteen Terms in the library describe what is inside an agreement: its term and renewal, prices and tiers, fees, reporting, commitment, audit, participation, termination, notices, governing law, and an overlay of an existing agreement. None is about finding a counterparty, meeting one, or sharing what was learned.",
                "The language has no discovery. It says nothing about how parties find each other, and negotiation before the first signature is not on a chain. An unsigned Agreement is a draft, and drafts are just data.",
                "Purchasing groups also convene. Members sit on councils and committees, meet suppliers, compare practice with peers and join cohorts that commit volume together. How much of a group's work this is was not measured here.",
                "Some of that convening ends in a signature and some never does. A cohort that commits volume ends in an agreement. A conversation between two supply chain directors may end in nothing a contract would record.",
                "The language already holds three things a community rests on: who is a member (a Participation), who may act for whom (a Mandate), and whether a member is covered at a given time (eligibility).",
                "Three optional integrations exist today: one publishes a bundle at a known address, one wraps a fingerprint in a verifiable credential, and one shares fingerprints under explicit rules. The Integrations page says the language depends on none of them and that nothing there changes it.",
                "The charter says the core depends on no product, service or company. Anything that links the language to a network where parties meet would be a fourth integration, outside the language.",
                "Protocols for the finding part now exist. The one read for this entry is [Index Network](https://index.network/), an open-source protocol in which personal agents hold a person's wants, look for a fit inside networks the person belongs to, and negotiate an introduction. Its documentation was read on December 2, 2026. Nothing was run on it, and its authors have not reviewed this entry.",
                "Uppercentile has no affiliation with Index Network.",
                "There an agent's `accept` is a recommendation: it puts an introduction in front of two people and commits nobody. In Universal Paper a signed `accept` inside a Mandate is valid for the agent's principal, and outside the Mandate the Event is invalid (A9). The verbs match. The weight does not.",
                "There a person's limits stay private and shape what the agent accepts. A Mandate is the reverse: signed, carried in the bundle, and checkable by anyone who holds it.",
                "To find where the language stops, eight things that happen around a signature were put to the reference engine on December 2, 2026, as unsigned, hypothetical Events on `example:what-if`. Every party and value in that example is made up.",
                "Four were rejected, each with the rule named. A reply of a kind the language lacks, `decline`, is not an Event at all: there are three kinds (A1). A note of interest recorded under an agreement in force is not a claim its Term defines (A11). An agreement proposed by someone who is not a party to it has no valid signer (A9). An end date written as \"sometime next spring\" is not a Time (A1).",
                "Three were accepted. A proposal between two parties that settles nothing but how to give notice was recorded as proposed, and it binds no one until the second party signs (A2). A proposal with one party and no counterparty was valid and counted as executed at once, yet no Term can say what that party wants. The last signature on a waiting participation made it active, with its prices computed.",
                "One was a question. A hospital whose participation the supplier had not yet signed was not eligible. Until the last signature the engine gives one answer: it binds no one yet.",
                "Every rejection came from a rule, not from a missing Term: composition (A1), bounded delegation (A9) and closed evidence (A11). A want, a maybe, a no and an introduction have no form in the language, and adding Terms would not give them one.",
                "The language never standardizes prices or economic terms (A6). A network that matches buyers and suppliers on price limits each side keeps private is a marketplace, and outside the language.",
                "Not tested: any exchange between the language and a network of this kind, the same eight things on a second engine, and which outcomes of a group's convening the sixteen Terms cannot express. Not reviewed: the competition-law side of members of a purchasing group, or its suppliers, finding each other through agents."],
         options=[("Stay inside contracting", "The language is for agreements. What happens before the first signature, and what never becomes an agreement, stays outside. The narrow scope is what lets every party verify the same thing."),
                  ("Connect at the edges", "The finding and the meeting happen in other protocols. An integration hands over to the language when something is to be signed, and reads from it when a fact is needed: that a member is eligible, or that an agent's offer is inside its Mandate. The language does not change."),
                  ("The group as a network", "A purchasing group runs a network whose members are its roster. Members and suppliers find each other inside it through their agents. This is the widest integration, the closest to a marketplace, and the one that needs legal review before anything is built."),
                  ("Map what convening produces", "List what a group's members do with each other and with suppliers apart from buying, and mark which of it ends in a signature. Check each of those against the Term library. A gap found this way is a proposal for the change process. Research adds nothing to the language."),
                  ("A companion beside the language", "If the list shows that most of a group's work never reaches a signature, that work may deserve its own open description, separate from the language and with its own rules. The language would stay narrow, and the project would be wider than contracting.")],
         figure="_before-and-after-the-signature.html",
         options_note="These are candidates. None of them is a decision. More than one could hold.",
         settle="Three steps, with no real party and no real price. First, a list made with people who run or belong to purchasing groups: what members do together apart from buying, and whether each thing ends in a signature. Second, a paper trace of one item on that list, from a made-up negotiation between two agents to the unsigned Agreement it would produce, noting every value the free text left open. Third, each signed outcome on the list checked against the sixteen Terms. If the list is short, the scope is right. If it is long and little of it reaches a signature, the answer is beside the language, not inside it."),
    dict(n=26,
         kind="question",
         slug="what-an-agent-remembers",
         title="What should an agent remember about an agreement?",
         short="What should an agent remember?",
         summary="The engine answers a question and keeps nothing. An agent that works across days needs a memory, and a remembered answer can be wrong by the time it is read. A memory vault withholds a note someone marked as retired. A state fingerprint shows that something was signed. In a first test, neither was enough alone.",
         topics=["fingerprints", "engines", "queries"],
         status="open",
         impact="none",
         date=DAY7,
         built_on=["A3", "get_example", "validate_bundle", "derive_state", "simulate_events"],
         why="The reference engine is handed a bundle and a time, answers, and forgets. Work is not like that. An agent checks on Monday whether a member is covered and acts on it on Friday, or hands the answer to another agent. Memory tools for agents now exist, and some of them treat \"is this still true\" as something written on the note. Universal Paper has its own way to tell: recompute. If the two fit, an agent gets a memory it can check. If they are confused, an agent quotes a remembered answer as if it were the agreement.",
         known=["The reference engine keeps nothing between calls. Each call is handed a bundle and a time, and the answer comes from those bytes.",
                "Experiment 020 found that a trace is dated, not stale. Its holder compares the trace's state fingerprint with the current one to see whether anything was signed since. It also found that the calendar alone can change an answer while the fingerprint stays the same.",
                "That experiment left two things open. It handed each agent the current fingerprint, so it did not show whether a holder remembers to check. And a holder with no copy of the agreement cannot compare at all.",
                "Memory vaults for agents exist. The one read for this entry is [Engram](https://github.com/rwnalds/engram), an open-source vault of Markdown notes that agents read and write through an MCP server. Its documentation was read and its public demo was searched on December 3, 2026. Nothing was written to it, and its author has not reviewed this entry.",
                "In that vault, whether a note is still true is written on the note. `superseded_by` names its replacement and `valid_until` gives it an end date. Search withholds such a note and gives the reason. The documentation says a retired fact cannot be told from a live one when it is read, so the retirement has to be written down when it happens.",
                "On the public demo this held. A search for a price returned the live note marked `authoritative`, and listed the retired note as withheld with the reason \"superseded by pricing-2026\".",
                "For an agreement, nobody has to write the retirement down. An engine works the state out again from the bundle, at the moment of reading.",
                "To see how the two fit, one remembered answer was read back in seven situations on December 3, 2026. The answer: the participation of a made-up hospital in `example:conventional` is active and runs to January 1, 2028. It was saved as a note carrying the state fingerprint, the time asked about, and an expiry date equal to the end of the term.",
                "The test ran through [Agreement Vault](https://github.com/Uppercentile/universal-paper/tree/main/research/agreement-vault), a small open-source app built for this entry. It keeps Markdown notes under the same kind of rules, serves them to agents through an MCP server, and shows people who wrote what. It is not Engram and shares no code with it. The Events added were unsigned and hypothetical.",
                "The app adds three tools for agreements. One files an engine answer as a note with its state fingerprint and an expiry date. One reads a note back and asks the engine again in the same step. One checks every note against the engine. It keeps a copy of the bundle, so the question is asked again from the vault's own bytes.",
                "Each situation was read three ways. Trust the vault alone. Find the note, then compare its state fingerprint with the current one. Or use the note only to learn which agreement and which question, and ask the engine again.",
                "The vault alone was right in 3 of 7 and wrong in 3. After the hospital gave notice it still served the old end date, because nobody had marked the note. It served a note that another agent had edited. Once the expiry date had passed it withheld the note, which was right.",
                "Comparing fingerprints was right in 2 of 7 and wrong in 2. It caught the notice. It also set aside a note that was still true, after an unrelated fee disclosure moved the fingerprint. It missed the two things a fingerprint cannot see: a term that ended with no new Event, and an edit to the note.",
                "Asking again was right in 7 of 7. The note told the agent where to ask. The engine said what was true.",
                "Each rule caught what the other missed. The expiry date caught the calendar and the fingerprint caught the Event. Neither caught an edited note.",
                "The app's activity log did record the edit, with its author and the changed line. A person reading the log could catch it. An agent reading only the note could not.",
                "The participation's state fingerprint was `sha256:9eae1b0be4affe58cd0c22652e1db20d3d670f521e0808690334cdc27a1a9b76` when the note was written, `sha256:b64dc1f0921beceb16a27285a00a8a2432f0b577147b0ba587d197fbafec4753` after the disclosure and `sha256:a2dbb00b39fa964406d549d927df7b9b9ecfd8ad0fa2fbe9fd8d106cec5cef88` after the notice. On June 1, 2028 it was the same as when the note was written, and the engine read the participation as expired.",
                "On the hosted engine, learning the current state fingerprint takes the same call as asking the question again. Comparing saves work only when the current fingerprint comes from someone else.",
                "When the agent did the careful thing, asked again after the notice and replaced its note, all three ways of reading were right.",
                "Twelve checks on the app itself held. A read-only token was not shown the write tools. A second live note for one agreement was refused. An Event the engine rejected was not stored. The bundle kept in the vault gave the same state fingerprint as the engine's own copy.",
                "The hosted engine is a convenience, not the source. A local engine given the same bundle and Events must give the same answers and the same fingerprints. That was not done here.",
                "Not tested: Engram itself beyond searching and reading its demo, two agents writing at once, the app on more than one machine, and a second engine. The three readers were short scripts, not models, so whether an agent asks again without being told is still open."],
         options=[("Remember nothing", "Ask the engine every time. Nothing can go out of date. The agent also loses which agreements and which questions mattered last week."),
                  ("Remember the question, not the answer", "A note holds where the bundle is, the ChainId and the question. Reading the note means asking again. This is the way of reading that was right every time."),
                  ("Remember a trace, and check it", "A note holds the answer as a trace, with its state fingerprint and the time asked about. Before quoting it, the agent compares the fingerprint and the date, and asks again if either has moved. An edited note still gets through."),
                  ("Let the vault's dates carry the calendar", "When the engine gives an end date, the agent writes it on the note as its expiry. When an Event is accepted, the agent supersedes the note. The vault then withholds what the engine has already said is over. It works only when the agent does both."),
                  ("Keep the bundle in the vault too", "A holder with no copy of the agreement cannot recompute. A vault that holds the bytes gives every agent that reads it the means to, and a local engine could answer with no hosted service. The vault's history would show who filed what, beside the chain that shows who signed what. The app built for this entry does this with the hosted engine.")],
         figure="_one-answer-read-back.html",
         options_note="These are candidates. None of them is a decision. More than one could hold.",
         settle="Run the same seven situations with models in place of the scripts. One agent writes the note. A second reads it days later, with no instruction to check, and the count is how often it asks again before it acts. Then repeat with the bundle stored in the vault and a local engine, so nothing rests on a hosted service. If agents ask again unprompted, a line in a guide is enough. If they do not, the note itself has to tell them to."),
    dict(n=27,
         kind="experiment",
         slug="a-typeface-for-agreements",
         title="A typeface for agreements",
         explorer="none",
         checks_title="What was compared",
         desc="Research experiment: a typeface drawn for agreement text, values and fingerprints, tested against nine others in print and on screen. Held in part.",
         summary="Paperf is a typeface drawn for the text an agreement renders to: its clauses, values, codes and fingerprints. It was set beside nine other typefaces, three of them this site's own, and read back from pictures at print and screen sizes. With the accurate recognizer it had the fewest wrong characters at every size where anything could be read. With an older recognizer it still loses on running text, and no person has been timed reading it.",
         lede="An agreement is data, and its text is rendered from that data. Someone still reads it on a page or a screen. This is the record of a typeface drawn for that step: the problem, four versions, the tests, and what is still open.",
         topics=["fingerprints"],
         status="concluded",
         impact="none",
         date=DAY8,
         built_on=["A4", "A8", "render_text"],
         claim="A typeface drawn for the text and values of an agreement is read back with fewer wrong characters than the typefaces people already use, in print and on screen, and it does so without changing a character of the text.",
         method=["Set five kinds of page in ten typefaces: the text the engine renders for two agreements of the generative example (`render_text`), made-up values in the forms the engine writes (fingerprints, keys, identifiers, amounts and times), made-up codes of capitals and figures, made-up codes written with hyphens, and a stress page of look-alike characters.",
                 "The ten typefaces: Paperf 0.410, the three typefaces of this site (Funnel Sans, Hedvig Letters Serif and Recursive), and Menlo, Courier, Helvetica, Arial, Times New Roman and Verdana. Hedvig Letters Serif was set at its smallest optical size. Recursive was set in its fixed-width form, as the site uses it.",
                 "Drew each page from the font file at four sizes: 44 pixels per em (about 11 point print at 300 dots per inch), 28 (about 7 point), and for screens 32 and 16 (the usual text size on the web, on a screen with twice the pixels and on a standard one).",
                 "Made three pictures of each page: clean, a light scan (a blur of 1 pixel and noise of 20) and a rough scan (a blur of 2 pixels and noise of 40). Each roughened scan was made with three noise patterns, so each page was read seven times.",
                 "Read every picture back with two text recognizers from one maker, an accurate one and an older, faster one, with language correction off. Counted the characters that came back wrong against the text that was set, ignoring spaces, and the values that came back exactly.",
                 "For the look-alike study, lined up each reading of the three pages of codes with the text that was set, and counted which character came back as which.",
                 "Measured the type itself from the font files: the height of the capitals and of the small letters, and how many characters fit in a line.",
                 "Built each change to the typeface as an option, tested it alone, and kept it only if the numbers improved. Four versions were made and measured on December 3 and 4, 2026.",
                 "Ran the main test twice, and all 480 cells agreed. Built the font twice from its sources, and the two files were the same, byte for byte. The numbers and the steps to repeat them are published beside this entry, at its address plus `results.json` and `replicate.md`.",
                 "The typeface, its drawings, its files and the main table of results are on the Paperf page, at `https://universalpaper.org/paperf/`."],
         outcome="held_in_part",
         result="With the accurate recognizer, Paperf had the fewest wrong characters of ten typefaces at print size, at small print size and at both screen sizes: 292 of 74,074 at print size, where the next best had 669. 593 of 595 values came back exactly. With the older recognizer it was first on the page of capital-and-figure codes and on the look-alike page, and third overall at print size, behind Menlo and Verdana, which read running text better. Menlo also kept I, l and 1 apart better. The text was never changed. No person was timed reading it.",
         checks=[("The main test, run twice: 480 cells", "The same script on the same machine", "equal"),
                 ("The font, built twice from its sources: the SHA-256 of the file", "The build script", "equal"),
                 ("The seven typefaces that did not change, before and after the last change to Paperf: 336 cells", "The same script", "equal"),
                 ("Wrong characters at print size, all five kinds of page: Paperf 292, Arial 669", "The accurate recognizer, seven readings", "different"),
                 ("Values read back exactly at print size: Paperf 593 of 595, Funnel Sans 590, Recursive 573, Hedvig Letters Serif 503", "The accurate recognizer, seven readings", "different"),
                 ("Wrong characters at 16 pixels, a clean picture: Paperf 55, Verdana 95", "The accurate recognizer, one reading", "different"),
                 ("O, 0 and the round letters read as each other in codes: Paperf 149, Arial 283", "The look-alike study", "different"),
                 ("I, l, 1 and the bar read as each other in codes: Menlo 69, Paperf 108", "The look-alike study", "different"),
                 ("Agreement text at print size: Menlo 3,296 wrong, Paperf 6,195", "The older recognizer, seven readings", "different"),
                 ("Hyphenated codes at the small size, a plain zero and a zero with a stroke: 34 wrong and 55", "The accurate recognizer, seven readings", "different"),
                 ("People reading the same pages", "Not done", "not_compared"),
                 ("A language model reading the same pictures", "Not done", "not_compared"),
                 ("Pages printed and scanned on real machines", "Not done", "not_compared")],
         ids=[("Master agreement set on the test pages, Agreement hash", "sha256:e4175fa94d9835f2c6c5f97e7a837c9b4d638940f5239e020f04d38ae609745a"),
              ("Participation set on the test pages, Agreement hash", "sha256:81f5c4c8bd40036be685d8d93c6fe15ef68b4368fa2a5cd28fb160ab09e356f7"),
              ("Paperf 0.410, the font file that was tested, SHA-256 of the file", "e8f0b9ffa61fde6f4fca64099cb96a4a3541f19a263d739ca7bd4e8f5aaf411d")],
         run=[("Build the font", "python3 -I source/build.py"), ("Run the tests", "python3 -I test/run_tests.py site out=test/results-rerun.json")],
         attach=[("results.json", "typeface-results.json"), ("replicate.md", "typeface-replicate.md")],
         attach_label="The numbers",
         bundle="/examples/generative/bundle.json",
         limits=["The people who drew the typeface ran every test. Nobody outside has repeated them.",
                 "The readers were two text recognizers from one maker. They are not language models and they are not people. No public benchmark compares typefaces for agents.",
                 "No person was timed or scored reading Paperf. Whether dense agreement text is easier to read at length in it is not shown here.",
                 "Every scan was made in software, with blur and noise. Nothing was printed, scanned, photographed or faxed.",
                 "The screen sizes are pictures drawn by one system's text drawing. Other systems draw small type differently, and none was tested.",
                 "At 16 pixels the rough scan erased every typeface. At most 3 of 255 values came back from any of them, and Paperf was third by wrong characters.",
                 "English, figures and codes only. Other languages and scripts were not tested. Paperf has 322 characters.",
                 "The made-up codes lean toward the characters that look alike. Real lot numbers and identifiers will show smaller differences.",
                 "A difference of a few characters between two typefaces is noise. No ranking stated here rests on a difference that small.",
                 "The first version was measured with a shorter test of its own, so its numbers cannot be set beside the later ones.",
                 "Hedvig Letters Serif and Recursive are used on this site for headings and for code. They were tested here on work they were not chosen for.",
                 "The regular weight only. Paperf has no italics."]),
    dict(n=28,
         kind="question",
         slug="how-an-agreement-shows-time",
         title="How should an agreement show its time?",
         short="How should an agreement show its time?",
         summary="The engine answers a question about time with an instant, exact to the second. People and agents read dates. Two tests on one made-up agreement found three ways an answer gets lost between the two: the display does not carry it, the reader has to work it out, or the date printed is not the day the reader takes it for. Nothing tested so far gets a reader past 12 of 16 questions.",
         topics=["lifecycle", "fees", "queries"],
         status="open",
         impact="none",
         date=DAY9,
         built_on=["A4", "A8", "render_text", "derive_state", "simulate_events", "simulate_termination"],
         why="An agreement is mostly time. A fee is due, a report is late, a notice has a last day, and a term renews unless someone acts. The engine works each of these out exactly. But nobody acts on the engine. They act on a screen, a page or an agent's summary, and a notice that is one day late can renew an agreement for a year. If a display says October 3 and the last moment was the first second of October 3, the reader read it correctly and was still late. So the question is not whether the engine is right. It is what to put in front of a reader so that what they do matches what the engine would say.",
         known=["Everything here comes from one made-up agreement, `example:conventional`: a master agreement between an Aggregator and a Supplier, and the participations of two Members, a hospital and a clinic. It was read as of May 20, 2027. Two tests were run on it on December 4, 2026.",
                "The engine answers a question about time with an instant in UTC and a status, such as due `2027-05-31T00:00:00Z`, open. All 31 deadlines it gave for the first term fall at 00:00:00 UTC, because every term in this agreement starts at that time of day.",
                "The first test built seven displays by script from the engine's answers: the words the engine renders, a table of the rules, a line for the life of the agreement, a lane for each duty, a docket, a calendar, and a card for one day. Each was checked against sixteen questions a person might ask, such as what is overdue, what is due next and what the last day for notice is.",
                "No display printed more than 10 of the 16 answers. The best two together printed 13, and the best three 14. The words and the rules table printed 2 each and left 9 for the reader to work out.",
                "Each display was then written out as text and given to an agent with the same sixteen questions, along with two plainer forms: the agreements as data and the engine's state as data. That made 22 runs on one model, Claude Fable 5.2. Each agent saw one form, and was told to answer \"not stated\" when its text did not hold the answer.",
                "Of 352 answers, 186 matched the engine, 127 were \"not stated\", 32 gave the day before the engine's date and 7 were wrong.",
                "The largest loss was coverage. The best run got 12 of 16. Every one of the sixteen questions was answered correctly from at least one form, and no form held them all.",
                "Agents read what was printed. Six forms carry dates the engine worked out, and in 11 runs they gave no wrong answer. Three forms carry the rules and leave the dates to the reader, and in 11 runs they gave 7 wrong answers and 27 that were a day early.",
                "All 7 wrong answers were on one question. The words say a fee disclosure covers 1 calendar quarter. The engine counts each quarter from the day the participation began, January 5 for the hospital. Readers took it to mean April 1 to June 30, where the engine's period is April 5 to July 5.",
                "The day-early answers were on due dates. Where the engine says a fee is due May 31, readers of the rules said May 30. Both describe the same edge. The engine's May 31 is the instant `2027-05-31T00:00:00Z`, and May 30 is the last whole day before it. The first scoring counted May 30 as wrong. It is now counted on its own.",
                "The second test tried that edge. A hypothetical notice of non-renewal at `2027-10-03T00:00:00Z` stopped the renewal. The same notice one second later did not, and the agreement renewed to January 1, 2029.",
                "So a display that prints October 3 names the first day that is too late. Taken as a whole local day, October 3 is in time in 0 of 7 places from Honolulu to Tokyo. October 2 is wholly in time from UTC eastward, and 0.58 to 0.83 of it is in time in the four places west of UTC. Only October 1 is safe everywhere. Whether a period should end at the start of a day or at its end, and in whose day, is a question for the Terms and the people who use them. This entry proposes no change to either.",
                "Readers followed the label. The five displays that carry dates first printed October 3 as the last day for notice, and all 5 agents who read them gave October 3. The labels were then changed to give the time of day and the last whole day. The day card, for one, now reads `Deadline for a notice of non-renewal: Oct 3, 2027, 00:00 UTC, in 136 days. The last whole day is Oct 2, 2027.` All 5 agents who read the new labels gave October 2.",
                "Readers of the rules did no better on that question. All 11 worked out October 3 from the 90 days the Term gives, and 2 of them added that October 2 is the last full day. On due dates, readers of the words and the rules table mostly came out a day early, which is safe. On the notice they landed on the day that is too late.",
                "The test's own answer key made the same mistake as the first labels. Its question asked for the last day and its key held October 3. So the 5 answers of October 2 are counted as a day before the engine's date, and the safer answer scored lower. A question about a deadline has to say which it means, the instant or the last whole day. So does a label.",
                "Two edges sit one instant apart. At the instant a duty is due, its status is already overdue, and a report filed at that same instant is not late. That matters to nobody's calendar. It matters to anyone writing a second engine.",
                "A third way of showing time was tried: degrees from 0 to 1, in the manner of fuzzy logic. One degree says how much of a duty's window is used, one how late it is, and one how much of a calendar day is still in time. The scales are the periods the Terms already give, 15, 30 and 90 days, so no threshold was invented.",
                "The degrees agreed with the engine in 360 of 360 status checks. They show what a list of dates does not: a report and a fee both due in 10 days are a third and two thirds of the way through their windows. They did not change what comes first. Sorting a day's items by degree and not by date changed 1 pair of 836. Nobody has been asked to read them.",
                "The hosted engine gave every answer. It is a convenience, not the source. A local engine given the same bundle, the same hypothetical Events and the same times must give the same answers and the same state fingerprints: `sha256:dcedbfcaf67081f19955e387ed70d5b9f30bdfd3f41476ee46e358d4129516fa` for the master agreement on May 20, 2027, `sha256:4a9c632db116811f08c2334e59d89e3ba50c6b541eb787cbd05eb5231a8fae6e` read on January 2, 2028 after a notice at the last instant, and `sha256:4339038e79880eea1080b1426f6df2598bca5bb01becda26e28526fb8b317f0d` after a notice one second later. That check was not done here.",
                "One run is not a measurement. The rules table got 12 of 16 on its first run and 8 on each of the next four, and the words got 8 every time. Most forms were run once or twice.",
                "Not tested: people, a second model, a second agreement, an agreement whose terms start at another time of day, and any display that holds all sixteen answers. The same hand built the displays, wrote the questions and sorted the answers, and the sorting was changed once after the runs. No answer was changed. The seven displays, the scripts, the questions and every answer are in [the test folder](https://github.com/Uppercentile/universal-paper/tree/main/research/showing-time)."],
         options=[("Print the date", "What most displays do, and what five of the first seven did. It is easy to read. In this agreement it names the first day that is too late, and every reader who trusted it gave that day."),
                  ("Print the instant, and the last whole day beside it", "As in `Oct 3, 2027, 00:00 UTC. The last whole day is Oct 2, 2027.` It is longer. It is the only label tested that moved readers to the safe day, 5 of 5. Its day is a day in UTC. West of UTC the deadline passes during the reader's own October 2."),
                  ("Print the reader's own day", "Turn the instant into the reader's local time, or give the share of each local day that is in time. It answers the question the reader is really asking. The display has to know where the reader is, and two readers of one agreement would see two different dates."),
                  ("Show how far along each thing is", "A ramp or a number from 0 to 1, scaled by the Term's own period. It adds what no date carries: how much of a window is gone. It changed the order of almost nothing, and nobody has read one yet."),
                  ("Put every answer on one sheet", "No reader got more than 12 of 16 from one form, and every answer was on some form. One sheet built by rule would hold them all: every duty with its deadline and status, and what follows if someone acts today. It would close the largest gap found. It has not been built."),
                  ("Leave the dates to the reader", "Give the words or the rules and let the reader work the dates out. It is what the text of an agreement does today. Readers who had to work the dates out were the only ones who got anything wrong. The words still say why a date is what it is. They should not be the only place a date can be found.")],
         figure="_one-deadline.html",
         options_note="These are candidates. None of them is a decision. B, D and E could hold together.",
         settle="Build option E by rule and not by hand: every field the engine returns for every duty and every right, with each deadline printed as in option B. Rewrite the questions so each one says which edge it means, and add questions written after the sheet is fixed. Then run it five times. Five runs of sixteen questions make 80 answers, and 77 right would put a reader above 95 in 100. If agents clear that, put the same sheet in front of people, and repeat it on a second agreement, a second model and a local engine. If they do not, the misses will show whether the trouble is the sheet, the questions or the reader."),
    dict(n=29,
         kind="note",
         slug="agent-signature",
         title="An agent's signature that shows its Mandate",
         short="An agent's signature",
         desc="Research note: a way to show a signature made by an agent, with its Mandate and limits in view. Marks and settings were measured, and six agents read it.",
         summary="A display for a signature made by an agent: the same line every signer gets, a bracket mark, and the Mandate set out beneath it. Nine drawings and five settings were measured, 14 test acts went through the engine, and six agents read it. No person has read it yet.",
         lede="When an agent signs for a party, the text of the agreement does not say so today. This note works out a display that does: who signed, for whom, under which Mandate, and where the act falls inside its limits.",
         topics=["mandates", "fingerprints", "engines"],
         status="exploring",
         impact="none",
         date=DAY9,
         built_on=["A9", "Mandate", "validate_bundle", "simulate_events", "derive_state", "render_text", "UP:Price-Reference"],
         claim="A signature made by an agent can be shown with what the bundle already holds: one sentence written from the signed Event, the Mandate's limits set out beneath it, this act placed against each limit, and the rule and state fingerprint that let any engine repeat the check. One sign, a square bracket, is used for a limit at three sizes. In a first reading by six agents the words carried every fact and every mark was matched to its meaning, and the bracket in the margin was read as grouping, not as a limit. Nothing is added to the language.",
         minutes=15,
         tests="https://github.com/Uppercentile/universal-paper/tree/main/research/agent-signature",
         attach=[("environments.png", "agent-signature-environments.png")]),
    dict(n=30,
         kind="experiment",
         slug="agent-signature-four-changes",
         parent=29,
         related=[28],
         title="Four changes to an agent's signature",
         short="Four changes to an agent's signature",
         desc="Research experiment: four changes to the agent signature display from Note 029, measured from the page and read by four agents. Held in part.",
         summary="Four changes to the display in Note 029, each one asked for by its first reading: a check line on a party's own signature, both ends of a range said in words, the end date answered in the label, and warning color only on what failed. Four agents read the result, two with the changes and two without. Two changes did what they were for, one showed no difference, and every reader still found the agent's signature more official. No person has read it.",
         lede="The first reading of the agent signature display pointed at four things to fix. This entry makes the four changes, measures the display before and after, and reports a second reading by four agents.",
         topics=["mandates", "fingerprints", "engines"],
         status="concluded",
         impact="none",
         date=DAY9,
         built_on=["A9", "Mandate", "check_event", "validate_bundle", "simulate_events", "UP:Price-Reference"],
         claim="Four changes to the display in Note 029 fix what its first reading found, and each can be made with words and values the engine already gives, without losing anything Note 029 settled.",
         method=["Took the four changes that Note 029 listed after its first reading and did not make.",
                 "Asked the hosted engine for its check of a party's own signature: `check_event` on the Supplier's acceptance in `example:mandate-cap`, exactly as signed, against the example with only its first event.",
                 "Made the four changes on a copy of Note 029's test page. The display as posted stands beside the changed one, each drawn for the valid act and for a hypothetical act the engine refuses, with a factor of 1.05.",
                 "Measured both from the page at 720 pixels wide, with the counts Note 029 used: heights, words, whether both signers get the same first line, whether the agent gets a frame of its own, and which of 17 facts are on the surface.",
                 "Checked from the page whether each change is there in words, and listed which parts of the refused act are drawn in a warning color.",
                 "Read a screenshot of the page for strong color.",
                 "Gave the sheets to four agents with no history: two got the changed display and two the display as posted, one of each pair on a larger model and one on a smaller. Each read the valid sheet, then the refused one.",
                 "Asked each the 21 questions of the first reading, word for word, then six new ones, one or two for each change, and four open questions. The questions, the key and the sorting patterns were saved before the run.",
                 "Sorted the answers against the engine's answers with a script. The open answers were sorted by hand, each with the reader's own words."],
         outcome="held_in_part",
         result="All four changes are made, each with words the engine already gives, and nothing Note 029 settled was lost. Four agents then read the display, two as changed and two as posted. With the changes, both readers said the party's own signature was checked and said how, and both took 0.98 and 1.02 as allowed on both sheets. Without them, neither reader found a check on the party's signature, and one would not say whether the ends of the range are allowed. The end date showed no difference: all four got it right. All four still said the agent's signature looks more official. On the refused act, readers of the changed display listed 5 colored parts and readers of the posted one listed 7. Four agents, one run each. No person has read either display.",
         checks=[("The display as posted, drawn again: 557 and 89 pixels, 17 of 17 facts, 0% and 1.18% strong color", "Note 029's test page and this entry's test page", "equal"),
                 ("The state fingerprint after the Supplier's acceptance", "The hosted engine, by validate_bundle and by check_event", "equal"),
                 ("The same state fingerprint from a local engine", "No local engine was run", "not_compared"),
                 ("Signatures with a line for the check: 1 of 2 before, 2 of 2 after", "This entry's test page", "different"),
                 ("Parts of a refused act in the warning color: 7 before, 5 after", "This entry's test page", "different"),
                 ("Does the sheet say the party's own signature was checked: 2 of 2 readers of the changed display said yes, 0 of 2 readers of the display as posted", "Four agent readers and a script", "different"),
                 ("Exactly 0.98 and exactly 1.02 taken as allowed: 8 of 8 answers with the changes, 4 of 8 without", "Four agent readers and a script", "different"),
                 ("Not in force on Dec 31, 2027, at noon and at 00:00 UTC: 8 of 8 answers right with the changes, 8 of 8 without", "Four agent readers and a script", "equal"),
                 ("The agent's signature looks more official than the party's own: 2 of 2 readers with the changes, 2 of 2 without", "Four agent readers, sorted by hand", "equal")],
         minutes=11,
         run=[("Measure the page", "python3 -I test/run.py"),
              ("Sort the readers' answers", "python3 -I test/reading/score.py"),
              ("Rebuild this entry", "python3 -I source/make.py")],
         attach=[("changes-results.json", "four-changes-results.json"),
                 ("refused-before-after.png", "four-changes-refused-before-after.png")],
         attach_label="The numbers",
         bundle="/examples/mandate-cap/bundle.json",
         limits=["Four agent readers, two for each display, one run each. That is a first look, not a measurement. No person read anything.",
                 "All four readers are agents from one family of models.",
                 "The new questions point at the changes. A reader asked whether the second signature was checked may look at it harder than a reader who is not asked. Both pairs got the same questions.",
                 "Each reader saw the valid sheet before the refused one. The six marks were not read again.",
                 "The same hand made the changes, chose what to count, wrote the questions and wrote this entry.",
                 "One example, with one Mandate over three Terms, and one kind of refusal: a value past its limit. A wrong signer and a Mandate not in force were not drawn again.",
                 "No local engine was run. The state fingerprint is the hosted engine's.",
                 "The page was measured at one width, 720 pixels, in one browser.",
                 "The display as posted was drawn again from Note 029's test page, not taken from the live page. It gave the same numbers as in Note 029."]),
    dict(n=31,
         kind="experiment",
         slug="agent-signature-parts",
         title="An agent's signature, in four parts",
         short="An agent's signature, in four parts",
         desc="Research experiment: an agent signature display in four parts, reworked over three rounds and read by agents in four readings. Held in part.",
         summary="A study of the agent signature display from Note 029 and Experiment 030, over three rounds of rework and two more readings by agents. The display becomes four parts: the signature, a slot for a signature not yet given, a check an agent can run before it signs, and a one-line form. All 17 facts stay on the surface and the agent's signature goes from 3.5 times the height of a party's own to 3.0. In the fourth reading 308 of 312 answers were right. The new parts read cleanly twice, the fixes from the third reading held, half the readers still rank the agent's signature higher, and with a new label half no longer read the bracket as grouping. No person has read it.",
         lede="Four readings by agents and three rounds of rework on the agent signature display. This entry reports what held each time, what moved, and what has not.",
         topics=["mandates", "fingerprints", "engines"],
         status="concluded",
         impact="none",
         date=DAY10,   # December 6, 2026
         built_on=["A9", "A2", "Mandate", "simulate_events", "derive_state", "validate_bundle", "UP:Price-Reference"],
         parent=30,
         related=[29],
         outcome="held_in_part",
         claim="What the two readings found can be answered by a display in four parts, with every value read from the engine, all 17 facts kept on the surface and nothing added to the language. Readers will then stop ranking the agent's signature above a party's own, and stop taking the bracket for grouping.",
         method=["Listed what the readings in Note 029 and Experiment 030 found and did not fix, with how many readers said each thing.", "Looked at how other interfaces show three things: what a role may and may not do, who an approval waits for, and a list of checks with a count. Took structure only. No code, words or style.", "Drew the display of Experiment 030 again on a new test page, as round 0, and checked that it gives the numbers Experiment 030 reported.", "Round one: gave both signers the same rows, said Valid, cut the bracket back to the limits and gave it a label, and moved the state fingerprint under the section. Measured it.", "Round two: split the display into three sizes. The whole table of limits went to the check, and the signature kept a short form. Measured it.", "Asked the hosted engine for the state after the first signature (`derive_state`), and for its checks on two hypothetical proposals by the same agent, one inside the Mandate and one outside it (`simulate_events`).", "Drew the open slot, the check and the short line from those answers. Every sentence in the list of checks is the engine's, word for word.", "Went through each part once more by eye and fixed what was wrong: the refused act said the engine's sentence twice, and the check did not say who ran it.", "Measured everything from the page at 720 pixels wide: heights, words, which rows each signer gets, what the bracket holds, which of 17 facts are on the surface, and which parts are in the warning color.", "Third reading: gave five sheets of round two to four agents with no history, two on a larger model and two on a smaller. Asked Experiment 030's 27 questions on the first two sheets, word for word, then 23 new ones and six open ones.", "Round three: wrote down each thing a reader of round two got wrong or raised, with the reader, and made one change for each. Eight changes, three things left as they were. Measured it. The sheets of round two were drawn again and are the same files, byte for byte.", "Fourth reading: gave the same five sheets, now of round three, to four more agents with no history, on the same two models. Asked every question of the third reading, word for word and in the same order, and five new ones on what round three changed.", "For each reading, the questions, the key and the sorting patterns were saved before the run. The key is the engine's answer. A script sorted the answers. The open answers were sorted by hand, each with the reader's own words.", "Set the four readings side by side with a script that counts from the saved result files of all four."],
         result="The display now has four parts: the signature, the open slot, the check and the short line. All 17 facts are still on the surface of the signature, every value is the engine's, and the agent's signature went from 3.5 times the height of the party's own to 3.0. Eight agents read it, four after round two and four after round three. The three new parts read cleanly both times: 184 of 184 answers right. All eight said the sheet says a valid act is valid, where one of two did before. The third reading found two losses, both from words cut to save space, and round three put the words back: answers on the end date went from 5 of 8 right to 7 of 8, and on the two ends of the range from 13 of 16 to 15 of 16. In the fourth reading 308 of 312 answers were right. What did not hold: half the readers in each reading still called the agent's signature more official than the party's own, where all did before. And the bracket read as grouping to every reader until its label named who is limited. Then two of four read it in the label's words, as what the Mandate sets. Eight agents, one run each. No person has read it.",
         checks=[("Round 0, the display as Experiment 030 left it, drawn again: 576 and 163 pixels, 133 and 35 words, 17 of 17 facts", "Experiment 030's test page and this entry's test page", "equal"), ("Facts on the surface of the signature: 17 of 17 in each of the four rounds", "This entry's test page", "equal"), ("The agent's signature as a multiple of the party's height: 3.5 in round 0, 3.9 in round 1, 2.9 in round 2, 3.0 in round 3", "This entry's test page", "different"), ("The sheets of round two, drawn again after round three was added to the page", "The files the third reading used", "equal"), ("The state fingerprint after both signatures", "The hosted engine, by validate_bundle on Dec 6, 2026, and in Experiment 030", "equal"), ("The state fingerprint after the first signature, and the prev of the Supplier's acceptance", "The hosted engine, by derive_state, and the example's second event", "equal"), ("The same fingerprints from a local engine", "No local engine was run", "not_compared"), ("Checks the engine ran on a proposal inside the Mandate and on one outside it: 12, all passed, and 6, the last failed", "The hosted engine, by simulate_events", "different"), ("The agent's signature looks more official than the party's own: 2 of 2, 2 of 2, 2 of 4 and 2 of 4 readers, over four readings", "Agent readers, sorted by hand", "different"), ("The bracket in the margin read as grouping: 2 of 2, 2 of 2, 4 of 4 and 2 of 4 readers, over four readings", "Agent readers, sorted by hand", "different"), ("The sheet says a valid act is valid: 1 of 2 in Experiment 030, 4 of 4 and 4 of 4 here", "Agent readers and a script", "different"), ("Not in force on Dec 31, 2027, read from the signature: 5 of 8 answers right in round two, 7 of 8 in round three", "Agent readers and a script", "different"), ("Exactly 0.98 and exactly 1.02 taken as allowed: 13 of 16 answers in round two, 15 of 16 in round three", "Agent readers and a script", "different"), ("Answers on the open slot, the two checks and the short line: 92 of 92 right in round two, 92 of 92 in round three", "Agent readers and a script", "equal"), ("All answers to the questions both readings asked: 286 of 292 right in round two, 289 of 292 in round three", "Agent readers and a script", "different")],
         limits=["Eight agent readers in this entry, four per reading, one run each. That is a first look, not a measurement. No person read anything.", "All readers are agents from one family of models, on two sizes of it.", "Neither reading had a fresh control. The third is set beside the two readers of Experiment 030, one day earlier. The fourth is set beside the third, earlier the same day. A difference of one or two answers between four readers and four others can be the readers and not the design.", "Three of the four wrong answers in the fourth reading are one reader's, each against a sentence on the sheet. With one run per reader, a slip cannot be told from a misreading.", "Each reader saw all five sheets in one order. What a reader learned from an earlier sheet may have helped on a later one.", "The new questions point at what each part is for. A reader asked who is waited for will look for it.", "The same hand designed the parts, chose what to count, wrote the questions, sorted the open answers and wrote this entry.", "One example, with one Mandate over three Terms, and one kind of refusal: a value past its limit.", "The list of checks comes from two hypothetical proposals made on Dec 6, 2026, not from the example's own first event. Nothing was signed or recorded.", "The line The proposal carries no expiry is read from the example's proposal event, which has none. The engine was not asked about expiry.", "No local engine was run. Every state fingerprint here is the hosted engine's.", "The page was measured at one width, 720 pixels, in one browser. Nothing was drawn for a phone.", "The open slot and the check are pictures of a state. Nothing here is a control that signs.", "Round 0 was drawn again from Experiment 030's test page, not taken from the live page. It gave the same numbers.", "Nothing here says what a signature is worth in law."],
         run=[("Measure the page and make the pictures", "python3 -I test/run.py"), ("Sort the answers of the third reading", "python3 -I test/reading/score.py"), ("Sort the answers of the fourth reading", "python3 -I test/reading-4/score.py"), ("Set the four readings side by side", "python3 -I test/across.py"), ("Rebuild this entry", "python3 -I source/make.py")],
         minutes=20,
         attach=[("across-readings.json", "parts-across-readings.json"),
                 ("four-rounds.png", "parts-four-rounds.png"),
                 ("signature.png", "parts-signature.png"),
                 ("open-slot.png", "parts-open-slot.png"),
                 ("check-passes.png", "parts-check-passes.png"),
                 ("check-refused.png", "parts-check-refused.png"),
                 ("short-lines.png", "parts-short-lines.png"),
                 ("signature-2-and-3.png", "parts-signature-2-and-3.png"),
                 ("system-results.json", "parts-system-results.json")],
         attach_label="The four readings",
         bundle="/examples/mandate-cap/bundle.json"),
    dict(n=32,
         kind="experiment",
         slug="a-group-that-is-only-an-agreement",
         title="A purchasing group that is only an agreement",
         short="A purchasing group that is only an agreement",
         desc="Research experiment: one open offer, one Mandate and an agent ran a buying group of five with no organization. The engine does not count members.",
         summary="A buying group was built from the published language alone: one open offer, a key that signs twice, and an agent that admits members within a Mandate. Five members joined with one signature each and the price stepped down twice. Three acts outside the Mandate were refused, and two engines agree on all 37 events. The engine does not count members, so the step down rests on the supplier's agent.",
         lede="Can a purchasing group run with no organization behind it? This experiment builds one from an open offer, one Mandate and an agent, then looks for where it breaks.",
         topics=["mandates", "membership", "pricing"],
         status="concluded",
         impact="none",
         date=DAY11,   # December 9, 2026
         built_on=["A9", "A2", "A11", "Mandate", "UP:Participation", "UP:Tiers", "UP:Tier-Selection", "validate_bundle", "derive_state"],
         related=[13],
         outcome="held_in_part",
         claim="A purchasing group can run with no organization behind it, on the published Terms, events and Mandates alone. Members join with one signature, the price steps down as the group grows, and the agent that admits members cannot go past the limits it was given.",
         method=["Wrote one offer between a supplier and a group that is only a key: one item, three prices by the number of members in force. Used five of the 16 library Terms as published.", "Had the group's key sign the offer and one Mandate, and nothing after. The Mandate lets an agent accept a member's participation under this offer, on bounded terms, until July 1, 2027.", "Built a year of signed events with a script: seven clinics ask to join, members claim lower tiers, and the group's agent tries three acts outside its Mandate.", "Asked the JavaScript engine what it made of each event as it was added, and for every member's tier and price at six moments.", "Sent the finished bundle to the hosted Python engine and compared every verdict, reason and state fingerprint.", "Asked two what-ifs that were never signed: an early acknowledgment with two members in force, and a notice from the supplier.", "Built a second bundle where the supplier holds both the aggregator and the supplier role, and checked it in both engines."],
         result="Five members joined with one signature each, and the price each pays went from USD 9.80 to 9.40 to 9.10 as the group grew. The group's own key signed twice and never again. Its agent was refused all three times it went past its Mandate. Two engines agree on all 37 events. One part did not hold: the engine does not count members, so each step down rests on the supplier's agent acknowledging it.",
         checks=[["Accepted or refused, and the reason given, for each of the 37 events", "JavaScript engine and hosted Python engine", "equal"], ["State fingerprint of each of the 8 chains", "JavaScript engine and hosted Python engine", "equal"], ["Status, tier, price and state fingerprint of each member at four moments: 15 rows", "JavaScript engine and hosted Python engine", "equal"], ["The second bundle, where the supplier holds both roles: valid, no event refused", "JavaScript engine and hosted Python engine", "equal"], ["The bundle's fingerprint over two builds from the same seeds", "The build script", "equal"]],
         limits=["The engine does not count members. With two members in force, an acknowledgment of the three-member price would have been accepted. The rule lives in the supplier's agent.", "No agent ran. The two agents are a few lines of a build script. This shows the record such agents would leave and what an engine makes of it.", "The group's key still exists. Nothing in the language proves a key was put away, and a Mandate cannot be revoked. Whoever holds the key could sign another Mandate.", "Someone has to hold the record. Counting members means reading every participation. Who keeps the bundle and who may read it was not tested.", "No law was tested. Whether a party that is only a key can hold an agreement is a legal question.", "No money moves. There are no orders, reports, fees or payments.", "One item, seven clinics and one year, all made up.", "The two engines come from the same project. Their agreement is not an outside review.", "The keys come from public seeds so the build repeats. They must not be used for anything real."],
         minutes=8,
         run=[["Start the engine on your machine", "uvx universal-paper-mcp"], ["Rebuild the bundle (macOS, no Node needed)", "sh open-group/source/build.sh"], ["Compare the two engines from the saved answers", "python3 -I open-group/check/compare.py"]],
         attach=[("report.json", "open-group-report.json"),
                 ("bundle.json", "open-group-bundle.json"),
                 ("python-engine.json", "open-group-python-engine.json"),
                 ("supplier-alone.bundle.json", "open-group-supplier-alone.bundle.json"),
                 ("build.js", "open-group-build.js")],
         attach_label="The data",
         bundle="/research/a-group-that-is-only-an-agreement/bundle.json"),
    dict(n=33,
         kind="experiment",
         slug="letting-the-engine-count",
         title="Letting the engine count the members",
         short="Letting the engine count the members",
         desc="Research experiment: a 70-line add-on lets the engine count members and set the tier. It works, and a price then moves with no fingerprint moving.",
         summary="Experiment 032 found that the engine does not count members. Here an add-on of 70 lines and three prototype Terms let it count, with the published engine file unchanged. The same year needs 23 signed events instead of 37 and the prices come out the same. The cost: a price moves with no state fingerprint moving, one price needs every chain, a late participation changes a past price, and an engine without the add-on gives no price. An answer that names what it counted repairs the first of these. Nothing is proposed for the language.",
         lede="Experiment 032 found one gap: the engine does not count members. This one closes the gap in a prototype and measures what closing it costs.",
         topics=["pricing", "fingerprints", "engines"],
         status="concluded",
         impact="none",
         date=DAY11,   # December 9, 2026
         built_on=["A1", "A11", "UP:Tiers", "UP:Tier-Selection", "UP:Participation", "Mandate", "validate_bundle", "derive_state"],
         parent=32,
         related=[7],
         outcome="held_in_part",
         claim="An engine can decide a tier that depends on how many members are in force, from the record alone, with no claim and no acknowledgment, and with the published engine file left as it is.",
         method=["Checked whether the published tier Term can carry a number. It cannot: a tier with one extra field is refused under rule A1.", "Wrote three prototype Terms, each a copy of a published Term with the smallest change, and an add-on of 70 lines that loads after the published engine file.", "Built the year from Experiment 032 three ways: as published, guarded (the engine refuses an acknowledgment when the count is short) and counted (no claims, no acknowledgments).", "Signed two acts the published language cannot stop: an early acknowledgment, and an acknowledgment that never comes.", "Ran five tests of cost, each three ways: the fingerprint, the chains read, part of the record, a participation signed late, and a member leaving.", "Sent every bundle to the hosted Python engine, which was not changed, and compared verdicts, state fingerprints and prices.", "Counted the members a second time in Python from that engine's output, and made the counted fingerprint again."],
         result="The engine can count. With an add-on of 70 lines and three prototype Terms, the year from Experiment 032 needs 23 signed events instead of 37, every member pays the same price on the same days, and a wrong acknowledgment can no longer be made. It has a cost. A member's price now moves with nothing signed on its own chain, so its state fingerprint no longer shows that an answer is current, and one price needs the whole record instead of two chains. An engine without the add-on accepts the record and gives no price.",
         checks=[["The year as published: 37 verdicts, 8 chain fingerprints, 18 prices", "Add-on engine and unchanged Python engine", "equal"], ["The guarded year: 37 verdicts, 8 chain fingerprints, 18 prices", "Add-on engine and unchanged Python engine", "equal"], ["The counted year: 23 verdicts and 8 chain fingerprints", "Add-on engine and unchanged Python engine", "equal"], ["The counted year: 15 prices. The Python engine gives none", "Add-on engine and unchanged Python engine", "different"], ["An early acknowledgment under the guard: one verdict of 10, and the price it leads to", "Add-on engine and unchanged Python engine", "different"], ["Tier and price by count, on 22 member rows", "Add-on engine, and a recount in Python from the unchanged engine's statuses", "equal"], ["The fingerprint over what was counted, in 6 cases", "Add-on engine, and Python from the unchanged engine's fingerprints", "equal"]],
         limits=["This is a prototype, not a proposal. The three Terms and the add-on are research files. Nothing here is in the language or the library.", "The engine counts keys, not organizations. One clinic with five keys reached the lowest price alone. The supplier's agent still admits each participation, and that is the only gate.", "Who holds the whole record was not tested. A counted price needs every participation, so each member must be able to read every other member's. Sealing was not tried.", "Only one rule was tried: a count of participations in force. Volume, spend and dates were not.", "The add-on exists for the JavaScript engine only. The Python work here is a recount from the unchanged engine's output, not a second add-on.", "The answer in Figure 5 is a sketch. No engine tool returns it.", "Speed was not measured. The add-on reads every chain for each price.", "No agent ran, no law was tested and no money moves. One item, eight clinics and one year, all made up.", "The two engines come from the same project. Their agreement is not an outside review.", "The keys come from public seeds so the build repeats. They must not be used for anything real."],
         minutes=10,
         run=[["Start the engine on your machine", "uvx universal-paper-mcp"], ["Rebuild every bundle (macOS, no Node needed)", "sh open-group-count/source/build.sh"], ["Compare with the unchanged Python engine from the saved answers", "python3 -I open-group-count/check/compare.py"]],
         attach=[("report.json", "count-report.json"),
                 ("bundle.json", "count-bundle.json"),
                 ("guarded.bundle.json", "count-guarded.bundle.json"),
                 ("early-acknowledgment.bundle.json", "count-early-acknowledgment.bundle.json"),
                 ("late-participation.bundle.json", "count-late-participation.bundle.json"),
                 ("python-engine.json", "count-python-engine.json"),
                 ("comparison.json", "count-comparison.json"),
                 ("count-addon.js", "count-count-addon.js"),
                 ("research-terms.js", "count-research-terms.js"),
                 ("build.js", "count-build.js")],
         attach_label="The data",
         bundle="/research/letting-the-engine-count/bundle.json"),
]

# Sample entries for checking the layout at scale (build_site.py --research-sample N). Never published: that build is
# marked "Preview only" and noindex.
SUBJECTS = {
    "queries": ["Named questions for price checks", "Finding agreements by fingerprint", "Standing offers an agent can read", "Question sets for auditors", "Asking across a roster", "Well-known manifests", "Answer caching by state"],
    "fingerprints": ["State fingerprints across forks", "Comparing two histories", "Fingerprints for partial bundles", "Pinning a version in a credential", "Hash chains for reports", "Structural diffs of agreements", "Fingerprint collisions in practice"],
    "mandates": ["Mandate bounds on price changes", "Delegating a renewal decision", "Revoking an agent", "Nested Mandates", "Mandates with time windows", "Agents that negotiate tiers", "Auditing an agent after the fact"],
    "fees": ["Fee derivation with late reports", "Rounding rules in fee amounts", "Disputed sales reports", "Fee disclosure to members", "Reconciling paid and owed", "Reporting periods that overlap", "Fees on returned goods"],
    "pricing": ["Tier selection under sealed prices", "Price conformity at invoice time", "Reference prices that move", "Tier changes mid-term", "Volume commitments and tiers", "Price files as attestations", "Conformity checks for agents"],
    "membership": ["Eligibility through a parent agreement", "Rosters as participations", "Members with two cooperatives", "Class of trade checks", "Onboarding a member by agent", "Leaving one agreement of many", "Eligibility at a past date"],
    "sealing": ["Sealed rates and open audits", "Disclosing one value to one party", "Range checks without the value", "Sealed values in a trace", "What a hashes-only holder can prove", "Re-sealing after an amendment", "Leaks through structure"],
    "lifecycle": ["Amendment proposals in sequence", "Termination with duties outstanding", "Renewal by silence", "Superseding a chain", "Notice periods computed", "Backdated events and how they fail", "Winding down a participation"],
    "engines": ["A third engine in Rust", "Differential tests at scale", "Trace size and replay time", "Conformance for partial engines", "Engines that explain themselves", "Deterministic wording", "Running an engine in the browser"],
}
ANGLES = ["a worked example", "with two engines", "for agents", "under sealed values", "at renewal", "without a registry", "in three steps", "and what breaks", "measured", "revisited"]
TERMS = {"queries": ["simulate_eligibility", "derive_state"], "fingerprints": ["hash_object", "A3"], "mandates": ["simulate_amendment", "A9"],
         "fees": ["UP:Admin-Fee", "UP:Sales-Reporting"], "pricing": ["UP:Tiers", "simulate_price_conformity"], "membership": ["UP:Participation", "simulate_eligibility"],
         "sealing": ["A10", "UP:Fee-Disclosure"], "lifecycle": ["simulate_termination", "UP:Renewing-Term"], "engines": ["validate_bundle", "simulate_events"]}


def sample(count):
    seed = 20_261_127

    def rnd(k):
        nonlocal seed
        seed = (seed * 1_103_515_245 + 12_345) % 2_147_483_648
        return (seed >> 8) % k
    start = datetime.date(2026, 12, 1)
    keys = [t[0] for t in TOPICS]
    first = len(ENTRIES) + 1
    notes = [1]
    out = []
    for n in range(first, count + 1):
        t = keys[rnd(len(keys))]
        second = keys[rnd(len(keys))]
        roll = rnd(100)
        k = rnd(100)
        kind = "note" if k < 16 else ("experiment" if k < 40 else ("reusable" if k < 58 else "question"))
        if kind == "question":
            status = "open" if roll < 70 else ("answered" if roll < 94 else "withdrawn")
        else:
            status = "exploring" if roll < 78 else ("prototype" if roll < 93 else "withdrawn")
        parent = None if kind == "note" else notes[rnd(len(notes))]
        if kind == "note":
            notes.append(n)
        title = f"{SUBJECTS[t][rnd(7)]}: {ANGLES[rnd(10)]}"
        impact = "none" if rnd(100) < 72 else "proposes"
        date = (start + datetime.timedelta(days=(n - first) * 3 + rnd(3))).isoformat()
        minutes = 4 + rnd(11)
        built = [TERMS[t][rnd(2)]]
        e = dict(n=n, kind=kind, slug=f"sample-{n}", href="#library", sample=True, title=title,
                 summary="Sample entry for checking the layout. It is not real.",
                 topics=list(dict.fromkeys([t, second])), status=status, impact=impact, date=date, minutes=minutes, built_on=built)
        if parent:
            e["parent"] = parent
        out.append(e)
    return out


# ----------------------------------------------------------------------------- small helpers
def esc(s):
    """HTML escaping, the same characters as Ruby's CGI.escapeHTML."""
    return html.escape(str(s), quote=True).replace("&#x27;", "&#39;")


def rich(s):
    import re
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", esc(s))
    return re.sub(r"\[([^\]]+)\]\((https://[^)\s]+)\)", r'<a href="\2">\1</a>', s)


def bare(s):
    import re
    return re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", str(s)).replace("`", "")


def ico(n):
    return f'<svg class="ico" aria-hidden="true"><use href="#i-{n}"/></svg>'


def no(n):
    return f"{n:03d}"


def kind_name(k, plural=False):
    return next(x for x in KINDS if x[0] == k)[2 if plural else 1]


def topic_name(k):
    return next(t for t in TOPICS if t[0] == k)[1]


def _date(d):
    return datetime.date.fromisoformat(d)


def day(d):
    x = _date(d)
    return f"{x:%b} {x.day}, {x.year}"


def long_day(d):
    x = _date(d)
    return f"{x:%B} {x.day}, {x.year}"


def status_pill(s):
    return f'<span class="rs-status{STATUS[s][2]}">{STATUS[s][0]}</span>'


def href(e):
    return e.get("href") or f"/research/{e['slug']}/"


def label(e):
    return f"{kind_name(e['kind'])} {no(e['n'])}"


def parts_of(entries, n):
    return [x for x in entries if x.get("parent") == n]


def count_words(lst, kind):
    c = sum(1 for x in lst if x["kind"] == kind)
    return None if c == 0 else f"{c} {kind_name(kind, c != 1).lower()}"


class EntryError(SystemExit):
    pass


def check(entries):
    """Every entry is checked before anything is built, so a typo in a kind, topic or status stops the build."""
    seen = set()
    numbers = {x["n"] for x in entries}
    for e in entries:
        who = f"entry {e.get('n')}"
        if not any(k[0] == e.get("kind") for k in KINDS):
            raise EntryError(f"{who}: unknown kind {e.get('kind')}")
        if e.get("status") not in STATUS or e["kind"] not in STATUS[e["status"]][3]:
            raise EntryError(f"{who}: status {e.get('status')} is not allowed for a {e['kind']}")
        topics = e.get("topics") or []
        if not (1 <= len(topics) <= 3) or len(set(topics)) != len(topics):
            raise EntryError(f"{who}: needs one to three topics")
        for t in topics:
            if not any(x[0] == t for x in TOPICS):
                raise EntryError(f"{who}: unknown topic {t}")
        if e.get("impact") not in IMPACT:
            raise EntryError(f"{who}: unknown language impact")
        if ("n", e["n"]) in seen or ("s", e["slug"]) in seen:
            raise EntryError(f"{who}: number or address used twice")
        seen |= {("n", e["n"]), ("s", e["slug"])}
        for r in [e.get("parent"), *(e.get("related") or []), e.get("answered_by")]:
            if r is not None and r not in numbers:
                raise EntryError(f"{who}: points at entry {r}, which does not exist")
        if e["kind"] == "note" and e.get("parent"):
            raise EntryError(f"{who}: a note has no parent")
        if e["status"] == "answered" and not e.get("answered_by") and not e.get("sample"):  # the schema requires it too
            raise EntryError(f"{who}: an answered question names the entry that settles it in answered_by")
        if e.get("answered_by") and e["status"] != "answered":
            raise EntryError(f"{who}: answered_by is set, so the status must be answered")
        if e["kind"] == "experiment" and not e.get("sample") and e.get("outcome") not in OUTCOME:
            raise EntryError(f"{who}: unknown experiment outcome {e.get('outcome')}")


def newest(entries):
    """Newest first. Entries published on the same day keep their number order, so a note comes before its parts."""
    return sorted(entries, key=lambda x: (-_date(x["date"]).toordinal(), x["n"]))


# ----------------------------------------------------------------------------- index markup
def featured(note, parts):
    inside = [w for w in (count_words(parts, k) for k in ("experiment", "reusable", "question")) if w]
    extra = f'<p class="rs-inside"><span>With it</span>{"".join(f"<b>{t}</b>" for t in inside)}</p>' if inside else ""
    tags = "".join(f"<li>{topic_name(t)}</li>" for t in note["topics"])
    return f"""<a class="rs-feat rv" href="{href(note)}">
  <div class="artcard"><canvas data-field="{note['slug']}" data-tone="lilac" aria-hidden="true"></canvas><span class="glyph">{label(note)}</span></div>
  <div class="rs-feat-body">
    <p class="rs-meta">{status_pill(note['status'])}<span>{long_day(note['date'])}</span><span>{note['minutes']} min read</span></p>
    <h2 class="h2">{esc(note['title'])}</h2>
    <p class="rs-dek">{rich(note['summary'])}</p>
    <ul class="rs-tags">{tags}<li>{IMPACT[note['impact']]}</li></ul>
    {extra}
    <span class="more">Read the note {ico('arrow')}</span>
  </div>
</a>
"""


def latest(entries):
    cards = "".join(
        f'<a class="rs-mini" href="{href(x)}"><span class="rs-meta"><span>{label(x)}</span><span>{day(x["date"])}</span></span>'
        f'<b>{esc(x["title"])}</b><span class="rs-mini-t">{topic_name(x["topics"][0])}</span></a>' for x in newest(entries)[:3])
    return f'<div class="rs-latest"><p class="eyebrow">Latest</p><div class="rs-minis">{cards}</div></div>'


def row(x):
    text = " ".join([x["title"], bare(x["summary"]), *[topic_name(t) for t in x["topics"]], *x["built_on"], STATUS[x["status"]][0],
                     kind_name(x["kind"]), f"{kind_name(x['kind'])} {no(x['n'])}", no(x["n"])]).lower()
    built = "".join(f"<code>{esc(b)}</code>" for b in x["built_on"][:3])
    more = "".join(f'<span class="rs-t2">{topic_name(t)}</span>' for t in x["topics"][1:])
    frm = f'<span class="rs-from">From {no(x["parent"])}</span>' if x.get("parent") else ""
    imp = '<span class="rs-imp">Would change the language</span>' if x["impact"] == "proposes" else ""
    return (f'<li class="rs-row" data-n="{x["n"]}" data-kind="{x["kind"]}" data-topics="{" ".join(x["topics"])}" data-status="{x["status"]}" '
            f'data-impact="{x["impact"]}" data-year="{x["date"][:4]}" data-date="{x["date"]}" data-title="{esc(x["title"].lower())}" data-text="{esc(text)}">'
            f'<a href="{href(x)}"><span class="rs-no"><i class="rs-k k-{x["kind"]}">{kind_name(x["kind"])}</i>{no(x["n"])}</span>'
            f'<span class="rs-main"><b>{esc(x["title"])}</b><span class="rs-sum">{rich(x["summary"])}</span>'
            f'<span class="rs-rowmeta"><span class="rs-t1">{topic_name(x["topics"][0])}</span>{more}{built}{frm}{imp}</span></span>'
            f'<span class="rs-side">{status_pill(x["status"])}<time datetime="{x["date"]}">{day(x["date"])}</time></span></a></li>')


def facet(name, lab, values):
    items = "".join(f'<li><button class="rs-f" type="button" data-facet="{name}" data-value="{v}" aria-pressed="false"><span>{t}</span><i>{c}</i></button></li>'
                    for v, t, c in values)
    return f'<div class="rs-facet"><b>{lab}</b><ul>{items}</ul></div>'


def sorted_rows(entries):
    return "\n".join(row(x) for x in newest(entries))


def library(entries):
    """The full library: kinds across the top, facets on the left, search, sort and rows on the right. Every row is in
    the HTML, so the list works without JavaScript; the script filters, sorts and counts."""
    def count(f):
        return sum(1 for x in entries if f(x))
    kinds = [(k, pl, c) for k, _, pl, _ in KINDS if (c := count(lambda x, k=k: x["kind"] == k))]
    topics = [(k, t, c) for k, t, _ in TOPICS if (c := count(lambda x, k=k: k in x["topics"]))]
    statuses = [(k, v[0], c) for k, v in STATUS.items() if (c := count(lambda x, k=k: x["status"] == k))]
    impacts = [(k, v, c) for k, v in IMPACT.items() if (c := count(lambda x, k=k: x["impact"] == k))]
    years = [(y, y, count(lambda x, y=y: x["date"][:4] == y)) for y in sorted({x["date"][:4] for x in entries}, reverse=True)]
    tabs = "".join(f'<button class="rs-f rs-kf" type="button" data-facet="kind" data-value="{v}" aria-pressed="{str(not v).lower()}"><span>{t}</span><i>{c}</i></button>'
                   for v, t, c in [("", "All", len(entries))] + kinds)
    return f"""<section class="band tight rs-lib" id="library" aria-labelledby="lib-h">
  <div class="wrap">
    <p class="eyebrow">Library</p>
    <h2 class="h2" id="lib-h">Every entry.</h2>
    <div class="rs-kinds" role="group" aria-label="Kind of entry">{tabs}</div>
    <div class="rs-lib-grid">
      <aside class="rs-facets" aria-label="Filter entries">
        <details class="rs-fd" open><summary>Filters {ico('down')}</summary>
          {facet('topic', 'Topic', topics)}
          {facet('status', 'Status', statuses)}
          {facet('impact', 'Language', impacts)}
          {facet('year', 'Year', years)}
        </details>
      </aside>
      <div class="rs-results">
        <div class="rs-bar">
          <label class="tsearch rs-search">{ico('search')}<span class="sr">Search research</span><input id="rs-q" type="search" placeholder="Search titles, topics, Terms and rules" autocomplete="off"><kbd>/</kbd></label>
          <label class="rs-sort"><span>Sort</span><select id="rs-sort"><option value="new">Newest</option><option value="old">Oldest</option><option value="az">Title, A to Z</option><option value="no">Number</option></select></label>
        </div>
        <div class="rs-active"><p class="tcount" id="rs-count" aria-live="polite">{len(entries)} entries</p><div id="rs-chips"></div><button class="rs-clear" id="rs-clear" type="button" hidden>Clear all</button></div>
        <ol class="rs-list" id="rs-list">
{sorted_rows(entries)}
        </ol>
        <p class="rs-empty" id="rs-empty" hidden>Nothing matches. Try a shorter search, or clear a filter.</p>
        <button class="btn ghost rs-more" id="rs-more" type="button" hidden>Show more</button>
      </div>
    </div>
  </div>
</section>
"""


def short_list(entries):
    return f"""<section class="band tight rs-lib" id="library" aria-labelledby="lib-h">
  <div class="wrap">
    <p class="eyebrow">Library</p>
    <h2 class="h2" id="lib-h">Every entry.</h2>
    <ol class="rs-list rs-list-solo">
{sorted_rows(entries)}
    </ol>
  </div>
</section>
"""


def kind_cards(entries, linked):
    out = []
    for k, one, many, d in KINDS:
        c = sum(1 for x in entries if x["kind"] == k)
        inner = f'<span class="fn k-{k}">{one}</span><b>{many}</b><p>{d}</p><span class="rs-tc">{c} {"entry" if c == 1 else "entries"}</span>'
        out.append(f'<a class="rs-topic rs-kind" id="kind-{k}" href="/research/?kind={k}#library" data-set="kind" data-value="{k}">{inner}</a>'
                   if linked and c > 0 else f'<div class="rs-topic rs-kind" id="kind-{k}">{inner}</div>')
    return "\n".join(out)


def topic_cards(entries, linked):
    out = []
    for k, t, d in TOPICS:
        c = sum(1 for x in entries if k in x["topics"])
        inner = f'<b>{t}</b><p>{d}</p><span class="rs-tc">{c} {"entry" if c == 1 else "entries"}</span>'
        out.append(f'<a class="rs-topic" id="topic-{k}" href="/research/?topic={k}#library" data-set="topic" data-value="{k}">{inner}</a>'
                   if linked and c > 0 else f'<div class="rs-topic" id="topic-{k}">{inner}</div>')
    return "\n".join(out)
