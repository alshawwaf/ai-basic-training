# The Agent Loop
#
# A model, four tools and a loop with hard stops. The script counts what every turn sends.
#
# Runs without a key: prepared answers then stand in for the model. For a live model set
# ONE provider in your terminal, as in the lesson Working with LLM APIs.

import contextlib
import io
import json
import os
import sys

# The shared LLM client, llm_client.py, is two folders up from this script.
sys.path.append(os.path.join(os.path.dirname(__file__), "..", ".."))
# The training site runs a temporary copy, started in this folder, so look from here too.
sys.path.append(os.path.join("..", ".."))
from llm_client import get_client

TASK = ("Ticket 2291: many failed logins from 198.51.100.23 on vpn-gw last night. "
        "Did anybody get in, and what should I do first?")

PRICE_IN, PRICE_OUT = 3.00, 15.00       # dollars per million tokens, Claude Sonnet 4.6, December 2026


def tokens(text):
    """An estimate that is good enough here: four characters are one token."""
    return len(text) // 4


# ============================================================
#   Four tools. "health" lets the login log fail on purpose.
# ============================================================

health = {"login_log": "ok", "calls": 0}


def ip_reputation(ip):
    return f"{ip}: malicious, high confidence. Password guessing against VPN gateways."


def search_firewall_log(ip, hours):
    return f"{ip}, last {hours} h: 96 x drop to vpn-gw:443, 2 x accept to vpn-gw:443 at 01:52 and 01:57"


def search_login_log(gateway, hours):
    health["calls"] += 1
    if health["login_log"] == "down":
        return "ERROR: the log server does not answer"
    if health["login_log"] == "slow" and hours > 6:
        return f"ERROR: timeout after 30 s, {hours} hours are too much. Try 6 hours or less."
    names = ["admin", "backup", "test", "scanner", "vpnuser", "a.meier", "j.weber"]
    lines = [f"01:{30 + i:02d} {names[i % 7]} from 198.51.100.23 FAILED wrong password" for i in range(22)]
    lines += ["01:52 j.weber from 198.51.100.23 SUCCESS, no second factor asked",
              "01:57 j.weber from 198.51.100.23 SUCCESS, no second factor asked"]
    return f"{gateway}, last {hours} h, {len(lines)} entries:\n" + "\n".join(lines)


def user_info(user):
    return f"{user}: finance, laptop fin-lt-07, rights on the share 'payroll', at home this week"


FUNCTIONS = {f.__name__: f for f in (ip_reputation, search_firewall_log, search_login_log, user_info)}

SYSTEM = """You investigate security tickets. You can ask for these tools:
  ip_reputation(ip)                 is a public address known to be malicious
  search_firewall_log(ip, hours)    connections of one source address, hours is a whole number
  search_login_log(gateway, hours)  logins on one VPN gateway, each with user, source and result
  user_info(user)                   department, device and rights of one user
Answer ONLY with one JSON object, no prose and no code fence. Either
  {"tool": "<name>", "arguments": {...}}  to ask for ONE tool, or
  {"answer": "<at most three sentences>"} as soon as the ticket is answered.
If a tool returns an ERROR, change the call or say what you could not check."""


# ============================================================
#   The model: live, or prepared answers when no provider is set
# ============================================================

def call_text(tool, **arguments):
    return json.dumps({"tool": tool, "arguments": arguments})


VERDICT = json.dumps({"answer": "Yes. j.weber logged in at 01:52 and 01:57 from a malicious address, without a "
                                "second factor. First end the VPN sessions of j.weber and reset the password."})
SHORT = json.dumps({"answer": "Yes. j.weber logged in at 01:52 and 01:57 from that address, without a second "
                              "factor. First end the VPN sessions of j.weber and reset the password."})
REPLAY = {
    "careful": [call_text("ip_reputation", ip="198.51.100.23"),
                call_text("search_firewall_log", ip="198.51.100.23", hours=24),
                call_text("search_login_log", gateway="vpn-gw", hours=24),
                call_text("user_info", user="j.weber"), VERDICT],
    "direct": [call_text("search_login_log", gateway="vpn-gw", hours=24), SHORT],
    "slow log": [call_text("search_login_log", gateway="vpn-gw", hours=24),
                 call_text("search_login_log", gateway="vpn-gw", hours=6), SHORT],
    "dead log": [call_text("search_login_log", gateway="vpn-gw", hours=24)] * 20,
}


