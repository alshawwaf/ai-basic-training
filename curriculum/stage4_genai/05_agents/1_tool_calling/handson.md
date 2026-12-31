# Lab: Tool Calling

You write the part between the model and the tools: read the text, check the call, run it. The lab runs without a key. Prepared answers then stand in for the model, and the first line of the output says so.

## Step 1: Take the frame

Open the tab **Compare** and copy the script into a new file `01_tool_calling.py`, in the folder `curriculum/stage4_genai/05_agents/1_tool_calling/`. The two tools, their descriptions and the prepared answers stay. Delete the three functions `parse`, `check` and `run_tool`. You write them back now.

Read `TOOLS` before you go on. Cover the names with your hand: do the descriptions alone tell you which tool to use?

## Step 2: Turn text into a call

Models sometimes wrap JSON in a code fence, so remove that first. Then there are two valid forms, `tool` or `answer`, and never both.

```python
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
```

`ValueError` is the only error this function raises on purpose. The program can catch it in one place.

## Step 3: Check the call

Every refusal says what was wrong. The model reads this text in the next turn, so write it for a reader.

```python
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
```

`type(...) is not int` looks strict on purpose: in Python, `True` counts as a whole number for `isinstance`.

## Step 4: Run it

```python
def run_tool(call):
    """Check and run one call. The result is always text, also for a refusal."""
    try:
        args = check(call)      # first check, then act
    except ValueError as err:
        return f"ERROR: {err}"
    return FUNCTIONS[call["tool"]](**args)
```

The order matters. If you look up the function before the check, an invented tool name crashes the program.

Start the file. Task 2 shows a question from text to action and back:

```text
QUESTION       Is 198.51.100.23 known to be malicious?
MODEL WRITES   {"tool": "ip_reputation", "arguments": {"ip": "198.51.100.23"}}
PROGRAM RUNS   ip_reputation -> 198.51.100.23: malicious, high confidence: ...
MODEL WRITES   {"answer": "Yes. It is rated malicious with high confidence, ..."}
```

## Step 5: Try to break it

Task 3 sends seven calls through your checks. Only two run:

```text
{"tool": "block_ip", "arguments": {"ip": "192.0.2.80"}}
   -> ERROR: there is no tool 'block_ip'
```

Add a call of your own to `WRITTEN` that should fail and does not. For example, `10.1.2.3` is a valid address, but a private one, and no reputation service knows it. Would you refuse it in the check, or explain it in the description?

## Step 6: With a live model (bonus)

Set a provider as in the lesson Working with LLM APIs and start the file in your own terminal. Then shorten both descriptions to "Gets data about an IP." and run it again. Does the model still pick the right tool? The names now carry all the meaning, so a strong model often does. Rename both tools to `tool_a` and `tool_b`, also in `FUNCTIONS`, and see what is left.
