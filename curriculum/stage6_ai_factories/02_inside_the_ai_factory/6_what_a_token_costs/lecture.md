# What a Token Costs

A manager sees that one developer used 17 million tokens on a single task and wants to switch the coding agent off. Is that a scandal or six dollars? You can only say once you know which kind of token it was. The price of the cheapest kind and the dearest kind differ by a factor of 100.

## Five lines on the bill

These are Anthropic's [list prices](https://platform.claude.com/docs/en/about-claude/pricing) for one million tokens of Claude Opus 5.5. Its successor Opus 5.6 costs the same (December 2026).

| Line | What it counts | Price |
|:--|:--|:--|
| Input | Everything you send that is not cached | $4.00 |
| Output | Everything the model writes | $20.00 |
| Thinking | The reasoning before the answer, billed as output | $20.00 |
| Cache write | Storing the start of the prompt for 5 minutes | $5.00 |
| Cache read | Reading it back | $0.20 |

A short answer can therefore carry a large bill: you may see three lines and pay for pages of thinking.

<div class="lecture-visual"><img src="/static/lecture_assets/af_token_prices.png" alt="Prices for one million tokens as tiles of 20 cents. Cache read is 1 tile, $0.20. Input is 20 tiles, $4. Cache write is 25 tiles, $5. Output and thinking are 100 tiles, $20."><div class="vis-caption">The same million tokens at four prices, one tile for every 20 cents. For the price of one million output tokens, the cache can be read back a hundred times.</div></div>

## Why an agent sends the same text again and again

You type one line: "Fix the failing test." The model asks for a file, the agent reads it and sends everything back. The model edits the code, the agent sends everything back again. The model has no memory between requests, so every round trip carries the full conversation. Gartner says agents need [5 to 30 times more tokens](https://www.gartner.com/en/newsroom/press-releases/2026-03-25-gartner-predicts-that-by-2030-performing-inference-on-an-llm-with-1-trillion-parameters-will-cost-genai-providers-over-90-percent-less-than-in-2025) for a task than a standard chatbot.

Here is a small task with five requests. The first sends 20,000 tokens, each later one adds 3,000, and every request gets 500 tokens back. The sizes are our own illustration.

| Line | Tokens | With the cache | Without a cache |
|:--|:--|:--|:--|
| Input | 130,000 | 0 | $0.52 |
| Cache write | 32,000 | $0.16 | 0 |
| Cache read | 98,000 | $0.02 | 0 |
| Output | 2,500 | $0.05 | $0.05 |
| **Bill** | | **$0.23** | **$0.57** |

The 130,000 input tokens are the 32,000 new ones and the 98,000 repeated ones. The cache makes the repeated part cheap. It does not make it disappear.

## Tokens are not dollars

Let the same task run for 100 requests. It now uses 16.9 million tokens, the number that alarmed the manager.

| Kind | Tokens | Share of the tokens | Share of the dollars |
|:--|:--|:--|:--|
| Cache reads | 16,533,000 | 97.8% | 56% |
| Cache writes | 317,000 | 1.9% | 27% |
| Output | 50,000 | 0.3% | 17% |

At list prices the task costs $5.89. Without the cache it would cost $68.40, so the cache cuts the bill by about 91%. This is arithmetic on an example, not an invoice. To save more, keep the start of the prompt stable, avoid pauses longer than the life of the cache, and cut steps and output.

## The price falls, the bill may not

No vendor publishes what a token costs to make. NVIDIA's own chart promises [700,000 tokens per second for each megawatt](https://developer.nvidia.com/blog/scaling-token-factory-revenue-and-ai-efficiency-by-maximizing-performance-per-watt/) of Vera Rubin, without naming the model it measured. List prices of $10 to $40 for a million output tokens also pay for buildings, staff, research and free users. They are not pure profit.

One token gets cheaper: a million output tokens of Claude Opus fell from [$75 in March 2024](https://www.anthropic.com/news/claude-3-family) to $20 in November 2026. One task gets longer: the average prompt on OpenRouter grew from about 1,500 to [over 6,000 tokens](https://openrouter.ai/state-of-ai) in a year. Google alone processed [over 3.2 quadrillion tokens](https://blog.google/innovation-and-ai/sundar-pichai-io-2026/) a month in May 2026. A falling price is no promise of a falling bill.

> **Security angle:** An agent stuck in a loop and a thief with a stolen key look alike on the bill: many requests that nobody planned. Give every agent its own key, with a token limit and a spending cap. Then watch tokens per task. A job that suddenly needs 100 requests instead of 5 deserves a look, whatever it costs.

<!-- next callout -->

> **Takeaway:** Ask which kind of token before you judge the number. In our example 98% of the tokens are repeated reading, and all 16.9 million cost less than six dollars.
