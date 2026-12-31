# A Server for Tools (MCP)

Your team has written a good tool for the firewall log. Now the SOC assistant wants it, the coding assistant wants it, and so does the chat program of the help desk. Each has its own way to connect a tool. Without a standard, somebody writes the same connection three times, and again for the next tool.

## A plug that fits everywhere

Count the connections. Four applications and six tools need up to 4 × 6 = 24 pieces of glue code. If all sides speak one protocol, each application learns it once and each tool learns it once: 4 + 6 = 10.

The **Model Context Protocol** (MCP) is such a protocol. Anthropic published it in November 2024. Since December 2025 it belongs to the Agentic AI Foundation, a part of the Linux Foundation. This lesson follows the [specification of 28 July 2026](https://modelcontextprotocol.io/specification/2026-07-28), the current one in December 2026.

## Host, client and server

<div class="lecture-visual"><img src="/static/lecture_assets/ag_host.png" alt="The host contains the model, the loop and two clients. Client 1 talks over stdio to a tool server on the same computer, client 2 talks over HTTP to a tool server that is a web service."><div class="vis-caption">The host holds the model and one client for each server. A server sees the calls it gets, and not the conversation around them.</div></div>

The **host** is the application a person uses. It holds the model and your loop. For each connection it has a **client**, and every client talks to one **server**. The server offers tools. It knows nothing about the model, and it does not need one.

Two ways of transport are part of the standard:

| | stdio | Streamable HTTP |
|:--|:--|:--|
| Where the server runs | On the same computer, started by the client | Anywhere, as a web service |
| How messages travel | One line of JSON each, over stdin and stdout | HTTP requests to one address |
| Good for | A tool for one person | A tool for many users |

## Three messages

The messages use **JSON-RPC**, an older and small standard: a request has a number, a method and parameters, and the reply carries the same number.

<div class="lecture-visual"><img src="/static/lecture_assets/ag_wire.png" alt="Client and server exchange three pairs of messages: server/discover returns version, abilities and name; tools/list returns names, descriptions and schemas; tools/call returns the result as text."><div class="vis-caption">The three messages of the lab. The list brings what the model reads, and the call brings what your program used to run by itself.</div></div>

The answer to `tools/list` holds what you wrote by hand two steps ago: name, description and schema. The program passes it to the model. When the model writes a call, the program sends it as `tools/call`:

```json
{"jsonrpc": "2.0", "id": 4, "method": "tools/call",
 "params": {"name": "open_tickets",
            "arguments": {"team": "soc"}}}
```

Failures come in two kinds. If a tool runs and fails, the reply is a normal result with `isError`, and the model should read it. If the tool does not exist, the reply is a protocol error for the program.

## Older servers say hello first

Many articles and many running servers begin with a message called `initialize`. Up to the version of 25 November 2025, client and server first agreed on a version and then kept a session open.

The version of July 2026 removed this greeting. Each request now names its version in a field called `_meta`, and the server treats every request on its own. `server/discover` answers the question who the server is, but a client may skip it. If a server does not support the version, it says which ones it does. A new client that should also reach old servers has to speak both forms.

## What you still have to add

The lab builds a server in about 60 lines of plain Python, so that you see every message. For a real one, use an [official SDK](https://modelcontextprotocol.io/docs/2026-07-28/sdk): it handles both forms, checks the input and adds the web transport.

MCP describes how to ask for a tool. It does not decide who may ask. For web servers the specification has a section on authorisation, built on OAuth 2.1. The later lesson AI Agent Security + MCP deals with it, and with servers that lie about their tools.

> **Security angle:** A local server runs as a normal program with the rights of the person who starts it. Its tool descriptions also go straight into the prompt of the model. So adding a server means trusting its code and its words. Ask who wrote it, pin the version and read the list of tools before you connect it.

<!-- keeps the two boxes apart -->

> **Takeaway:** MCP separates the tool from the application. A server offers its tools once, and every program that speaks the protocol can find and call them.
