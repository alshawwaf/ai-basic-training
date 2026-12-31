# A Server for Tools (MCP)
#
# One file, two programs. Started normally it is the client. It starts itself a second time
# with "--server", and the two exchange JSON-RPC messages, one per line, over stdin and stdout.
# Standard library only, so that you see every byte. Real projects use the official SDK.
#
# Follows the MCP specification of 2026-07-28 for the parts it shows.
# Runs without a key: prepared answers then stand in for the model in the last task.

import contextlib
import io
import json
import os
import subprocess
import sys
import textwrap

VERSION = "2026-07-28"
META = "io.modelcontextprotocol/"


# ============================================================
#   The server: it answers messages and knows nothing about a model
# ============================================================

def ip_reputation(ip):
    known = {"198.51.100.23": "malicious, high confidence", "192.0.2.80": "clean"}
    return known.get(ip, "unknown, no record")


def open_tickets(team):
    tickets = {"soc": "2291 failed logins on vpn-gw; 2294 new admin account", "network": "2288 slow link"}
    if team not in tickets:
        raise ValueError(f"no team '{team}'. Teams: {', '.join(tickets)}")
    return tickets[team]


def schema(field, text):
    return {"type": "object", "properties": {field: {"type": "string", "description": text}},
            "required": [field]}


TOOLS = [
    {"name": "ip_reputation", "description": "Is a public IP address known to be malicious?",
     "inputSchema": schema("ip", "One IPv4 address")},
    {"name": "open_tickets", "description": "Lists the open tickets of one team.",
     "inputSchema": schema("team", "Name of the team, for example soc")},
]
FUNCTIONS = {"ip_reputation": ip_reputation, "open_tickets": open_tickets}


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


# ============================================================
#   The client: it starts the server and sends requests
# ============================================================

class Client:
    def __init__(self, show=True):
        self.show, self.count = show, 0
        self.server = subprocess.Popen([sys.executable, os.path.abspath(__file__), "--server"],
                                       stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)

    def ask(self, method, version=VERSION, **params):
        self.count += 1
        params["_meta"] = {META + "protocolVersion": version, META + "clientCapabilities": {},
                           META + "clientInfo": {"name": "lab-client", "version": "1.0"}}
        request = {"jsonrpc": "2.0", "id": self.count, "method": method, "params": params}
        self.server.stdin.write(json.dumps(request) + "\n")
        self.server.stdin.flush()
        reply = json.loads(self.server.stdout.readline())
        if self.show:
            print(f"\n--> {short(request)}\n<-- {short(reply)}")
        return reply

    def close(self):
        self.server.stdin.close()
        return self.server.wait(timeout=10)


def short(message):
    """One message for the screen: _meta left out, long lines wrapped. On the wire it is one line."""
    copy = json.loads(json.dumps(message))
    for part in ("params", "result"):
        copy.get(part, {}).pop("_meta", None)
    if copy.get("params") == {}:
        del copy["params"]
    return textwrap.fill(json.dumps(copy), 100, subsequent_indent="      ", break_long_words=False)


# ============================================================
#   A model behind the client: live, or prepared answers
# ============================================================

QUESTION = "Which tickets does the SOC team have open? Answer in one sentence."


class ReplayModel:
    """Has chat() like the real client, but hands out answers that were written for this script."""
    ANSWERS = ['{"tool": "open_tickets", "arguments": {"team": "SOC"}}',
               '{"tool": "open_tickets", "arguments": {"team": "soc"}}',
               '{"answer": "Two: 2291, failed logins on vpn-gw, and 2294, a new admin account."}']

    def chat(self, system, messages, max_tokens=600):
        return self.ANSWERS[sum(m["role"] == "assistant" for m in messages)]


def connect(replay):
    # The shared LLM client is two folders up. The training site starts a copy of this script in this folder.
    sys.path.append(os.path.join(os.path.dirname(__file__), "..", ".."))
    sys.path.append(os.path.join("..", ".."))
    from llm_client import get_client
    with contextlib.redirect_stdout(io.StringIO()):     # the client explains the set-up at length
        provider, client = get_client()
    if client is not None:
        print(f"MODEL: live, {provider}")
        return client
    print("MODEL: replay. No provider is set, so prepared answers stand in for a live model.")
    print("       The server, the messages and the tools are real and run now.")
    return replay


def run_agent(model, client, question, max_turns=5):
    """The loop of the last lab. Only two lines know that the tools come from a server."""
    client.show = False
    tools = client.ask("tools/list")["result"]["tools"]                                     # line 1
    client.show = True
    print(f"The program asks for the list again and gives {len(tools)} tools to the model.")
    system = (f"You can ask for these tools:\n{json.dumps(tools)}\nAnswer ONLY with one JSON object: "
              '{"tool": "<name>", "arguments": {...}} or {"answer": "<text>"}. No code fence.')
    messages = [{"role": "user", "content": question}]
    for _ in range(max_turns):
        raw = model.chat(system=system, messages=messages, max_tokens=600)
        print(f"\nMODEL WRITES  {raw}")
        try:
            reply = json.loads(raw.strip().strip("`").removeprefix("json"))
            if "answer" in reply:
                return reply["answer"]
            back = client.ask("tools/call", name=reply["tool"], arguments=reply["arguments"])   # line 2
            text = back["result"]["content"][0]["text"] if "result" in back else back["error"]["message"]
        except (ValueError, KeyError, TypeError):
            text = "ERROR: this was not the JSON object I asked for"
        messages += [{"role": "assistant", "content": raw},
                     {"role": "user", "content": f"TOOL RESULT: {text}"}]
    return "none, the turn limit was reached"


if __name__ == "__main__":
    if "--server" in sys.argv:
        serve()
        sys.exit()

    model = connect(ReplayModel())
    client = Client()

    print("\n##SECTION:Task 1: Who are you, and what can you do?##")
    print("--> is a line the client writes, <-- a line the server answers. _meta is left out here.")
    client.ask("server/discover")
    client.ask("tools/list")

    print("\n##SECTION:Task 2: Call a tool, rightly and wrongly##")
    client.ask("tools/call", name="ip_reputation", arguments={"ip": "198.51.100.23"})
    print("\nThe tool ran and failed. The answer is a result with isError, for the model to read:")
    client.ask("tools/call", name="open_tickets", arguments={"team": "sales"})
    print("\nThe tool does not exist. The answer is an error of the protocol, for the program:")
    client.ask("tools/call", name="block_ip", arguments={"ip": "198.51.100.23"})

    print("\n##SECTION:Task 3: Two versions meet##")
    print("A client that names an older version learns what the server supports:")
    client.ask("tools/list", version="2025-11-25")
    print("\nA client from before 2026-07-28 starts with a greeting that no longer exists:")
    client.ask("initialize", version="2025-11-25")

    print("\n##SECTION:Task 4: Put the loop behind the client##")
    print(f"QUESTION: {QUESTION}")
    print(f"\nANSWER: {run_agent(model, client, QUESTION)}")

    print(f"\nThe client closes the pipe and the server ends, exit code {client.close()}.")
    print(f"{client.count} requests crossed the pipe.")
    print("\nDone: the client learned about the tools from the server, not from your code.")
