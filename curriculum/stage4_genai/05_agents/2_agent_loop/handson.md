# Lab: The Agent Loop

An agent works on one ticket: did anybody get in through the VPN gateway? You write the loop and its stops, and you count what every turn sends. No key is needed.

## Step 1: Take the frame

Open the tab **Compare** and copy the script into a new file `02_agent_loop.py`, in the folder `curriculum/stage4_genai/05_agents/2_agent_loop/`. Keep the four tools and the prepared answers. Delete `run_tool` and `run_agent`.

## Step 2: A tool never crashes the loop

The result is text in every case. The model can work with an error, and a crashed program cannot.

```python
def run_tool(call):
    """The result is always text. A wrong call becomes an ERROR to read."""
    try:
        return str(FUNCTIONS[call["tool"]](**call["arguments"]))
    except (KeyError, TypeError, ValueError) as err:
        return f"ERROR: this call cannot run: {type(err).__name__} {err}"
```

## Step 3: Begin a turn

Before each call, count what it will send and stop if the budget is used up. Then ask, and read the reply. A reply that is no JSON becomes a call of the tool `none`, which returns an ERROR text.

```python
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
```

The count happens before the call. A budget that you check afterwards is only a report.

## Step 4: End a turn

An answer leaves the loop. So does the third identical call. Everything else is run, and both the call and its result join the conversation.

```python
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
```

Start the file and read Task 1. The numbers under `sent` are the bars in the lecture:

```text
turn    sent  so far   the model writes
1        204     204   ip_reputation {"ip": "198.51.100.23"}
2        242     446   search_firewall_log {"ip": "198.51.100.23", "hours": 24}
3        288     734   search_login_log {"gateway": "vpn-gw", "hours": 24}
4        647    1381   user_info {"user": "j.weber"}
5        684    2065   the answer
```

## Step 5: Break a tool

Task 3 makes the login log slow. Its error message says what would work, and the next call asks for 6 hours. Task 4 switches the log off. Compare the two stops:

```text
Turns: 8 against 3. Tokens sent: 2500 against 705.
```

Now set `budget=400` in the first run of Task 1. What is the reason for the stop, and what would the analyst read?

## Step 6: With a live model (bonus)

Start the file with a provider in your own terminal, three times. Write down the tools of Task 1 in their order. How many different paths do you get, and is the verdict the same?
