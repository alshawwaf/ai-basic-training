# Several Agents
#
# The same job done three ways: one agent, an orchestrator with four helpers, and a fixed
# workflow. Then the arithmetic of long chains, and the actions that wait for a person.
#
# Runs without a key: a small stand-in then plays the model. For a live model set
# ONE provider in your terminal, as in the lesson Working with LLM APIs.

import contextlib
import io
import json
import os
import random
import re
import sys
from concurrent.futures import ThreadPoolExecutor

# The shared LLM client, llm_client.py, is two folders up from this script.
sys.path.append(os.path.join(os.path.dirname(__file__), "..", ".."))
# The training site runs a temporary copy, started in this folder, so look from here too.
sys.path.append(os.path.join("..", ".."))
from llm_client import get_client

ADDRESSES = ["198.51.100.23", "192.0.2.80", "203.0.113.50", "198.51.100.77"]
BAD = {"198.51.100.23": "password guessing", "203.0.113.50": "port scans"}
JOB = "Investigate each of these addresses and say which ones to block: " + ", ".join(ADDRESSES)
PRICE_IN, PRICE_OUT = 3.00, 15.00       # dollars per million tokens, Claude Sonnet 4.6, December 2026


def tokens(text):
    """An estimate that is good enough here: four characters are one token."""
    return len(text) // 4


# ============================================================
#   Three tools that read
# ============================================================

def ip_reputation(ip):
    return f"{ip}: {'malicious, ' + BAD[ip] if ip in BAD else 'clean, no reports'}"


def firewall_log(ip):
    action = "drop" if ip in BAD else "accept"
    return "\n".join(f"02:{m:02d} {ip} -> 10.1.0.{m % 9 + 1}:443 {action}" for m in range(0, 60, 3))


def login_log(ip):
    if ip != "198.51.100.23":
        return f"no logins from {ip}"
    return "\n".join(f"01:{m:02d} j.weber from {ip} {'SUCCESS' if m == 52 else 'FAILED'}" for m in range(30, 53, 2))


TOOLS = {f.__name__: f for f in (ip_reputation, firewall_log, login_log)}

AGENT = """You investigate IP addresses with these tools, each takes one argument "ip":
  ip_reputation   is the address known to be malicious
  firewall_log    what the address did on our firewall
  login_log       logins from the address
Use all three for every address in the task, one tool at a time. Answer ONLY with one JSON object, no code fence:
  {"tool": "<name>", "arguments": {"ip": "<address>"}}  or, when all is checked,
  {"answer": "<one short sentence for each address, with 'block' or 'leave'>"}"""
PLANNER = """You split a job into independent tasks for helpers. Each helper sees only its own task.
Answer ONLY with one JSON object, no code fence: {"tasks": ["<complete task>", ...]}"""
WRITER = "You get findings about IP addresses. Write one short sentence for each address, with 'block' or 'leave'."


# ============================================================
#   The model: live, or a stand-in that follows the instructions by rule
# ============================================================

class ReplayModel:
    """Has chat() like the real client. A rule picks the next step. It is no language model."""
    def chat(self, system, messages, max_tokens=600):
        job, text = messages[0]["content"], "\n".join(m["content"] for m in messages)
        ips = list(dict.fromkeys(re.findall(r"\d+\.\d+\.\d+\.\d+", job.split("FINDINGS")[0])))
        if system == PLANNER:
            return json.dumps({"tasks": [f"Investigate {ip} and say whether to block it." for ip in ips]})
        verdict = " ".join(f"{ip}: {'block' if f'{ip}: malicious' in text or f'{ip}: block' in text else 'leave'}."
                           for ip in ips)
        if system == WRITER:
            return verdict
        steps = [(tool, ip) for ip in ips for tool in TOOLS]
        done = sum(m["role"] == "assistant" for m in messages)
        if done == len(steps):
            return json.dumps({"answer": verdict})
        return json.dumps({"tool": steps[done][0], "arguments": {"ip": steps[done][1]}})


def connect(replay):
    hint = io.StringIO()
    with contextlib.redirect_stdout(hint):      # the client explains the set-up at length
        provider, client = get_client()
    if client is not None:
        print(f"MODEL: live, {provider}")
        return client
    print("MODEL: stand-in. No provider is set, so a rule picks the next step instead of a live model.")
    print("       The tools, the contexts and the counting are real and run now.")
    return replay


# ============================================================
#   One call, one agent, and what they cost
# ============================================================

class Meter:
    """Counts the calls and tokens of one design. "chain" is the longest row of calls that must wait."""
    def __init__(self):
        self.calls = self.sent = self.fresh = self.written = self.chain = 0

    def add(self, *others, parallel=False):
        for other in others:
            self.calls, self.sent = self.calls + other.calls, self.sent + other.sent
            self.fresh, self.written = self.fresh + other.fresh, self.written + other.written
        self.chain += max(o.chain for o in others) if parallel else sum(o.chain for o in others)

    def cost(self, cached=False):
        """With a prompt cache, new text costs 1.25 times the price and repeated text a tenth."""
        read = self.fresh * 1.25 + (self.sent - self.fresh) * 0.1 if cached else self.sent
        return (read * PRICE_IN + self.written * PRICE_OUT) / 1e6


