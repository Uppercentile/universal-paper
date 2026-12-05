# Experiment 029: how to run it again

Research is not part of the Universal Paper language. It may grow, change, or be withdrawn. Agreements do not depend on it.

Everything here is hypothetical. Every party and value is made up. Every Event added by the test is unsigned. Nothing is signed and nothing is written anywhere but your own folder.

## What you need

Python 3 with its standard library. No packages. A network connection for the first step only.

## Steps

1. Ask the engine. This makes 32 calls to the hosted engine and writes `facts.json`.

   ```
   python3 -I test/facts.py
   ```

2. Work out the degrees, run the checks and draw the four figures. This uses no network. It writes `figures/` and `results.json`, and stops if any check fails.

   ```
   python3 -I test/run.py
   ```

3. Compare your `facts.json` and `results.json` with the two published beside this file. They should be the same, byte for byte.

## The hosted engine is a convenience, not the source

`facts.py` calls `https://mcp.universalpaper.org/mcp`. To use a local engine, give it the same bundle (`example:conventional`, also at `/examples/conventional/bundle.json`), the same hypothetical Events and the same times. Each call is written down in `facts.json` under `calls`. A local engine must give the same answers and the same state fingerprints:

- Master agreement on 2027-05-20T00:00:00Z: `sha256:dcedbfcaf67081f19955e387ed70d5b9f30bdfd3f41476ee46e358d4129516fa`
- Participation of the Hospital: `sha256:9eae1b0be4affe58cd0c22652e1db20d3d670f521e0808690334cdc27a1a9b76`
- Participation of the Clinic: `sha256:09df870d2c837a9a08982ebac880a8906156f033c13d5eca1e9314f7b303ca39`
- Master agreement on 2028-01-02T00:00:00Z, after a hypothetical notice of non-renewal at 2027-10-03T00:00:00Z: `sha256:4a9c632db116811f08c2334e59d89e3ba50c6b541eb787cbd05eb5231a8fae6e`
- The same, with the notice one second later: `sha256:4339038e79880eea1080b1426f6df2598bca5bb01becda26e28526fb8b317f0d`

That comparison was not done for this entry.

## The degrees

Each is a number from 0 to 1, worked out from the engine's instants.

- used, for a duty that is open: (now less the end of the period) divided by the window. The window is the time from the end of the period to the due instant, which is the `due` period of the duty's Term.
- used, for a notice of non-renewal: the share gone of the 90 days before its last instant. The 90 days are `optout_notice` in `UP:Renewing-Term`.
- over, for a duty that is late: (now less the due instant) divided by the same window, capped at 1.
- day share: the share of one calendar day, in a place with a given offset from UTC, that lies at or before the last instant in time.
- and is the smaller of two degrees, or is the larger, not is 1 less the degree.

The edges are the engine's. A duty is overdue from its due instant on. A report filed at the due instant is not late, and one filed a second later is. A notice at the last instant counts, and one a second later does not.

## What the script checks

- Where each of 30 duties stands on the 20th of each month of 2027, by the degrees and by the engine's status: 360 cells.
- That each duty's window is as long as the period its Term gives: 30 duties.
- 17 instants at three edges, the rule against the engine.
- That each of the 31 deadlines falls at 00:00:00 UTC.

## What to report

The engine you used, whether `facts.json` and `results.json` matched, and the five fingerprints.
