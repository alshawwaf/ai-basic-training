# The Agent Loop

A ticket says: many failed logins on the VPN gateway last night, did anybody get in? One tool call cannot answer that. Somebody has to look up the address, read the logins, find the one that worked and check the user. An **agent** does this by itself: a model that may use tools, in a loop, until it has an answer.

## A loop of a few lines

You know the parts from the last step. Now they repeat. The program asks the model, runs the tool that the model names, appends the result to the conversation and asks again:

```python
for turn in range(max_turns):
    reply = parse(model.chat(SYSTEM, messages))
    if "answer" in reply:
        return reply["answer"]
    result = run_tool(reply)
    messages += [the_call, the_result]
return "a person has to look at this"
```

One pass through the loop is a **turn**. The model chooses the next step in every turn, after it has read the last result. No line of your code says "after the reputation, read the logins". That is the difference between an agent and a script.

## The same task, another path

Because the model chooses, two runs of one ticket can differ. In the lab the first run takes five turns: reputation, firewall, logins, user, answer. The second run reads the logins at once and answers after two turns. Both answers are right, and the first one knows more.

So you cannot test an agent with one run. Try the same task several times, and judge the result and the actions instead of the exact path.

## Every turn sends everything again

The model remembers nothing between two calls. You know this from the lesson Working with LLM APIs: the program sends the whole conversation each time. In a loop, this adds up quickly.

<div class="lecture-visual"><img src="/static/lecture_assets/ag_loop_growth.png" alt="Five bars for five turns with 204, 242, 288, 647 and 684 tokens. From turn 2 on the larger part of most bars is text that was sent before. The login log makes turn 4 jump."><div class="vis-caption">The five calls of the first run in the lab. One login log of 24 lines more than doubles every call after it.</div></div>

The run sends 2,065 tokens in total, although the last call has only 684. The short run sends 767. At 3 dollars per million tokens in and 15 out, the price of Claude Sonnet 4.6 in December 2026, that is 0.8 against 0.3 cents. Real logs are far longer, so return the lines that matter and not the whole file.

## When a tool fails

Tools fail: a server is down, a search takes too long, an argument is wrong. Do not let the program crash, and do not hide it. Give the model the error as the result, in words that help:

| The tool returns | What the model can do |
|:--|:--|
| `ERROR` | Guess, or call the same thing again |
| `ERROR: timeout, 24 hours are too much. Try 6 hours or less.` | Ask for 6 hours |
| An empty text | Conclude that there were no logins |

The last row is the dangerous one. An empty result looks like good news. A tool must say clearly whether it found nothing or could not look.

## Someone has to end it

A model can ask for the same dead log server for ever. Your loop needs an end that does not depend on the model.

<div class="lecture-visual"><img src="/static/lecture_assets/ag_ways_out.png" alt="A loop between model and program with five exits: the model answers, turn limit, budget, no progress, and a person is needed."><div class="vis-caption">One exit belongs to the model. The other four belong to your program, and they work even if the model never stops asking.</div></div>

In the lab, a turn limit of eight ends the hopeless run after 2,500 tokens. A second rule stops it at the third identical call, after 705. Every stop also needs a result: a note for a person that says what was checked and what was not.

> **Security angle:** An agent that is stopped by its limit has not found "nothing". It has not finished. If a report leaves out this difference, a dead log server looks like a quiet night. Always pass on the reason for the stop, and send unfinished tickets to a person.

<!-- keeps the two boxes apart -->

> **Takeaway:** An agent is a model, tools and a loop. The model chooses the path, and your program sets the limits, pays for every turn and decides when it ends.
