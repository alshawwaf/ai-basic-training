# Lab: A Server for Tools (MCP)

You write a tool server and its client with Python alone. The two run as separate processes and exchange one line of JSON at a time. No key is needed.

## Step 1: Take the frame

Open the tab **Compare** and copy the script into a new file `03_mcp_server.py`, in the folder `curriculum/stage4_genai/05_agents/3_mcp_server/`. The file holds both programs. Started normally it is the client. The client starts the same file again with `--server`. Delete the functions `answer` and `serve`.

## Step 2: Check the version

Since July 2026 every request names its protocol version and the abilities of the client in `_meta`. The first half of `answer` deals with that. The old greeting gets an error that names the version, as the specification asks, because an old client can show that text to its user.

```python
def answer(request):
    """Return (result, error) for one request. Exactly one of the two is None."""
    params = request.get("params", {})
    meta = params.get("_meta", {})
    asked = meta.get(META + "protocolVersion")
    method = request.get("method")
    if method == "initialize":      # the greeting of clients up to version 2025-11-25
        return None, {"code": -32601, "message": f"No handshake, I speak {VERSION}"}
    if asked is None or META + "clientCapabilities" not in meta:
        return None, {"code": -32602, "message": "Version or capabilities missing"}
    if asked != VERSION:
        return None, {"code": -32022, "message": "Unsupported protocol version",
                      "data": {"supported": [VERSION], "requested": asked}}
```

## Step 3: Answer the three messages

```python
    if method == "server/discover":
        return {"supportedVersions": [VERSION], "capabilities": {"tools": {}},
                "ttlMs": 3600000, "cacheScope": "public"}, None
    if method == "tools/list":
        return {"tools": TOOLS, "ttlMs": 300000, "cacheScope": "public"}, None
    if method == "tools/call":
        name, args = params.get("name"), params.get("arguments", {})
        if name not in FUNCTIONS:
            return None, {"code": -32602, "message": f"Unknown tool: {name}"}
        try:
            text, failed = FUNCTIONS[name](**args), False
        except (TypeError, ValueError) as err:      # for the model to read
            text, failed = f"{err}", True
        return {"content": [{"type": "text", "text": text}], "isError": failed}, None
    return None, {"code": -32601, "message": f"Method not found: {method}"}
```

Look at the two kinds of failure. An unknown tool is an error of the protocol. A tool that ran and failed is a result with `isError`, because the model should read it.

## Step 4: Serve

```python
def serve():
    for line in sys.stdin:                      # ends when the client closes the pipe
        request = json.loads(line)
        result, error = answer(request)
        reply = {"jsonrpc": "2.0", "id": request.get("id")}
        if error:
            reply["error"] = error
        else:
            info = {"name": "soc-tools", "version": "1.0"}
            reply["result"] = {"resultType": "complete", **result,
                               "_meta": {META + "serverInfo": info}}
        print(json.dumps(reply), flush=True)    # stdout carries only messages
```

One forgotten `print` for debugging breaks the connection, because stdout belongs to the messages. Write logs to `sys.stderr`. Without `flush=True` the reply waits in a buffer and the client waits for ever.

## Step 5: Run it

Start the file. `-->` is the client and `<--` the server:

```text
--> {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "block_ip", ...}}
<-- {"jsonrpc": "2.0", "id": 5, "error": {"code": -32602, "message": "Unknown tool: block_ip"}}
```

In Task 4 the loop of the last lab uses the server. The model asks for the team "SOC", reads the error with the valid names, and tries "soc".

## Step 6: Add a tool

Write a function `ticket_owner(ticket)`, add it to `FUNCTIONS` and describe it in `TOOLS`. Run the file again. `tools/list` now shows three tools, and you did not touch the client.
