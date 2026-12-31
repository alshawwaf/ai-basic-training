# Tool Calling

An analyst asks a chat assistant: "Did 198.51.100.23 reach our VPN gateway last night?" The model has never seen your firewall log, so it can only guess. Give it a tool that searches the log, and it can ask for facts first. It still does not search anything itself. It writes a request, and your program does the work.

## What a tool call is

A language model produces text and nothing else. With a **tool call** you agree on a form for that text. The model may answer the question, or it may write a small JSON object that names a function and its arguments:

```json
{"tool": "search_firewall_log",
 "arguments": {"ip": "198.51.100.23", "hours": 24}}
```

Nothing has happened yet. Your program reads this object, runs the function of that name and sends the result back as text, in a new message. The model reads the result and writes its answer. That makes two calls to the model for one question.

| Who | Does what |
|:--|:--|
| You | Write the functions and describe them |
| The model | Chooses a tool and fills in the arguments |
| Your program | Checks the call, runs it, returns the result |

## The description is all the model sees

The model never reads your Python code. It reads three things about each tool: a name, a description, and the **parameters** with their types. The parameters are written as a **JSON Schema**, a standard way to say which fields an object has and which are required.

<div class="lecture-visual"><img src="/static/lecture_assets/ag_anatomy.png" alt="On the left the name, description and parameters of a tool. On the right the call that the model writes: the name returns as tool, the parameters return as arguments, and the description decides the choice."><div class="vis-caption">The name and the parameters come back in the call. The description does not come back, but it decides whether the model picks this tool at all.</div></div>

So a weak description produces wrong calls. "Gets data" could mean anything. Compare it with the one in the lab: "Counts the connections of one source address in our firewall log. Use it to see what an address did here. It does not say who owns the address." It says what the tool does, when to use it, and what it cannot do. [Anthropic's guide](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools) calls the description by far the most important factor for good calls.

Descriptions also cost tokens, because they travel with every request. The two tools of the lab take about 300 tokens with their instructions. [OpenAI's guide](https://developers.openai.com/api/docs/guides/function-calling) suggests fewer than about 20 tools at the start of a turn.

## The program decides

The model can write a call that makes no sense: a tool that does not exist, a missing argument, "a week" where a number belongs. Treat every call like input from a web form. Check it before it touches anything.

<div class="lecture-visual"><img src="/static/lecture_assets/ag_checks.png" alt="A call passes four questions: is it JSON, does the tool exist, do the arguments fit, may it run without a person. Four times yes leads to Run, every no sends an error text back to the model."><div class="vis-caption">Four questions stand between the text of the model and the action. A refusal goes back as text, so the model can repair the call in its next turn.</div></div>

A refusal is useful if it says what was wrong. "ERROR: hours must be a whole number from 1 to 168" lets the model correct itself. "ERROR" alone makes it guess again. The first three questions are about form. The fourth is about power: reading a log and blocking an address are not the same risk.

## What the model APIs add

In the lab you ask for JSON in the prompt, so you see every part and any provider works. Claude, OpenAI and Gemini also have tool calling built into their APIs. You pass the list of tools as its own field, and the call comes back as its own block instead of plain text.

A strict mode at Claude and OpenAI makes the arguments follow your schema. The model can also ask for several tools in one turn, and you can force or forbid a call. One thing stays the same at all three: for your own functions, your application runs the code. The [Gemini guide](https://aistudio.google.com/docs/function-calling) says so too.

> **Security angle:** A schema proves that the form is right, not that the call is wise. `ip_reputation` with a valid address passes every check, even if text in a log talked the model into it. So limit what a tool can do, not only what it accepts. A tool that can only read cannot delete.

<!-- keeps the two boxes apart -->

> **Takeaway:** The model writes a request, and your program decides whether it happens. Good descriptions make good calls, and checks catch the rest.
