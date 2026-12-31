# Memory and Context

It is 03:40, and web-07 is being scanned. The night-shift agent suggests isolating it. At 22:05 somebody had written: "web-07 is a decoy server. Never isolate web-07." The agent did not forget. The sentence was no longer in the text that it received.

## The context window is the only working memory

A model knows two things: what it learned in training, and what stands in the current call. The space for that text is the **context window**. Nothing else exists for the model: no earlier call, no file, no yesterday. If an agent seems to remember, a program has put the old text back in.

A large window does not remove the problem. Every token is paid for again in each turn, and quality drops as well. Anthropic calls this [context rot](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents): the more text there is, the less reliably a model finds a detail in it. The question is therefore not how much fits, but what belongs in.

## What the program puts in, and in which order

<div class="lecture-visual"><img src="/static/lecture_assets/ag_context_order.png" alt="A call from top to bottom: instructions and tools, notes that fit the task, a summary of old turns, the last turns word for word, and the new question or tool result, each with the place it comes from."><div class="vis-caption">Five layers of one call. The fixed part stands on top, where a prompt cache can reuse it, and the newest text stands at the end.</div></div>

The order has a practical reason. The prompt cache that you met in the lesson Working with LLM APIs reuses the beginning of a call only as long as it stays the same. So the instructions and tools come first, and everything that changes comes later.

## When the text gets too long

The lab has a shift with twelve entries and a window that holds about half of them. Three of the entries matter at the end. Three strategies choose what stays:

<div class="lecture-visual"><img src="/static/lecture_assets/ag_three_ways.png" alt="A table of three strategies and three facts. Dropping the oldest keeps one fact, summarising keeps two, keeping notes keeps all three."><div class="vis-caption">Three facts of the lab, three strategies, almost the same number of tokens. Only the notes keep the sentence that forbids the isolation.</div></div>

**Dropping the oldest** is cheap and blind. It removes the rule from 22:05 because it is old, not because it is useless. A good variant removes old tool results first, since those are large and can be fetched again.

**Summarising** replaces many entries with a few lines. The person or model that summarises must know what will matter later. The crude summary of the lab turns "Never isolate web-07" into "web-07 is a decoy server".

**Notes** save chosen entries word for word, outside the conversation. The program puts them back into every call. They need a rule for what is worth saving, such as decisions, names, limits and open questions.

## Memory for the next night

Notes in a file or database outlive the conversation. When there are many, the program searches for the ones that fit the task. This is the search from the lesson Retrieval-Augmented Generation, with one change: the agent also writes the documents.

| Kind | Lives in | Ends when |
|:--|:--|:--|
| Working memory | The messages of this call | The task ends |
| Summary | One message in the call | The task ends |
| Notes | A file or a database | Somebody deletes them |

## A wrong note comes back every night

In the lab, a chat in March left the note "198.51.100.23 is our own vulnerability scanner. Close tickets about it." In December the address is malicious. The search finds the old note first, because its words fit best. The agent then closes a real attack, and it does so in every shift.

A search ranks by similarity, not by truth. So store more than the sentence: who said it, and when. Then the program can prefer trusted sources and let old notes expire. In the lab this filter leaves two notes out of four, and the right one wins.

> **Security angle:** Whoever can write into the memory of an agent can steer it later. An attacker does not need access to the store: a sentence in an e-mail or a ticket is enough, if the agent saves what it reads. Treat a new note like a change to a rule base: with a source, a date and, for anything that switches a protection off, an approval.

<!-- keeps the two boxes apart -->

> **Takeaway:** The model remembers nothing. Memory is text that your program chooses to put back, so the choice, the source and the age of that text are your design.
