# Why Answers Need Racks

An analyst looks up an event ID in a search engine, then asks an AI assistant to explain the same event. The screen looks much alike. Behind it, one machine found a finished page and the other wrote a new one. That difference is the reason why AI needs buildings full of hardware.

## An index is built once, an answer is made every time

A search engine does its expensive work before you arrive. It has read and indexed the pages, so your question is one lookup. The next person gets the same pages almost for free.

A language model has nothing ready. It works once for every token it writes. If 1,000 analysts ask the same question and each answer has 300 tokens, the model makes 300,000 tokens. The search engine makes 1,000 lookups in one index.

For a short question the two are close in energy. Google measured [0.24 watt-hours](https://cloud.google.com/blog/products/infrastructure/measuring-the-environmental-impact-of-ai-inference) for its median Gemini text prompt in May 2025. The old saying "ten times a search" comes from [an estimate of May 2024](https://esca.epri.com/products/3002028905/): 2.9 watt-hours for a chatbot request, about 0.3 for a search. The gap opens when the prompt or the answer gets long.

## The machine grew because training grew

Each time the largest models outgrew their machine, a bigger one took over. The years are read from NVIDIA's chart of model size, which uses data from Epoch AI.

| Machine | Carried the largest models until |
|:--|:--|
| CPU, the general processor | about 2012 |
| One GPU, a chip for many calculations at once | about 2018 |
| A server with eight GPUs | about 2022 |
| A rack with 72 GPUs that act as one | today |

The pressure behind the table is steady. The compute that trains frontier models, the largest of their time, grows [4 to 5 times a year](https://epoch.ai/blog/training-compute-of-frontier-ai-models-grows-by-4-5x-per-year). Over four years that is 256 to 625 times as much work. No single chip improves that fast, so the answer was to join more chips.

## What fills the rack after training

A trained model still has to serve its users, and two habits make that work heavier.

- **Reasoning.** The model writes a long chain of thinking before the answer. NVIDIA says a hard question can need [over 100 times the compute](https://blogs.nvidia.com/blog/ai-scaling-laws/) of a single pass.
- **Long context.** Context is everything the model reads for one answer. The memory that holds it grows with every token.

Agents do both. An agent is a program that lets the model call tools in a loop. The lesson "AI Agent Security + MCP" covers it. Here one fact is enough: each round of the loop sends a longer conversation than the round before.

Not every model needs a rack. The open model [gpt-oss-120b](https://huggingface.co/openai/gpt-oss-120b) has 117 billion parameters and fits on one GPU with 80 gigabytes, because most of its weights are stored in about 4 bits. So a customer who runs one open model on a single server is a normal case, not a small AI factory.

> **Note:** This lesson uses prices, estimates and product figures from 2025 and 2026. The links in the text lead to their sources, and [the full list](../sources.md) gives the dates. Check a figure again before you quote it to a customer.

<!-- next callout -->

> **Security angle:** Work per token is also an attack surface. A flood of web requests costs a server little for each request. One prompt that asks for a very long answer keeps a GPU busy for its whole length. OWASP lists this as [unbounded consumption](https://genai.owasp.org/llmrisk/llm102025-unbounded-consumption/). Ask a customer who limits the length of an answer, not only the number of requests.

<!-- next callout -->

> **Takeaway:** A search engine finds a page that exists. A model makes every answer new, token by token, and that is why it needs a rack where search needed an index.
