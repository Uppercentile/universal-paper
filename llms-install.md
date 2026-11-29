# Installing the Universal Paper MCP server (for AI agents)

You are installing the official, read-only Universal Paper MCP server. It needs no API key, account or environment variables, and it never signs or writes anything.

## In Claude

Universal Paper is listed in Claude's connector directory: https://claude.ai/directory/universal-paper. Add it from there, or search for "Universal Paper" in Claude's Connectors directory. Guide: https://universalpaper.org/docs/claude/

## In ChatGPT

Universal Paper is listed as a ChatGPT plugin: https://chatgpt.com/plugins/plugin_asdk_app_6b09c3ea78c48191a51566aae625917a. Add it, then type @Universal Paper in a chat. Guide: https://universalpaper.org/docs/chatgpt/

## Preferred: the hosted server (nothing to install)

Add a remote MCP server with Streamable HTTP transport:

- Name: `universal-paper`
- URL: `https://mcp.universalpaper.org/mcp`

Config files that take a URL (Cline, Cursor, VS Code, Windsurf and others):

```json
{
  "mcpServers": {
    "universal-paper": {
      "url": "https://mcp.universalpaper.org/mcp"
    }
  }
}
```

For Cline, save the entry in Cline's own MCP settings file, not in VS Code's `settings.json`:

- Cline app or CLI: `~/.cline/data/settings/cline_mcp_settings.json`
- Cline in VS Code: open the MCP Servers panel and use the Remote Servers tab.

Cline's entry includes the type:

```json
{
  "mcpServers": {
    "universal-paper": {
      "type": "streamableHttp",
      "url": "https://mcp.universalpaper.org/mcp"
    }
  }
}
```

VS Code uses a `servers` key instead, in `.vscode/mcp.json` (workspace) or the user `mcp.json`:

```json
{
  "servers": {
    "universal-paper": {
      "type": "http",
      "url": "https://mcp.universalpaper.org/mcp"
    }
  }
}
```

Or from a terminal: `code --add-mcp '{"name":"universal-paper","type":"http","url":"https://mcp.universalpaper.org/mcp"}'`.

## Alternative: run locally (stdio)

This needs [uv](https://docs.astral.sh/uv/) (`pip install uv`, or see its docs):

```json
{
  "mcpServers": {
    "universal-paper": {
      "command": "uvx",
      "args": ["universal-paper-mcp"]
    }
  }
}
```

Without uv: `pip install universal-paper-mcp`, then use `"command": "universal-paper-mcp"` with no args.

## Check that it works

1. Call `list_terms`. It should return 16 Terms, such as `UP:Admin-Fee`.
2. Call `simulate_amendment` with `bundle: "example:mandate-cap"`, `clause: "price"`, `param: "factor"`, `value: "1.05"`. It should return `"accepted": false` with a reason saying 1.05 is above the maximum 1.02. That is the expected result: the agent's Mandate caps price changes at 2%.
3. Call `simulate_eligibility` with `bundle: "example:what-if"`, `member: "Sample Regional Clinic"`. It should return `"eligible": false`: that member gave notice and its participation was terminated.

Any tool accepts `"example:<name>"` as its bundle: `conventional`, `generative`, `confidential`, `overlay`, `mandate-cap` or `what-if`. The local server also accepts file paths; the hosted one does not.

Docs: https://universalpaper.org/developers/#mcp
