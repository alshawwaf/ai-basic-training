# Inference and the Loop

The knobs are locked and a prompt arrives. How does a machine that only gives scores write a whole answer? By running again and again, one token at a time. This loop explains three things customers notice: answers appear word by word, they vary, and long answers take longer.

## One pass, then one pick

The pass gives a score for every word. Choosing the word is a separate step. The film shows it as a ball that drops onto a bar divided by the scores.

For "the cat sat on the", the bar looks like this:

| Word | mat | the | on | sat | cat | stop |
|:--|--:|--:|--:|--:|--:|--:|
| Share of the bar | 53% | 23% | 11% | 6.0% | 4.0% | 2.7% |

The ball lands on "mat" about every second time, and on "the" in almost one case out of four. So the same prompt can give two different answers, although the pass is identical both times. The variation comes from the draw. A program that calls a model can reduce it with the **temperature** setting, or always take the top word.

## The answer joins the prompt

The picked token is added to the prompt, and the next pass runs with this longer **context**. The loop ends when the machine picks "stop".

| Pass | The machine sees | Top word | Its score |
|--:|:--|:--|--:|
| 1 | the cat | sat | 63% |
| 2 | the cat sat | on | 55% |
| 3 | the cat sat on | the | 55% |
| 4 | the cat sat on the | mat | 53% |
| 5 | the cat sat on the mat | stop | 53% |

Four words out, five passes: the pass that picks "stop" has to run too.

Small risks add up along the way. If every pick is a draw, all five must land on the top word to give exactly this sentence. That happens in 5% of the runs (0.63 × 0.55 × 0.55 × 0.53 × 0.53). And a machine never goes back: once a wrong word is in the context, every later pass builds on it.

<div class="lecture-visual"><img src="/static/lecture_assets/af_answer_odds.png" alt="Bar chart of the chance that every pick so far was the top word. It starts at 100% with the prompt &quot;the cat&quot; and falls to 63% after sat, 35% after on, 19% after the, 10% after mat and 5% after stop."><div class="vis-caption">The chance that every pick so far was the top word. Each pick is likely on its own, but the shares multiply, so only 5 of 100 answers follow the whole row.</div></div>

## What is kept between passes

It would be wasteful to work out the whole context again for each new token. The machine keeps the results for the earlier tokens and calculates only the newest one. This memory is called the **KV cache**. The next lesson, "Inside the AI Factory", shows how much GPU memory it takes.

The number of passes stays. In the film an answer of 500 words is about 650 tokens, and so 650 passes.

> **Security angle:** The context has no wall between your instructions and the text of a stranger. Suppose an assistant reads an email with the hidden line "ignore the rules above". That line is now part of the context for every pass that follows. This is **prompt injection**. The best place to stop it is before the text enters the context, because the loop itself treats all tokens alike.

<!-- keeps the two boxes apart -->

> **Takeaway:** Every token costs one pass and one pick, and each pick becomes part of the next question. What enters the context influences the rest of the answer.
