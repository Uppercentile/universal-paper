# Verify

Check a Universal Paper agreement. Page: https://universalpaper.org/verify/

Give the page an agreement's record: choose the file, drop it on the page, or paste its address. The browser runs the reference engine over it, checks every signature and rule, and says where the agreement stands. Nothing is uploaded. A chosen file is read on the reader's machine.

A record is the file that holds an agreement, its events and its signatures (a Universal Paper bundle).

## What the answer holds

- The status in one line, such as "Active until July 1, 2029", and whether the record is verified.
- The parties, with a short form of each key.
- The dates it is in force, and any agreement it depends on.
- The prices on that date. For a member's participation: its tier and the price of each item. For an agreement that prices by tier: each tier's price.
- A history: each event in the record in plain words, with its date, and the dates that follow from the Terms. Picking a line reads the agreement as of that day.
- How many events and signatures were checked.
- A reference: the state fingerprint. Anyone who checks the same record gets the same value.
- Every agreement in the record, if it holds more than one.

The date can be changed, to ask where the agreement stood on another day. A chosen date is read at the end of that day, UTC.

A reader who was given a key by a party can paste it. The answer says which party in the record has that key, or that none does. Selecting a key on the answer copies it in full.

The statuses: Active, Signed (term not begun), Proposed, Lapsed, Ended, Terminated, Suspended, and Not verified with the engine's reason.

## What verified means

- The record is whole. Each event is built on the one before it.
- Every signature matches a key in the record, over the exact text.
- The status and dates follow from the agreement's own Terms, worked out by the reference engine.

## What it cannot know

- Who holds a key. A name in a record is a claim. Ask each party for its key, then compare it on the answer.
- What was left out. Only the record given is read. A later event kept somewhere else is not seen.
- The real time. Today means today by the reader's clock.

## The same answer, as a badge

One line of HTML on any page. Each visitor's browser runs the same check.

    <script src="https://universalpaper.org/badge/up-badge.js"
            data-src="/agreements/your-record.json" async></script>

`data-src` is the address of the record. `data-chain` names one agreement when the record holds several, by ChainId or position. `data-at` reads a fixed UP Time; the badge then says "as of" on its face. The badge reads the color behind it and takes the surface that stands out; `data-theme="light"` or `"dark"` fixes it, which a page with a picture behind the badge needs. `data-look` is `seal` (the default, with a ring that shows how much of the term has run), `pill` (one line) or `line` (plain text inside a sentence). `data-size` is `small` or `large`. The same thing as a tag: `<up-badge src="..." chain="...">`.

After a check the `up-badge` tag carries `data-status`, `data-verified`, `data-until` and `data-state-fingerprint`, and fires an `up-badge` event. It sets no cookie and sends nothing. Its two files, the badge and the engine, can be served from any site.

## Other ways to run the same check

- Terminal: `pip install universal-paper`, then `up validate record.json`.
- Agents: the MCP server at https://mcp.universalpaper.org/mcp, with no sign-in. The MCP server is a convenience, not the source: a local engine can recompute every answer.
- A link: add `?src=` and a record's address to the page's address, and `&at=2027-03-01` to ask about a day. The record's host must let other sites read it.

Example records, all made up: https://universalpaper.org/verify/examples/standing.json, and noticed.json, proposed.json and altered.json in the same folder.
