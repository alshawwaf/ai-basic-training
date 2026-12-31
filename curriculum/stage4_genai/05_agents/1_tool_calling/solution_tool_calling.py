# Tool Calling
#
# Two tools, their descriptions, and the program between the model and the tools.
# The model only writes text. This script parses it, checks it and runs the tool.
#
# Runs without a key: prepared answers then stand in for the model. For a live model set
# ONE provider in your terminal, as in the lesson Working with LLM APIs.

import contextlib
import io
import ipaddress
import json
import os
import sys

# The shared LLM client, llm_client.py, is two folders up from this script.
sys.path.append(os.path.join(os.path.dirname(__file__), "..", ".."))
# The training site runs a temporary copy, started in this folder, so look from here too.
sys.path.append(os.path.join("..", ".."))
from llm_client import get_client


# ============================================================
#   The two tools: ordinary Python functions that return text
# ============================================================

REPUTATION = {
    "198.51.100.23": "malicious, high confidence: password guessing against VPN gateways",
    "192.0.2.80": "clean: content network, seen for 6 years",
}
# (hours ago, source, target, port, action, how many times)
FIREWALL_LOG = [
    (2, "198.51.100.23", "vpn-gw", 443, "drop", 96),
    (2, "198.51.100.23", "vpn-gw", 443, "accept", 2),
    (30, "198.51.100.23", "mail-01", 25, "drop", 11),
    (1, "192.0.2.80", "proxy-01", 443, "accept", 340),
]


def ip_reputation(ip):
    return f"{ip}: {REPUTATION.get(ip, 'unknown, no record')}"


def search_firewall_log(ip, hours):
    rows = [row for row in FIREWALL_LOG if row[1] == ip and row[0] <= hours]
    if not rows:
        return f"no connections from {ip} in the last {hours} hours"
    return "; ".join(f"{n} x {action} to {target}:{port}"
                     for _, _, target, port, action, n in rows)


FUNCTIONS = {"ip_reputation": ip_reputation, "search_firewall_log": search_firewall_log}

# What the model gets to read about them: name, description, parameters.
TOOLS = [
    {
        "name": "ip_reputation",
        "description": "Looks up whether a public IP address is known to be malicious. "
                       "Use it to judge an unknown address. It knows nothing about your own network.",
        "parameters": {
            "type": "object",
            "properties": {"ip": {"type": "string", "description": "One IPv4 address"}},
            "required": ["ip"],
        },
    },
    {
        "name": "search_firewall_log",
        "description": "Counts the connections of one source address in our firewall log. "
                       "Use it to see what an address did here. It does not say who owns the address.",
        "parameters": {
            "type": "object",
            "properties": {
                "ip": {"type": "string", "description": "One IPv4 address"},
                "hours": {"type": "integer", "description": "How far to look back, 1 to 168"},
            },
            "required": ["ip", "hours"],
        },
    },
]

SYSTEM = f"""You help a security analyst. You can ask for these tools:
{json.dumps(TOOLS, indent=1)}

Answer ONLY with one JSON object, no prose and no code fence. Either
  {{"tool": "<name>", "arguments": {{...}}}}   to ask for a tool, or
  {{"answer": "<one or two sentences>"}}      when you can answer.
Ask for one tool at a time. If no tool is needed, answer at once."""


# ============================================================
#   The model: live, or prepared answers when no provider is set
# ============================================================

QUESTIONS = [
    "Is 198.51.100.23 known to be malicious?",
    "What did 198.51.100.23 do on our firewall in the last 24 hours?",
    "Which port does HTTPS use?",
]


class ReplayModel:
    """Has chat() like the real client, but hands out answers that were written for this script."""
    ANSWERS = {
        QUESTIONS[0]: [
            '{"tool": "ip_reputation", "arguments": {"ip": "198.51.100.23"}}',
            '{"answer": "Yes. It is rated malicious with high confidence, for password guessing '
            'against VPN gateways."}'],
        QUESTIONS[1]: [
            '{"tool": "search_firewall_log", "arguments": {"ip": "198.51.100.23", "hours": 24}}',
            '{"answer": "It tried the VPN gateway 98 times. 96 attempts were dropped and 2 were '
            'accepted, so look at those two."}'],
        QUESTIONS[2]: ['{"answer": "HTTPS uses TCP port 443."}'],
    }

    def chat(self, system, messages, max_tokens=600):
        turn = sum(m["role"] == "assistant" for m in messages)
        return self.ANSWERS[messages[0]["content"]][turn]