class ReplayModel:
    """Has chat() like the real client, but hands out answers that were written for this script."""
    path = "careful"

    def chat(self, system, messages, max_tokens=600):
        turn = sum(m["role"] == "assistant" for m in messages)
        return REPLAY[self.path][turn]


def connect(replay):
    hint = io.StringIO()
    with contextlib.redirect_stdout(hint):      # the client explains the set-up at length
        provider, client = get_client()
    if client is not None:
        print(f"MODEL: live, {provider}")
        return client
    print("MODEL: replay. No provider is set, so prepared answers stand in for a live model.")
    print("       The loop, the tools, the stops and the counting are real and run now.")
    return replay


# ============================================================
#   The loop
# ============================================================

def run_tool(call):
    """The result is always text. A wrong call becomes an ERROR to read."""
    try:
        return str(FUNCTIONS[call["tool"]](**call["arguments"]))
    except (KeyError, TypeError, ValueError) as err:
        return f"ERROR: this call cannot run: {type(err).__name__} {err}"


def run_agent(model, task, max_turns=8, same_call_limit=3, budget=20_000):
    """Ask, act, append. Returns (reason for the stop, answer, turns, sent, cost)."""
    messages = [{"role": "user", "content": task}]
    seen, sent_total, written_total, answer, why = [], 0, 0, None, "turn limit"
    print(f"{'turn':<6}{'sent':>6}{'so far':>8}   the model writes")
    for turn in range(1, max_turns + 1):
        sent = tokens(SYSTEM) + sum(tokens(m["content"]) for m in messages)
        if sent_total + sent > budget:
            why, turn = "token budget", turn - 1        # this turn never started
            break
        raw = model.chat(system=SYSTEM, messages=messages, max_tokens=600)
        sent_total, written_total = sent_total + sent, written_total + tokens(raw)
        try:
            reply = json.loads(raw.strip().strip("`").removeprefix("json"))
            if not isinstance(reply, dict):
                raise ValueError
        except ValueError:
            reply = {"tool": "none", "arguments": {}}       # becomes an ERROR text
        if "answer" in reply:
            print(f"{turn:<6}{sent:>6}{sent_total:>8}   the answer")
            answer, why = reply["answer"], "answered"
            break
        name, args = reply.get("tool"), reply.get("arguments", {})
        print(f"{turn:<6}{sent:>6}{sent_total:>8}  ", name, json.dumps(args))
        seen.append(raw)
        if seen.count(raw) >= same_call_limit:
            why = f"same call {same_call_limit} times"
            break
        result = run_tool(reply)
        if result.startswith("ERROR"):
            print(f"{'':<23}{result}")
        messages += [{"role": "assistant", "content": raw},
                     {"role": "user", "content": f"TOOL RESULT: {result}"}]
    cost = (sent_total * PRICE_IN + written_total * PRICE_OUT) / 1e6
    print(f"STOP: {why}. {turn} turns, {sent_total} tokens sent, "
          f"{written_total} written, ${cost:.4f}")
    print(f"ANSWER: {answer or 'none, a person has to look at this ticket'}")
    return why, answer, turn, sent_total, cost


if __name__ == "__main__":
    replay = ReplayModel()
    model = connect(replay)

    print("\n##SECTION:Task 1: One ticket, turn by turn##")
    print(TASK + "\n")
    replay.path = "careful"
    first = run_agent(model, TASK)

    print("\n##SECTION:Task 2: The same ticket again##")
    print("Nothing in the task has changed. The path may.\n")
    replay.path = "direct"
    second = run_agent(model, TASK)
    print(f"\nTokens sent: {first[3]} in the first run, {second[3]} in the second.")
    print(f"1,000 such tickets a day: ${first[4] * 1000:.2f} or ${second[4] * 1000:.2f} a day.")

    print("\n##SECTION:Task 3: A tool that fails, and says how to repair it##")
    health["login_log"] = "slow"
    replay.path = "slow log"
    run_agent(model, TASK)

    print("\n##SECTION:Task 4: A tool that never works##")
    health["login_log"] = "down"
    replay.path = "dead log"
    print("Only the turn limit is switched on:\n")
    loose = run_agent(model, TASK, same_call_limit=99)
    print("\nNow the program also stops at the third identical call:\n")
    strict = run_agent(model, TASK)
    print(f"\nTurns: {loose[2]} against {strict[2]}. Tokens sent: {loose[3]} against {strict[3]}.")

    print("\nDone: the model chose the steps, and your loop decided when to stop.")
