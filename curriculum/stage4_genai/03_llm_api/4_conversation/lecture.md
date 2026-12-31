# Multi-Turn Conversation

You tell the model that a workstation sends strange traffic. A minute later you ask "what should I isolate?", and it names the right machine. It did not remember anything. Your code sent the first message again, together with the second.

## The model forgets, your code remembers

The calls in this lesson are stateless: the provider treats each one as if it were the first. A conversation exists only as a list in your program. After each call you add the reply to the list, and with the next question you send all of it:

```python
messages = [{"role": "user", "content": "What is lateral movement?"}]
reply = client.chat(system=SYSTEM, messages=messages, max_tokens=600)

messages.append({"role": "assistant", "content": reply})
messages.append({"role": "user", "content": "How do I detect it?"})
reply = client.chat(system=SYSTEM, messages=messages, max_tokens=600)
```

The word "it" in the second question works only because the first question and its answer travel along. Forget the line that adds the `assistant` message, and the model sees two questions in a row and never learns what it said.

## How context builds an investigation

The lab feeds an incident to the model in three pieces. The right side of the picture shows what each piece adds. No single message proves an attack. Together they form a chain: a document from a phishing email, a script that it starts, and a first connection to the outside.

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_conversation_growth.png" alt="Left, a bar chart of the messages in the list you send: 1, 3, 5, 7 and 9 on turns 1 to 5. Right, three pairs of boxes. Turn 1, WORKSTATION-042 unusual outbound: traffic anomaly, no attribution. Turn 2, winword.exe starts powershell.exe: malicious document, probably from phishing. Turn 3, connected to 185.219.47.33 on port 443: phishing, execution, download or C2.">
  <div class="vis-caption">Left: on turn N the list holds 2N - 1 messages. Right: what the model can conclude from the evidence it has so far.</div>
</div>

This also works against you. If the model draws a wrong conclusion in turn 1, that conclusion stays in the list, and later answers build on it. When a conversation has gone the wrong way, start a new list with the confirmed facts instead of arguing with the old one.

## Why long conversations get expensive

You pay for the full list as input on every turn. Assume 40 tokens for a question, 200 for a reply and 60 for the system prompt:

| Turn | Tokens sent in this call | Tokens sent so far |
|--:|--:|--:|
| 1 | 100 | 100 |
| 5 | 1,060 | 2,900 |
| 10 | 2,260 | 11,800 |
| 20 | 4,660 | 47,600 |

Twice as many turns cost about four times as much. Many providers charge less for text that repeats from call to call (prompt caching), which softens the bill but not the growth.

## When the list outgrows the window

Every model reads a limited number of tokens at once, the context window. The three cloud models of this course take about one million. A local model with Ollama gets [about 4,000 by default](https://docs.ollama.com/context-length) on a computer with less than 24 GB of video memory. In the example above, the list no longer fits from turn 18 on.

What happens then depends on the provider. The Claude API [returns an error](https://platform.claude.com/docs/en/build-with-claude/context-windows). Ollama drops the oldest messages and carries on without a word, so the first clue of your incident disappears. You have three ways to stay below the limit:

- **Keep the last few turns.** This is easy, but early facts get lost.
- **Summarise.** Replace old turns with a short paragraph of confirmed facts.
- **Store and look up.** Keep everything outside and fetch only what fits the question. The lesson Retrieval-Augmented Generation builds this.

Some providers can also hold the conversation for you, for example OpenAI with its [Conversations API](https://developers.openai.com/api/docs/guides/conversation-state). That saves you the list, not the tokens: the model still reads the history on every turn.

> **Security angle:** The history is an attack surface. If turn 2 contains a log line with hidden instructions, it is sent again in turns 3, 4 and 5. A filter that looks only at the newest message never sees it. Check outside data before it enters the list, and never store it under the `assistant` role, because the model reads that as its own words. The list is also evidence and may hold customer data, so decide how long you keep it.

<!-- keeps the two boxes apart -->

> **Takeaway:** The model has no memory. Whatever it seems to remember, your code has sent again, paid for again and must protect.