def connect(replay):
    hint = io.StringIO()
    with contextlib.redirect_stdout(hint):      # the client explains the set-up at length
        provider, client = get_client()
    if client is not None:
        print(f"MODEL: live, {provider}")
        return client
    print("MODEL: replay. No provider is set, so prepared answers stand in for a live model.")
    print("       The parser, the checks and the tools below are real and run now.")
    return replay


# ============================================================
#   The program between the model and the tools
# ============================================================

def parse(text):
    """Turn the text of the model into a dict, or raise ValueError."""
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`").removeprefix("json").strip()
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        raise ValueError("this is not JSON")
    if not isinstance(data, dict) or ("tool" in data) == ("answer" in data):
        raise ValueError("expected either 'tool' or 'answer'")
    return data


def check(call):
    """Raise ValueError unless this call may run."""
    schema = {tool["name"]: tool["parameters"] for tool in TOOLS}.get(call["tool"])
    if schema is None:
        raise ValueError(f"there is no tool '{call['tool']}'")
    args = call.get("arguments")
    if not isinstance(args, dict):
        raise ValueError("'arguments' must be an object")
    missing = [name for name in schema["required"] if name not in args]
    extra = [name for name in args if name not in schema["properties"]]
    if missing or extra:
        raise ValueError(f"missing {missing}, not expected {extra}")
    try:
        ipaddress.IPv4Address(args["ip"])
    except ValueError:
        raise ValueError(f"'{args['ip']}' is not an IPv4 address")
    hours = args.get("hours", 1)
    if type(hours) is not int or not 1 <= hours <= 168:
        raise ValueError(f"hours must be a whole number from 1 to 168, not {hours!r}")
    return args


def run_tool(call):
    """Check and run one call. The result is always text, also for a refusal."""
    try:
        args = check(call)      # first check, then act
    except ValueError as err:
        return f"ERROR: {err}"
    return FUNCTIONS[call["tool"]](**args)


if __name__ == "__main__":
    model = connect(ReplayModel())

    print("\n##SECTION:Task 1: What the model reads about the tools##")
    for tool in TOOLS:
        print(f"{tool['name']}({', '.join(tool['parameters']['properties'])})")
        print(f"   {tool['description']}")
    print(f"\nThe system prompt has {len(SYSTEM)} characters, about {len(SYSTEM) // 4} tokens.")
    print("It travels with every call, also when no tool is used.")

    print("\n##SECTION:Task 2: Three questions, from text to action and back##")
    for question in QUESTIONS:
        messages = [{"role": "user", "content": question}]
        print(f"\nQUESTION       {question}")
        for _ in range(2):      # one tool call at most, then the answer
            raw = model.chat(system=SYSTEM, messages=messages, max_tokens=600)
            print(f"MODEL WRITES   {raw}")
            try:
                reply = parse(raw)
            except ValueError as err:
                print(f"PROGRAM        cannot use this: {err}")
                break
            if "answer" in reply:
                break
            result = run_tool(reply)
            print(f"PROGRAM RUNS   {reply['tool']} -> {result}")
            messages.append({"role": "assistant", "content": raw})
            messages.append({"role": "user", "content": f"TOOL RESULT: {result}"})

    print("\n##SECTION:Task 3: Seven calls that a model could write##")
    print("The same checks, on answers written by hand. No model is involved.\n")
    WRITTEN = [
        '{"tool": "ip_reputation", "arguments": {"ip": "192.0.2.80"}}',
        '{"tool": "block_ip", "arguments": {"ip": "192.0.2.80"}}',
        '{"tool": "search_firewall_log", "arguments": {"ip": "192.0.2.80"}}',
        '{"tool": "search_firewall_log", "arguments": {"ip": "192.0.2.80", "hours": "a week"}}',
        '{"tool": "ip_reputation", "arguments": {"ip": "10.0.0.999"}}',
        '{"tool": "ip_reputation", "arguments": {"ip": "203.0.113.9"}}',
        'I would check the reputation of 192.0.2.80 first.',
    ]
    ran = 0
    for text in WRITTEN:
        try:
            result = run_tool(parse(text))
        except ValueError as err:
            result = f"ERROR: {err}"
        ran += not result.startswith("ERROR")
        print(f"{text}\n   -> {result}")
    print(f"\n{ran} of {len(WRITTEN)} calls ran. Each refusal is text that the model can read and repair.")

    print("\nDone: the model wrote text, and your program decided what happened.")
