# Lab: Several Agents

Four addresses have to be investigated. You build the job three times: as one agent, as a team and as a workflow. Then you compare the bills. No key is needed.

## Step 1: Take the frame

Open the tab **Compare** and copy the script into a new file `05_several_agents.py`, in the folder `curriculum/stage4_genai/05_agents/5_several_agents/`. Keep the tools, the loop `run_agent` and the class `Meter`, which counts calls and tokens. Without a key a simple rule plays the model. Delete `orchestrate`, `workflow` and `chance`.

## Step 2: The orchestrator

One call makes the plan. Then every task gets its own agent, all at the same time. A last call joins the reports.

```python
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
```

`run_agent` starts with an empty conversation. So a helper sees its own task and nothing else, and only its report comes back.

## Step 3: The workflow

The three look-ups are always the same. So code runs them, and the model writes one text.

```python
def workflow(model, job):
    """The steps are known, so code does them. The model writes one text at the end."""
    meter = Meter()
    findings = "\n".join(tool(ip) for ip in ADDRESSES for tool in TOOLS.values())
    question = f"{job}\nFINDINGS\n{findings}"
    return ask(model, meter, WRITER, [{"role": "user", "content": question}]), meter
```

Start the file and look at Task 4. The verdict is the same three times, the bill is not:

```text
                        calls  chain    sent  repeated     cost  with cache
One agent                  13     13  10,211     8,851  $0.0336     $0.0107
Orchestrator, helpers      18      6   4,666     2,758  $0.0183     $0.0123
Fixed workflow              1      1   1,054         0  $0.0035     $0.0043
```

The column `chain` stands for the waiting time: 13 calls one after the other, or 6. The last column assumes that all repeated text comes from the prompt cache.

## Step 4: Long chains

This function plays a chain 20,000 times and counts the runs without any wrong step.

```python
def chance(p, steps, tries=1, runs=20_000, seed=7):
    """Play a chain many times. A step fails for good only if all its tries fail."""
    rng, good = random.Random(seed), 0
    for _ in range(runs):
        good += all(any(rng.random() < p for _ in range(tries)) for _ in range(steps))
    return good / runs
```

With 95% per step and 20 steps you get 35.7%, close to the exact 35.8%. With one more try after each detected mistake it is 95.0%. That holds only if the check finds every mistake.

## Step 5: Who may act?

`MAY_RUN` lists what runs without a question. Everything else waits, also a tool that somebody adds next month and forgets to list. Add `block_ip` to the list. What would have to be true before you do that at a customer?

## Step 6: Change the job (bonus)

Leave only one address in the list and run the file again. The team now sends more tokens than the single agent and needs the longer chain, because planning and joining cost the same as before. Try two and three. From which size on would you use helpers?
