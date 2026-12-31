# Real Size

A toy with 108 knobs runs in your browser. The models your customers use run in data centres full of GPUs. What lies between the two is mostly size: more numbers per token, more layers, more words. This step puts figures on that, with a model whose build was published.

## The same machine, scaled up

GPT-3 is from 2020 and long since outdated. It is still the best example, because its makers [published the build](https://arxiv.org/abs/2005.14165). For most newer commercial models the size is not known.

| | The toy | GPT-3 |
|:--|--:|--:|
| Numbers per token, in every layer (width) | 6 | 12,288 |
| Layers (depth) | 2 | 96 |
| Words it can choose from | 6 | 50,257 |
| Knobs | 108 | 175 billion |

Width costs the most. In the toy each band joins 6 nodes to 6 nodes, which makes 36 knobs. Double the width and each band has 12 × 12 = 144 knobs, four times as many. Doubling the number of layers only doubles the knobs between them. So a wider model grows much faster than a deeper one.

## What one answer costs

One token still means one pass through the whole board. Each knob takes part once: multiply by its setting, add the result. That makes about 175 billion small calculations for one token.

An answer of 500 words is about 650 tokens. By our own arithmetic that is 650 × 175 billion, or roughly 114 trillion calculations, and the prompt comes on top. A GPU handles this because it does thousands of them side by side. An ordinary processor works through far fewer at a time.

Compare it with a firewall. Matching a packet to a rule takes a small, predictable amount of work. A model's work grows with the length of the answer, and the person who writes the prompt decides how long that gets.

## Storing more, using less

Many newer models are **mixture-of-experts** models, which you know from "How LLMs Work": the board is divided into groups, and each token uses only a few. DeepSeek-V3 stores [671 billion knobs and uses 37 billion per token](https://arxiv.org/abs/2412.19437). It does about a fifth of the calculation of GPT-3 for one token, with almost four times as many knobs in store.

The consequence matters for the next step. Fewer calculations save time and power, but every knob still has to sit in memory, because the next token may need another group. When you hear a large parameter number, ask which one it is: stored or used.

<div class="lecture-visual"><img src="/static/lecture_assets/af_stored_used.png" alt="Two fields of tiles, one tile for each billion knobs. All 175 tiles of GPT-3 are marked as used for one token. Of the 671 tiles of DeepSeek-V3 only 37 are marked, scattered over the field."><div class="vis-caption">Strong tiles work on one token, faint tiles only take up memory. The numbers are to scale; which tiles light up is drawn by chance and changes with the token.</div></div>

> **Security angle:** Since each token costs work, an attacker can cause damage without stealing anything. A stolen API key or a flood of long requests is enough to run up a bill or block other users. OWASP lists this as [Unbounded Consumption](https://genai.owasp.org/llmrisk/llm102025-unbounded-consumption/) in its Top 10 for LLM applications (2025). The defences are familiar: limits per user, limits on input and output length, and an alert when use jumps.

<!-- keeps the two boxes apart -->

> **Takeaway:** A real model is the toy made wider and deeper. Every token is a pass through billions of knobs, so tokens cost money.
