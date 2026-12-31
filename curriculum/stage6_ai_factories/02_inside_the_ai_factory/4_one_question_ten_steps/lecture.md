# One Question, Ten Steps

You ask an assistant: "Is this PowerShell command malicious?" A second later the first word appears. A request passes ten stations in all, and only two or three of them need a GPU. If you know the stations, you know where a control can stand and where the waiting time comes from.

## The ten stations of a request

| Step | Who does it | What happens |
|:--|:--|:--|
| 1 Client | Your device | Packs instructions, conversation and new message |
| 2 Network | Fibre, routers | Carries the request to the building |
| 3 Gateway | CPU | Checks key, limit and content; picks a server |
| 4 Tokenizer | CPU | Turns text into numbers |
| 5 Scheduler | CPU | Puts the request into the running batch |
| 6 Prefill | GPU | Reads the whole prompt |
| 7 Decode | GPU | Writes one token per pass |
| 8 Sampler | GPU or CPU | Picks each token |
| 9 Stream | CPU, network card | Sends each token as text, at once |
| 10 Meter | CPU | Counts input, cache, output and thinking tokens |

The client sends the whole conversation every time, because the model keeps no memory between two requests. Steps 7 to 9 repeat for every token until the answer ends.

## Travel is the cheap part

Light in glass needs about 5 microseconds for each kilometre. Fibre never runs straight: researchers measured real routes at [about twice the straight distance](https://arxiv.org/abs/1811.10737). A round trip to a building 1,000 kilometres away therefore takes about 10 to 21 milliseconds.

The first token of an answer without reasoning takes [about 1 to 2.3 seconds](https://artificialanalysis.ai/leaderboards/models) (November 2026). That is around 100 times longer than the travel. So a customer who complains about a slow assistant rarely has a network problem. After the first token, frontier models write about 60 to 117 tokens per second. No vendor publishes how the first second divides between gateway, tokenizer, scheduler and prefill.

<div class="lecture-visual"><img src="/static/lecture_assets/af_request_time.png" alt="Time axis from 0 to 3 seconds. Travel over 1,000 kilometres and back takes 10 to 21 milliseconds and is a thin line. The wait for the first token is a bar of about 1 to 2.3 seconds. After it, 60 thin strokes stand for the 60 tokens of the next second."><div class="vis-caption">All three parts on one time axis, drawn for the slow end of each range. Travel is the thin line at the left; every stroke at the right is one token.</div></div>

## The front door counts tokens, not requests

The **API gateway** does four things before a GPU starts. It checks whose key this is and what the key may do. It compares the request with a limit. It screens the prompt with a content-safety check. This check is the subject of the lesson "AI Guardrails". Then it chooses a server, ideally one that already holds the start of this prompt.

The limit is where habits from web security fail. Sixty short questions a minute are little work. Sixty requests with 200,000 tokens each are 12 million tokens. An AI gateway therefore limits **tokens per minute** and answers HTTP 429 when a key goes over. [Microsoft's gateway](https://learn.microsoft.com/en-us/azure/api-management/genai-gateway-capabilities), for example, can count the tokens of a prompt before it reaches a model.

Vendors count in different ways. At Anthropic, tokens read back from the cache [do not count against the input limit](https://platform.claude.com/docs/en/api/rate-limits). Read the rule before you size a limit.

## A price per token is not a price per word

A **tokenizer** cuts text into pieces from a fixed list. For English, one token is [about four characters](https://help.openai.com/en/articles/4936856-what-are-tokens-and-how-to-count-them). Each vendor uses its own list. Anthropic says that its tokenizer since Claude 4.7 makes [about 30% more tokens](https://platform.claude.com/docs/en/about-claude/pricing) from the same text. Other languages can need [many times more](https://arxiv.org/abs/2305.15425). To compare two offers, count the tokens of the same text with both.

> **Security angle:** A stolen key shows up at the gateway first, as tokens nobody planned. In November 2026 Google's threat analysts described [fraudulent charges above $100,000 in one day](https://siliconangle.com/2026/11/02/google-finds-llmjacking-attackers-running-up-100k-a-day-in-fraudulent-cloud-charges/). The thieves first tested keys with requests limited to one output token, too small for a volume alarm. Alert on such probes, and set a token limit and a spending cap for each key.

<!-- next callout -->

> **Takeaway:** Of ten steps, the network costs milliseconds and the GPUs cost seconds. The gateway is the one place that sees the key, the prompt and the token count together.
