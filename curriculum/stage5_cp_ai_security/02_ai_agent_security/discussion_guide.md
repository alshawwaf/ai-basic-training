# Discussion guide: AI Agent Security + MCP

For facilitators. Every exercise stands in the Build tab of its step, with a sample solution. This page says what to do live, what to give as homework, and how to end the session.

## What fits into 105 minutes

The lectures and all exercises together need about three hours. This plan keeps the lab and leaves out what people can do alone.

| Time     | Live                                                                                         | Homework instead                                                          |
|:---------|:---------------------------------------------------------------------------------------------|:--------------------------------------------------------------------------|
| 15 min   | From Chat to Agents and MCP Protocol, the main points                                        | [Rate three agents](0_chat_to_agents/handson.md), [choose the servers](1_mcp_protocol/handson.md) |
| 15 min   | Security Challenges, then ask for one attack on the SOC triage agent                         | [Attack the agent, convince the CISO](2_security_challenges/handson.md)   |
| 40 min   | [Hands-On Lab](3_hands_on_lab/handson.md), Steps 2 and 3                                     | Step 1, the setup, before the session. Step 4 afterwards                  |
| 25 min   | [Bridging Agents & Guardrails](4_bridging_guardrails/handson.md)                             | [Two scans, and the missing one](5_guardrails_in_a_workflow/handson.md)   |
| 10 min   | The debrief below                                                                            |                                                                           |

Ask everybody to run the setup the day before. The first start downloads several images, and the repository needs access from the program lead.

## Debrief (10 min)

First, three minutes alone. Everybody writes one line for each question:

1. What surprised you in the lab?
2. Which risk did you notice in your own workflow?
3. If you were a SOC analyst with this agent, what would you want to approve yourself?

Then seven minutes together. Fill in the right column on a whiteboard.

| Topic                                                    | What the group says |
|:---------------------------------------------------------|:--------------------|
| The use case that would impress a customer most          |                     |
| The question a customer's CISO would ask first           |                     |
| What a SOAR playbook does better than this agent         |                     |
| The control you would never go live without              |                     |

## Questions that keep a discussion going

- **"An agent rates a critical alert as low, and a breach follows. Who is responsible?"** Collect answers first. Then steer to what makes the question answerable at all: a named owner for each agent, and a log that shows which text led to the decision.
- **"What is new here, compared with scripts?"** A script does not read its input as an instruction. An agent can.
- **"Which of your own workflows could become an agent this year?"** For each one, ask which tool you would leave out.
- **"How do you demo this without overwhelming a customer?"** One question, one run, one trace. Show the tool calls, then the blocked prompt.
