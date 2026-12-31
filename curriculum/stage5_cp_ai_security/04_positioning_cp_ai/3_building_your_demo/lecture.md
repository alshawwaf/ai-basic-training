# Building Your Demo

A slide says "we block prompt injection". A demo lets the customer type an attack and watch it stop. The second is remembered, because the customer was part of it. Five minutes are enough if you know the one moment you are working towards.

## One moment, five minutes

Every good demo has a before and an after. Everything else leads to that contrast. Give each of the five scenes about a minute:

| Minute | Workforce AI Security | AI Guardrails | Agent with MCP tools |
|--:|:--|:--|:--|
| 1 | AI traffic, managed and unmanaged | The attack surface: one text box | The agent and its tools |
| 2 | Users with the highest risk | Scan off, the attack goes through | One question about an IP address |
| 3 | The most common sensitive data | **Scan on, the same attack stops** | **The tool calls behind the answer** |
| 4 | **The rule that would act** | An attack in your own words | What the agent could do at worst |
| 5 | Which app to start with | The log | The inventory and risk rating |

The bold cell is the moment. If the meeting is cut to two minutes, show the minute before it and that one.

Say what is real. The dashboard of a demo tenant holds sample data, so call it that. Numbers you cannot explain turn a demo into an interrogation.

## Choose by who is in the room

- **A CISO with a board report** needs the dashboard. It answers "which tools, which accounts, which data" without a policy decision.
- **A team that builds a chatbot** needs the playground. Developers trust what they can attack themselves.
- **A SOC that wants agents** needs the MCP lab. Show the trace, because a clean answer hides the tool calls behind it.

One demo in a meeting is right most of the time. Show a second one only if a second person with a second concern is there. When somebody says "show me everything", ask what they would show their boss tomorrow, and open that.

For a proof of concept the order is different from the demo. Start with Workforce AI Security in Detect mode: it changes nothing for the users, and the first result is the customer's own data.

## The factory needs a whiteboard, not a demo

This course has no live demo for the AI Factory Firewall, and you do not need one in a first meeting. Draw the four paths from the lesson Protecting the AI Factory: the front door, server to server, the model supply chain and the way out. Then hand over the pen and ask which control stands on each line.

Add the limits while you draw. GPU-to-GPU traffic never crosses the network card. A prompt that tricks the model is a task for AI Guardrails.

## Plan for the minute it fails

Live demos fail in dull ways: an expired key, a project left in Detect mode, a model that refuses the attack by itself. In Detect mode the Guard API reports `flagged: false` for everything, so your best scene shows nothing. Run all five minutes one hour before the meeting, on the network you will use. Keep screenshots of each scene, and say that they are screenshots.

<div class="lecture-visual"><img src="/static/lecture_assets/cp_demo_settings.png" alt="The same attack in three settings. With the scan off it goes through to the chatbot. With the scan on it is flagged and stops. With the scan on in Detect mode the verdict is flagged false and the attack goes through."><div class="vis-caption">The contrast you want is between the first two rows. A project left in Detect mode gives you the third row, and it looks to the customer like the first.</div></div>

> **Security angle:** Never demo with real data. A prompt with a customer's name, a log line with a real address or a key in a browser tab becomes an incident in front of witnesses. Use invented people, addresses from 203.0.113.0/24, which is reserved for documentation, and a test tenant.

<!-- -->

> **Takeaway:** Build the demo backwards from one moment of contrast. Show the attack passing, show it stopping, and let the customer type the next one.