def ask(model, meter, system, messages):
    reply = model.chat(system=system, messages=messages, max_tokens=600)
    meter.calls, meter.chain = meter.calls + 1, meter.chain + 1
    sizes = [tokens(system)] + [tokens(m["content"]) for m in messages]
    meter.sent += sum(sizes)
    meter.fresh += sum(sizes if len(messages) == 1 else sizes[-2:])     # the rest went out before
    meter.written += tokens(reply)
    return reply


def load(text):
    return json.loads(text.strip().strip("`").removeprefix("json"))


def run_agent(model, task, max_turns=20):
    """The loop of the lab The Agent Loop. Returns (answer, meter)."""
    meter, messages = Meter(), [{"role": "user", "content": task}]
    for _ in range(max_turns):
        raw = ask(model, meter, AGENT, messages)
        try:
            reply = load(raw)
            if "answer" in reply:
                return reply["answer"], meter
            result = TOOLS[reply["tool"]](**reply["arguments"])
        except (ValueError, KeyError, TypeError) as err:
            result = f"ERROR: {type(err).__name__} {err}"
        messages += [{"role": "assistant", "content": raw}, {"role": "user", "content": f"TOOL RESULT: {result}"}]
    return "no answer within the turn limit", meter


# ============================================================
#   Three designs for the same job
# ============================================================

def orchestrate(model, job):
    """Plan, start one helper for each task at the same time, then join the reports."""
    meter = Meter()
    plan = ask(model, meter, PLANNER, [{"role": "user", "content": job}])
    tasks = load(plan)["tasks"]
    with ThreadPoolExecutor(max_workers=4) as pool:
        reports = list(pool.map(lambda task: run_agent(model, task), tasks))
    meter.add(*(m for _, m in reports), parallel=True)
    findings = "\n".join(report for report, _ in reports)
    print(f"{len(tasks)} helpers. The orchestrator gets reports and no logs:")
    print(findings + "\n")
    question = f"{job}\nFINDINGS\n{findings}"
    return ask(model, meter, WRITER, [{"role": "user", "content": question}]), meter


def workflow(model, job):
    """The steps are known, so code does them. The model writes one text at the end."""
    meter = Meter()
    findings = "\n".join(tool(ip) for ip in ADDRESSES for tool in TOOLS.values())
    question = f"{job}\nFINDINGS\n{findings}"
    return ask(model, meter, WRITER, [{"role": "user", "content": question}]), meter


def chance(p, steps, tries=1, runs=20_000, seed=7):
    """Play a chain many times. A step fails for good only if all its tries fail."""
    rng, good = random.Random(seed), 0
    for _ in range(runs):
        good += all(any(rng.random() < p for _ in range(tries)) for _ in range(steps))
    return good / runs


# What a tool may do without a question. Everything that is not in the list waits for a person.
MAY_RUN = {"ip_reputation", "firewall_log", "login_log", "add_ticket_note"}


if __name__ == "__main__":
    model = connect(ReplayModel())
    results = {}

    print("\n##SECTION:Task 1: One agent does it all##")
    print(JOB + "\n")
    text, results["One agent"] = run_agent(model, JOB)
    print(text)

    print("\n##SECTION:Task 2: An orchestrator and helpers##")
    text, results["Orchestrator, helpers"] = orchestrate(model, JOB)
    print(text)

    print("\n##SECTION:Task 3: A fixed workflow##")
    text, results["Fixed workflow"] = workflow(model, JOB)
    print(text)

    print("\n##SECTION:Task 4: What each design costs##")
    print(f"{'':<23}{'calls':>6}{'chain':>7}{'sent':>8}{'repeated':>10}{'cost':>9}{'with cache':>12}")
    for name, m in results.items():
        print(f"{name:<23}{m.calls:>6}{m.chain:>7}{m.sent:>8,}{m.sent - m.fresh:>10,}"
              f"{'$' + format(m.cost(), '.4f'):>9}{'$' + format(m.cost(cached=True), '.4f'):>12}")
    print("\ncalls = calls of the model, chain = the most calls that wait for each other,")
    print("sent and repeated = tokens, with cache = as if all repeated text came from the prompt cache")

    print("\n##SECTION:Task 5: Every step has to be right##")
    print(f"{'chance of one step':<22}{'5 steps':>10}{'10 steps':>10}{'20 steps':>10}")
    for p in (0.99, 0.95, 0.90):
        print(f"{p:<22.0%}" + "".join(f"{p ** n:>10.1%}" for n in (5, 10, 20)))
    print(f"\nPlayed 20,000 times, 20 steps at 95%: {chance(0.95, 20):.1%} of the runs have no wrong step.")
    print(f"With a check that catches each mistake and one more try: {chance(0.95, 20, tries=2):.1%}.")

    print("\n##SECTION:Task 6: Who may act?##")
    proposed = [("add_ticket_note", "2291: password guessing, one success"),
                ("block_ip", "198.51.100.23"), ("block_ip", "203.0.113.50"), ("disable_user", "j.weber")]
    for tool, target in proposed:
        print(f"{'runs now' if tool in MAY_RUN else 'WAITS FOR A PERSON':<20}{tool:<17}{target}")

    print("\nDone: helpers cost more calls. They pay off when the parts are large and independent.")
