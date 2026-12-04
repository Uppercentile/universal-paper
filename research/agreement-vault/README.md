# Agreement Vault

December 3, 2026. A small memory vault for agents that work with Universal Paper agreements. Built for Research Question 026.

**Research prototype. Not part of the Universal Paper language.** It adds no Term, no Event kind and no required field. It may change or be withdrawn. Agreements do not depend on it.

The idea comes from Engram, an open-source memory vault for agents: Markdown notes, an MCP server, and a dashboard that shows who wrote what. This app follows the same idea and adds one thing. A note about an agreement is never the answer. It says where to ask, and the app asks the engine again before anyone quotes it.

This is not Engram and shares no code with it. It is written from scratch in Python, because the machine it was built on has no Node, bun, git or Docker.

## Run it

Python 3.9 or later. No packages to install.

```bash
python3 server.py --vault ./my-vault --seed
```

Then open `http://127.0.0.1:8810/`. `--seed` fills an empty vault with a sample: three remembered answers from `example:conventional`, a decision note, a retired note with its replacement, and one hypothetical notice that puts one of the answers out of date.

| Option | What it does |
|---|---|
| `--vault DIR` | The folder of notes. Required |
| `--port 8810` | Port |
| `--host 127.0.0.1` | Address to listen on. Keep it local unless you use tokens |
| `--engine URL` | The engine's MCP address. Also read from `UP_ENGINE`. Default: the hosted engine |
| `--tokens FILE` | A JSON file of bearer tokens. Without it the endpoint is open |
| `--seed` | Fill an empty vault with the sample |

The hosted engine is a convenience, not the source. A local engine given the same bundle and Events must give the same answer and the same state fingerprint. Point `--engine` at one to recompute. Every engine answer the app returns carries the state fingerprint.

## Connect an agent

The MCP endpoint is `POST /mcp`.

```json
{
  "mcpServers": {
    "agreement-vault": {
      "type": "http",
      "url": "http://127.0.0.1:8810/mcp",
      "headers": { "Authorization": "Bearer <token>" }
    }
  }
}
```

Tokens file. Make your own token strings. A `read` token is not shown the write tools.

```json
{
  "<a long random string>": { "name": "agent-a", "scope": "write" },
  "<another>": { "name": "reader", "scope": "read" }
}
```

## Tools

Read:

| Tool | What it does |
|---|---|
| `vault_schema` | The rules, the weights, the bundles held, and the engine in use |
| `vault_search` | Ranked hits, and an `excluded` list with the reason each note was withheld |
| `vault_read` | One note, with a warning if it is retired or is a remembered answer |
| `vault_list` | Notes and bundles |
| `vault_recall` | Finds notes, then asks the engine again. Returns what the note says, what the engine says, whether they agree, and the state fingerprint |
| `vault_check` | Checks every remembered answer against the engine |
| `vault_activity` | Who wrote what, with a diff |

Write:

| Tool | What it does |
|---|---|
| `vault_write` | Writes a note. Changing a note needs the `rev` of the version you read |
| `vault_supersede` | Retires one note and adds its replacement in one step |
| `vault_remember` | Asks the engine about one agreement and files the answer as a note, with its state fingerprint and an expiry date. If the answer changed, it retires the old note |
| `vault_import_bundle` | Stores a bundle in the vault, after the engine validates it |
| `vault_add_hypothetical_event` | Adds an unsigned Event to try out, only if the engine accepts it |

`at` on any read tool means "read as of this time".

## Rules the vault keeps

- Authority comes from a note's folder and frontmatter, never from its text.
- A note with `superseded_by`, or past its `valid_until`, is withheld from search and listed with the reason.
- One live remembered answer for each agreement. A second is refused.
- A note cannot be changed by someone who has not read its current version.
- An Event the engine rejects is not stored.
- Every write goes in `.vault/history.jsonl` with its author and a diff. This is the vault's own record. It is not the chain of signed Events.

## A remembered answer

```markdown
---
title: Participation of Hypothetical Community Hospital
type: trace
status: active
bundle: conventional
chain: sha256:66c4a315768e55874ab69d2c6890d3a93f28ccdc5c2cdd91ae42b5ac655c24be
question: status and term
asked_at: 2027-04-21T12:00:00Z
state: sha256:9eae1b0be4affe58cd0c22652e1db20d3d670f521e0808690334cdc27a1a9b76
valid_until: 2028-01-01
---
```

These are fields on a note in this app. They are not Universal Paper fields.

## Tests

```bash
python3 -I tests/run_tests.py
```

It starts the server seven times on ports 8821 to 8827, each with a fresh vault and fresh tokens, and works only through the MCP endpoint. It uses the hosted engine unless `UP_ENGINE` names another. Results go to `tests/results.json`. The notes each case left are in `tests/vaults/`.

Last run, December 3, 2026:

| Way of reading | Right | Wrong | Withheld |
|---|---|---|---|
| Trust the vault alone (`vault_search`, `vault_read`) | 3 | 3 | 1 |
| Compare the state fingerprint | 2 | 2 | 3 |
| Ask the engine again (`vault_recall`) | 7 | 0 | 0 |

Twelve of twelve checks on the app held:

1. The MCP handshake answers.
2. With no token, the endpoint answers 401.
3. A read token is not shown the write tools.
4. A write with a read token is refused.
5. Remembering the same answer twice leaves one note.
6. A second live note for one agreement is refused.
7. Changing a note without reading it first is refused.
8. An Event the engine rejects is not added.
9. The bundle stored in the vault gives the engine's own state fingerprint.
10. An edit shows in the activity log with its author and a diff.
11. `vault_check` reports a note out of date after a notice.
12. Asking again after the notice retires the old note and adds the new one.

The dashboard was checked by hand in one browser, at desktop and phone widths: the home check, a note with its engine card, "Read as of", search with a withheld note, and the activity log with diffs. No console errors and no sideways scroll.

## Limits

- One process, one folder, no locking. Not tested with two agents writing at once.
- History is a file, not git. Anyone with access to the folder can edit it.
- Search counts words. It has no embeddings.
- The three readers in the test are scripts. Whether a model asks again without being told is not tested.
- Events added through the app are unsigned. They are for trying things out, and the app labels them hypothetical everywhere.
- Not tested: Safari, Firefox, a screen reader, a network other than this machine.

## Recomputed on a local engine

December 4, 2026. The tests were run again with `UP_ENGINE` set to a local engine (`up-mcp --hosted` from this repository, on `127.0.0.1`). Same tally, twelve of twelve checks held, and every state fingerprint and the ChainId in `tests/results.json` matched the hosted run. The only difference in the file was the engine's address. The `tests/results.json` kept here is the hosted run.

## License

Apache-2.0, like the rest of the code in this repository. See `LICENSE`.

Engram is named here as the source of the idea. Its author has not seen this.

## Files

| File | What it is |
|---|---|
| `server.py` | The vault, the MCP endpoint and the page server. One file |
| `dashboard.html` | The dashboard. One file, no build step |
| `LICENSE` | Apache-2.0 |
| `tests/run_tests.py` | The seven situations and the twelve checks |
| `tests/results.json` | Every answer from the last run |
| `tests/vaults/case-1` to `case-7` | The notes and history each case left |
