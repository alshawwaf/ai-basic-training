# Why AI Tests Differ

A developer tries the new assistant ten times, gets ten good answers and reports: "Tested, works." On Monday the first customer gets nonsense. An application with a language model does not pass or fail: it is right with some rate, and ten tries say little about that rate.

## The same question, eighty answers

A firewall rule gives the same verdict for the same packet every time. A language model draws the next token from several likely ones, as you saw in the lesson How LLMs Work. A low temperature makes the draw less daring, but it does not make the service repeatable.

Researchers sent one prompt [1,000 times](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/) to an open model at temperature 0 and got 80 different texts. The reason was the load on the server. It changes how requests are grouped, and tiny rounding differences then tip a close decision. Follow the line in the picture to the split.

<div class="lecture-visual"><img src="/static/lecture_assets/rt_split_at_token.png" alt="One thick line for tokens 1 to 102, which are the same in all 1,000 answers. At token 103 it splits: 992 answers continue with Queens, New York, and 8 with New York City. At the end there are 80 different texts."><div class="vis-caption">Published in September 2025 for the open model Qwen3-235B. After the first split, each branch splits again.</div></div>

## A hallucination is not a bug you can patch

A **hallucination** is a false statement that the model presents as a fact. NIST calls it [confabulation](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf) and describes it as a natural result of how these models are built. The model writes the likely next word. Usually the likely sentence is also true, and sometimes it is not.

So there is no faulty line of code that a vendor could fix. Researchers at OpenAI add a [second reason](https://arxiv.org/abs/2509.04664): most tests give points for a lucky guess and none for "I do not know", so models learn to guess.

You can lower the rate with good documents, a check of the answer, and permission to say "I do not know". What remains has to be measured, because somebody pays for it. In February 2024 a Canadian tribunal made [Air Canada pay damages](https://globalnews.ca/news/10297307/air-canada-chatbot-error-bc-ruling) after its chatbot had wrongly said that a discount could be claimed after the flight.

## A result is a rate with a width

Say that 2 of 20 answers are wrong. The measured failure rate is 10%. But a service that fails in 3% of the cases can give this result, and so can one that fails in 30%. The range of true rates that fit your count is the **interval**. Compare the bars in the picture: the measured rate is always 10%.

<div class="lecture-visual"><img src="/static/lecture_assets/rt_interval_width.png" alt="Four bars around a measured rate of 10 percent. 2 of 20: 2.8 to 30.1 percent. 10 of 100: 5.5 to 17.4 percent. 40 of 400: 7.4 to 13.3 percent. 200 of 2,000: 8.8 to 11.4 percent."><div class="vis-caption">95% intervals, calculated with the Wilson formula. Four times as many runs cut the width roughly in half.</div></div>

Two rules of thumb help in a meeting:

- **No failure seen** does not mean zero. After n clean runs the true rate can still be about 3 divided by n. After 60 clean runs, that is 5%.
- **Two close results** need many runs. With 20 runs each, a version that fails in 5% of the cases looks no better than one with 10% in about four of ten tests.

These numbers assume runs that do not depend on each other. Twenty runs of one question tell you about this question, not about the next one. Good tests vary both. NIST has [a report](https://doi.org/10.6028/NIST.AI.800-3) on this problem.

## Four things that make an old result worthless

| What changed | Why the result no longer holds |
|:--|:--|
| **The model** | A new version is a different set of weights, even under the same name |
| **The prompt** | One new sentence can shift answers to questions it never mentions |
| **The documents** | With RAG, a new price list changes the answers without a new release |
| **The tools** | A new tool gives an agent a new way to be wrong |

Two of the four can change without your customer's developers. So write the date and all four versions next to every result.

> **Security angle:** The same arithmetic works for the attacker. An attack that succeeds in 2% of the tries fails in your demo and works for somebody who sends it 150 times, with a chance of 95%. Ask how many tries stand behind "we tried it and it was refused", and whether anybody would notice 150 of them.

<!-- keeps the two boxes apart -->

> **Takeaway:** Testing a language model is a measurement. Ask for three things together: the rate, the number of runs, and the version that was tested.
