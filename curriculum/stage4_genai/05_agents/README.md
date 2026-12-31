# Tool Calling and Agents

A model only writes text. In this lesson you turn that text into action: you give a model tools, run it in a loop, put the tools behind a small server, decide what it remembers, and find out when a second agent is worth its price. The later lesson AI Agent Security + MCP shows how to protect what you build here.

## The steps of this lesson

| Step | What you learn | Texts |
|:--|:--|:--|
| Tool Calling | How a model asks for a function, and who runs it | [Lecture](1_tool_calling/lecture.md) · [Lab](1_tool_calling/handson.md) |
| The Agent Loop | How a loop turns single calls into an investigation, and what ends it | [Lecture](2_agent_loop/lecture.md) · [Lab](2_agent_loop/handson.md) |
| A Server for Tools (MCP) | How one tool serves many applications | [Lecture](3_mcp_server/lecture.md) · [Lab](3_mcp_server/handson.md) |
| Memory and Context | What the model gets to read, and what happens to the rest | [Lecture](4_memory_and_context/lecture.md) · [Lab](4_memory_and_context/handson.md) |
| Several Agents | When helpers pay off, and when a fixed workflow is better | [Lecture](5_several_agents/lecture.md) · [Lab](5_several_agents/handson.md) |

## The labs

| Script | What it does |
|:--|:--|
| [solution_tool_calling.py](1_tool_calling/solution_tool_calling.py) | Parses, checks and runs the calls of a model |
| [solution_agent_loop.py](2_agent_loop/solution_agent_loop.py) | Works on one ticket, with hard stops and a bill |
| [solution_mcp_server.py](3_mcp_server/solution_mcp_server.py) | A tool server and its client, in one file |
| [solution_memory_and_context.py](4_memory_and_context/solution_memory_and_context.py) | Three ways to fill a small window, and one wrong note |
| [solution_several_agents.py](5_several_agents/solution_several_agents.py) | One job as an agent, as a team and as a workflow |

All five run without a key. Prepared answers or a few lines of code then stand in for the model, and the first lines of the output say so. The tools, the checks and the counting are real in both cases. The lab on memory needs `pip install scikit-learn`, the others need Python only.

For a live model, set a provider as the [overview of the lesson on LLM APIs](../03_llm_api/README.md) shows. The site never passes a key on to a script, so start it in your own terminal:

```bash
python curriculum/stage4_genai/05_agents/2_agent_loop/solution_agent_loop.py
```

A live model may take another path than the recorded one, and its numbers will differ. That is part of the lesson.
