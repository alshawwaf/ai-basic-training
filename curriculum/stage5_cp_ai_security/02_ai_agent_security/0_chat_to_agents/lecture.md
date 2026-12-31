# From Chat to Agents

A SOC lead asks an assistant to "investigate this alert and contain the threat". A chatbot answers with advice. An agent opens the logs, checks the address and may act on what it finds. It decides the next step itself, so you have to secure decisions that nobody wrote down in advance.

## Who decides the next step

The three generations differ in one point: how much a person still approves.

| Generation  | What the AI does                          | What the person does            | Example                               |
|:------------|:------------------------------------------|:--------------------------------|:--------------------------------------|
| **Chat**    | Answers with text                         | Reads every answer              | "Summarise this log file"             |
| **Copilot** | Suggests an action                        | Approves every action           | A code assistant completes a line     |
| **Agent**   | Chooses tools, calls them and carries on  | Sets the goal, watches from afar | "Investigate this alert"              |

One product can sit in two rows. GitHub Copilot completes a line of code, and it also has [agents that change code on a branch and open a pull request](https://docs.github.com/en/copilot/concepts/agent-capabilities/about-agents/about-github-copilot-agents). So ask a customer what a tool is allowed to do, not what it is called.

## How the loop works

An agent is a language model in a loop with tools. You built this loop in the lesson Tool Calling and Agents: the program adds a message after every tool call, and the model reads the longer conversation again. Here is the sketch once more, because the rest of this lesson hangs on it:

```python
messages = [system_prompt, user_task]
for turn in range(10):                 # a hard stop
    answer = model(messages, tools)
    if not answer.tool_calls:
        break                          # no more tools needed: finished
    for call in answer.tool_calls:
        result = run_tool(call)        # the program acts, not the model
        messages += [call, result]     # the result becomes context
```

The model never touches a firewall or a database. It writes a request such as "call `reputation_ip` for 203.0.113.45", and the program carries it out. That is good news: between the request and the action there is a place for a check.

<div class="lecture-visual"><img src="/static/lecture_assets/cp_request_action.png" alt="Left, the model, which holds task, request and result as text. Right, the program, which reaches the firewall, the reputation service and the logs. The request passes a bar labelled room for a check; the result malicious comes back and becomes part of the text."><div class="vis-caption">Only text crosses the gap between the model and the program. A check can stop the request before anything happens, and the result comes back as new text for the model.</div></div>

## Four stages, four questions

Each pass through the loop has four stages. Every stage raises its own security question.

| Stage        | In the investigation                                  | What to ask                                  |
|:-------------|:------------------------------------------------------|:---------------------------------------------|
| **Observe**  | The alert arrives with an IP address                  | Who can write into this text?                |
| **Reason**   | The model decides to check the reputation first       | Can the decision be steered?                 |
| **Act**      | The program calls a tool                              | What may this tool read, change or send?     |
| **Evaluate** | The result says "malicious", so the logs come next    | When does it stop, and when does it ask?     |

One tool call in the stage Act is an **invocation**. A pass can hold several, or none. You met the word in the lesson Workforce AI Security: the dashboard there counts invocations for the MCP servers your users connect ([Discovery page](https://sc1.checkpoint.com/documents/Workforce_AI_Security/Workforce_AI_Security/discovery/discovery.html)).

## Why a scanner is easier to secure

A vulnerability scanner also works alone. But it follows a script: the same input leads to the same steps, so you can list every action and write a rule for each one. An agent picks its steps from the text in front of it. Two runs on the same alert can take two paths.

You already know a simple relative of an agent. The RAG pipeline fetched documents, put them into the prompt and asked for an answer. It always fetched, and always once. An agent chooses which source to open, how often, and what to do afterwards.

> **Security angle:** Nobody can review each decision of an agent that works at night. So move the control to places that do not depend on the decision: a short list of tools, a limit on the number of turns, a person who approves actions that cannot be undone, and a log of every tool call. A customer who asks "can we trust the model?" gets a better question back: "What can it reach if you cannot?"

<!-- -->

> **Takeaway:** A chatbot can say something wrong. An agent can do something wrong. Secure what it can reach, because you cannot predict what it will decide.
