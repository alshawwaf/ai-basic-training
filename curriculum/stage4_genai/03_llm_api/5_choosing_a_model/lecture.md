# Choosing a Model

You can call a model now. But which one, and with which settings? Customers ask this early. The answer is rarely "the best one": it depends on the task, the data, the price and your own test cases.

## Temperature changes the odds

A model gives every possible next token a score, and the program draws one of them, as you saw in the lesson How LLMs Work. **Temperature** makes that draw stricter or more daring. The scores are divided by it before they become probabilities:

```python
scaled = np.exp((scores - scores.max()) / temperature)
probs = scaled / scaled.sum()
```

The picture shows six invented scores for the word after "Port 443 is open on the". Compare the first row of each panel:

<div class="lecture-visual">
  <img src="/static/lecture_assets/mc_temperature.png" alt="Three bar charts for the tokens server, firewall, host, gateway, router and moon. At temperature 0.2 server has 95 percent. At 1.0 it has 47 percent, firewall 26, host 14. At 1.5 server has 37 percent and moon 2 percent.">
  <div class="vis-caption">The same six scores at three temperatures. The order never changes. A low value nearly always takes "server", a high one lets even "moon" through.</div>
</div>

A second setting, **top p**, cuts off the tail: with 0.9, only the most likely tokens that together reach 90% stay in the game.

Low temperature makes answers alike, not right. If the most likely token is wrong, you get the same mistake every time.

## From temperature to thinking

In December 2026 the temperature is disappearing from hosted models:

- **Claude:** the API version of October 2026 [answers with an error](https://platform.claude.com/docs/en/about-claude/model-deprecations) when you send a temperature.
- **Gemini:** models from 3.5 Flash on [ignore it](https://aistudio.google.com/docs/text-generation) without a warning.
- **OpenAI:** the guide for GPT-6.2 tells you to [leave it out](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.2-astra).

With open models it is still there. Ollama uses [0.8 by default](https://docs.ollama.com/modelfile). So ask which model a product uses before you talk about temperature.

What you set there is how much a model **thinks**: it writes hidden notes first and then answers. That helps with a chain of events across many logs, and it is wasted on sorting tickets. The setting is called [`effort`](https://platform.claude.com/docs/en/build-with-claude/effort) at Anthropic, [`reasoning.effort`](https://developers.openai.com/api/docs/guides/reasoning) at OpenAI and [`thinking_level`](https://aistudio.google.com/docs/thinking) at Google, with steps such as low, medium and high.

You pay for the notes as output, even if you never see them. In the lab, 1,500 thinking tokens triple the bill of an answer with 400.

## The price and the window

These are list prices for one million tokens in December 2026, for prompts of normal length:

| Model | Input | Output |
|:--|--:|--:|
| [GPT-6.3 Astra](https://developers.openai.com/api/docs/pricing) | $8.00 | $40.00 |
| [Gemini Carbon](https://aistudio.google.com/docs/pricing) | $4.00 | $20.00 |
| [Claude Haiku 5.5](https://platform.claude.com/docs/en/about-claude/pricing) | $0.10 | $0.50 |

The first costs 80 times as much as the last. Check the page before you quote a price, because they change within months. A large context window does not help here: you pay for every token you put into it. The step What a Token Costs, in the stage AI Factories, takes a whole bill apart.

## Hosted, or on your own servers

| | Hosted model | Open weights, run by you |
|:--|:--|:--|
| Data | goes to the provider | stays inside |
| Cost | for each token | for the machines, used or not |
| Speed | shared, varies | depends on what you buy |
| Your work | a contract and a key | updates, access, monitoring |

The step Types of LLMs explains the kinds of models. Whatever you choose, test it on twenty of your own cases.

## Try the cheap things first

When the answers are not good enough, a larger model is not the only way out:

<div class="lecture-visual">
  <img src="/static/lecture_assets/mc_order.png" alt="Three steps that rise. 1: better prompt, changes the instructions, minutes. 2: retrieval, adds your facts to the prompt, days. 3: fine-tuning, changes the habits of the model, weeks, and again for each new model.">
  <div class="vis-caption">Go to the next step only if your test cases still fail. The times are a rule of thumb, not a measurement.</div>
</div>

Retrieval is the subject of the next lesson. **Fine-tuning** continues the training of a finished model with your own examples. It teaches a habit, such as a format or a tone, better than it teaches facts. You repeat it when the model changes, and not every provider offers it: OpenAI [closed its self-service](https://developers.openai.com/api/docs/guides/fine-tuning) on 15 December 2026.

> **Security angle:** The choice of a model decides where the data goes, so it belongs to the security review and not only to the developers. With a hosted model, ask where the data is processed and how long it is kept. With open weights, ask where the file came from: the step Can You Trust This Model? has the checks. And test again whenever the model behind a product changes.

<!-- keeps the two boxes apart -->

> **Takeaway:** Start with the smallest model that passes your own test cases. Pay for a larger one, or for thinking, only where the tests show that you need it.
