# Playground

Change a number. Watch what follows.

The Playground at https://universalpaper.org/playground/ shows one example agreement, running in the browser. A reader changes a value in the contract text, or in the same agreement shown as data, and the reference engine works out what follows: what is owed, what is due and when, when the agreement would end, and the new fingerprint. The parties, keys and figures are examples. Nothing is sent anywhere.

## The agreement

Master agreement between Hypothetical Purchasing Group, the Aggregator, and Example Supply Co., the Supplier. Both are made up.

1. **Administrative fee** (UP:Admin-Fee). For each period of 1 calendar month, the Supplier pays the Aggregator an administrative fee equal to 2% of the net sales reported for that period, rounded to 2 decimal places, rounding half to even, within 30 days after the period ends. The fee is fixed at that rate for the term of this Agreement unless the Agreement is amended.
2. **Sales reporting** (UP:Sales-Reporting). The Supplier reports to the Aggregator the sales made under this Agreement in each reporting period of 1 calendar month, by Member participation and Item, within 15 days after the period ends.
3. **Term of agreement** (UP:Fixed-Term). This Agreement is in force from 1 January 2027, 00:00 UTC until 1 January 2028, 00:00 UTC.
4. **Termination for convenience** (UP:Termination-Convenience). The Aggregator or the Supplier may terminate this Agreement without cause by notice. Termination takes effect 90 days after the notice is given.

Fingerprint as written: `sha256:2715ecc0f0dcb5a3ef27784cc22581af4b76ea720e460eb708dcbd64db7df4c0`

## What follows, as written

| Question | Answer | Decided by |
|---|---|---|
| Owed on $120,000 of March sales | $2,400.00, due May 1, 2027 | Clause 1 and clause 2 |
| The March report is due | April 16, 2027 | Clause 2 |
| Over the whole term | 24 duties: 12 reports and 12 payments | Clauses 1, 2 and 3 |
| If notice is given on March 1, 2027 | It ends May 30, 2027, not January 1, 2028 | Clause 4 |
| Checked against the rules | 12 of 12 pass, and both signatures verify | The engine |

## What a reader can change

| Value | Range |
|---|---|
| Fee rate | 0.5% to 5% |
| Days to pay the fee | 10 to 90 |
| Days to send the report | 5 to 45 |
| Length of the agreement | 1 to 3 years |
| Days of notice | 30 to 180 |
| March sales, for the first question | $10,000 to $500,000 |

Each change makes a different agreement with a different fingerprint. The what-ifs (a March sales report, a notice of termination) are simulated and are never signed.

After a change, the signatures made over the old text no longer verify over the new text. The engine reports the first rule that fails, and the example keys then sign the new text.

## One link, one fingerprint

The page address can carry the six values. Anyone who sets these values gets this fingerprint, computed on their own machine.

    https://universalpaper.org/playground/?rate=2&pay=30&report=15&years=1&notice=90&sales=120000

| Name | Value | Step |
|---|---|---|
| `rate` | Fee rate, in percent | 0.25 |
| `pay` | Days to pay the fee | 5 |
| `report` | Days to send the report | 5 |
| `years` | Length of the agreement, in years | 1 |
| `notice` | Days of notice | 15 |
| `sales` | March sales, in dollars | 5000 |

The address above is the agreement as written, with the fingerprint given earlier on this page.

## The badge

At the top of the sheet is a status badge. It reads the same record the page holds and says where the agreement stands as of March 1, 2027: active, and until when. After a change it reads "Not verified" until the example keys sign again. The same badge works on any page with one line of HTML. To check any agreement record, or get the badge for one: https://universalpaper.org/verify/

## The same, without a browser

    pip install universal-paper
    curl -O https://universalpaper.org/examples/conventional/bundle.json
    up validate bundle.json              # every signature, hash and rule
    up render bundle.json --chain 0      # the agreement as contract text

Agents can do the same through the MCP server at https://mcp.universalpaper.org/mcp, with no sign-in. The MCP server is a convenience, not the source: a local engine can recompute every answer.

- Developer quick start: https://universalpaper.org/developers/#quick-start
- Specification: https://universalpaper.org/spec/
- Learn: https://universalpaper.org/learn/
