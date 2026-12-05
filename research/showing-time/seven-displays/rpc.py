"""One JSON-RPC call to an MCP server over HTTP. Python 3, no packages."""
import json, urllib.request

def rpc(url, method, params=None):
    body = {"jsonrpc": "2.0", "id": 1, "method": method}
    if params is not None:
        body["params"] = params
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={
        "content-type": "application/json", "accept": "application/json, text/event-stream",
        "user-agent": "research-test/0.1"})
    with urllib.request.urlopen(req, timeout=60) as r:
        text = r.read().decode()
    if text.lstrip().startswith(("event:", "data:")):
        text = [l[5:].strip() for l in text.splitlines() if l.startswith("data:")][-1]
    return json.loads(text)

def tool(url, name, args):
    res = rpc(url, "tools/call", {"name": name, "arguments": args}).get("result", {})
    text = "".join(c.get("text", "") for c in res.get("content", []))
    try:
        return json.loads(text)
    except ValueError:
        return res.get("structuredContent") or text
