# Prefill, Decode, Two Caches

Two users wait for the same model. One pasted a 200-page policy and stares at an empty screen. The other asked a short question and watches a long answer crawl. Both say "it is slow", but they wait for different things. A model server works in two phases, and each has its own limit.

## Read in one pass, write in many

**Prefill** reads the whole prompt in one pass, all tokens at once. **Decode** writes the answer one token per pass, because each new token depends on the one before.

| | Prefill | Decode |
|:--|:--|:--|
| Work | All prompt tokens together | One new token per pass |
| Limited by | Calculation | Memory speed |
| You notice it as | Time to the first token | Tokens per second |

This explains the price list. An answer needs a pass for every token, so output costs more than input. Not every pass uses the whole model: DeepSeek-V3 stores 671 billion parameters and uses [37 billion of them for each token](https://huggingface.co/deepseek-ai/DeepSeek-V3).

## The KV cache is the memory of one request

During decode the model must look back at every earlier token. It would be wasteful to work them all out again, so it keeps its notes in GPU memory: the **KV cache**, which you met in the lesson "The Token Machine". The cache grows with every token and is freed when the request ends.

It is large. For Llama 3.1 405B, a full context of 128,000 tokens takes about 66 gigabytes. This is our arithmetic from [the published design](https://arxiv.org/html/2407.21783). The weights of that model take about 812 gigabytes at 16 bits. A Vera Rubin rack with 20.7 terabytes would then have room for about 300 such conversations at the same time. Memory, not calculation, sets the number of seats.

<div class="lecture-visual"><img src="/static/lecture_assets/af_rack_seats.png" alt="The GPU memory of one rack, 20.7 terabytes, as a field. A narrow column at the left is the weights, 812 gigabytes. The rest is 300 squares, each the KV cache of one conversation with 128,000 tokens, 66 gigabytes."><div class="vis-caption">The memory of one rack, drawn to scale for Llama 3.1 405B. The weights are the narrow column at the left; the conversations fill almost everything else.</div></div>

Those seats are shared. In each pass the weights are read once for everyone in the batch. When one answer ends, a new request takes the free seat at the next pass. This is **continuous batching**. The first system of this kind, [Orca](https://www.usenix.org/conference/osdi22/presentation/yu), reached 36.9 times the throughput of NVIDIA's older FasterTransformer at the same latency, in a test by its authors.

## The prompt cache lives between requests

The **prompt cache** keeps a copy of the start of your prompt after the request has ended. The next request can read it back instead of going through prefill again. Two conditions decide whether that works.

- **Time.** The copy lives 5 minutes by default [at Anthropic](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) and at least 30 minutes [at OpenAI](https://developers.openai.com/api/docs/guides/prompt-caching). Each use starts Anthropic's 5 minutes again.
- **Exact match.** The new prompt must start with exactly the same tokens. One changed character near the start is a miss, and everything after it is read again at the full price.

A hit costs 2.5 to 10% of fresh input, depending on vendor and model. So put what never changes first, such as instructions and tool descriptions. Put the time, the user name and the new question last.

## Thinking takes the time and the energy

A model with reasoning writes its thinking before the answer, and you wait for all of it. [GPT-6.2 Sol](https://artificialanalysis.ai/models/gpt-6-2-sol) shows its first answer token after about 2 seconds at low effort and 14 seconds at high effort. Claude Opus 5.5 at maximum effort needs [about 6 minutes](https://artificialanalysis.ai/models/claude-opus-5-5) (Artificial Analysis, November 2026).

Energy follows the same pattern. Google measured 0.24 watt-hours for a median prompt. Microsoft Research estimates [4.3 watt-hours](https://www.microsoft.com/en-us/research/publication/energy-use-of-ai-inference-efficiency-pathways-and-test-time-compute) for an answer of reasoning length, and Epoch AI [about 40](https://epoch.ai/gradient-updates/how-much-energy-does-chatgpt-use) for a prompt of 100,000 tokens. The methods differ, so compare the sizes, not the decimals.

> **Security angle:** A cache hit is faster than a miss, and speed can be measured. In 2025 researchers found [seven API providers](https://arxiv.org/abs/2502.07776) that shared their prompt cache between customers. An attacker could test whether someone else had sent a certain text. Ask a provider three things: how long caches live, where they are stored, and whether they are separate for each customer.

<!-- next callout -->

> **Takeaway:** A long prompt delays the first word, a long answer takes many passes. The cache saves the reading only if the start of the prompt stays exactly the same.
