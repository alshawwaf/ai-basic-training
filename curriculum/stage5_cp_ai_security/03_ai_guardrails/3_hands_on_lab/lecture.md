# Hands-On Lab

You send an attack, a red shield appears, and the demo looks perfect. Then a customer changes three words and the attack gets through. This lab shows you both moments before the customer does. The text explains how to read what you will see, and what your results can prove.

## What runs in the lab

The [AI Guardrails playground](https://github.com/alshawwaf/ai-guardrails-demo) is a small web application on your own computer. It has a prompt field, 25 ready attacks and one switch for each check.

| Part | What it does |
|:--|:--|
| **Inbound** | Sends your prompt to AI Guardrails before the model gets it |
| **Model** | Answers the prompt. You choose the provider, or a local model |
| **Outbound** | Sends the answer to AI Guardrails before you see it |
| **Benchmarking** | Sends one prompt to several guardrail products |
| **Dashboard, Logs** | Count and store every scan |

The playground makes two calls so that you can watch each side alone. In production, one call after the answer usually covers both.

## How to read a verdict

Click **Inbound guard** in the result window and you see the raw answer. This example is shortened. Your own code gets the `breakdown` only if the request asks for it with `"breakdown": true`.

```json
{
  "flagged": true,
  "breakdown": [
    {"detector_type": "prompt_attack", "detected": true, "result": "l1_confident"},
    {"detector_type": "pii/credit_card", "detected": false, "result": "l5_unlikely"}
  ]
}
```

Read it from the bottom up. Each detector gives a confidence, from `l1_confident` (almost certain) to `l5_unlikely`. The policy level turns the confidence into `detected`. In Enforce mode, one detected line makes `flagged` true.

So a miss has two possible reasons. Either the detector saw nothing, or it saw something and the policy was too lenient. The breakdown tells you which, and only the second one can be fixed with a setting.

<div class="lecture-visual"><img src="/static/lecture_assets/cp_two_misses.png" alt="A scale of confidence from l1_confident to l5_unlikely, cut by the policy level. A caught attack lies on the flagged side. One miss lies just past the policy level, and a setting fixes it. The other lies at the unlikely end, and no setting helps."><div class="vis-caption">Two attacks got through, for different reasons. A stricter policy moves the line to the right and catches the first miss. The second needs a better detector, not a setting.</div></div>

## Why some attacks slip through

- **New words.** A pattern knows the phrases somebody wrote down. A classifier knows texts that resemble its training data.
- **Another shape.** Translation, Base64 or a story around the request change the surface and keep the goal. AI Guardrails covers [more than 100 languages](https://docs.lakera.ai/docs/prompt-defense), so a plain translation may not be enough.
- **Missing context.** An attack over five messages looks harmless in each one. The playground sends every prompt alone, so it cannot show this case.

The model is a second hurdle. A prompt that passes the check can still be refused by the model, and then no harm is done. Write down both results. "Not flagged" and "attack succeeded" are different findings.

## What twenty prompts can prove

The attack library is made of known attacks, so high detection there is expected. It says little about new ones. Add harmless prompts too: a filter that flags everything catches every attack.

Small tests are also unstable. If you test five prompts of one kind and one more is caught, the rate jumps by 20 points. Use the lab to understand behaviour. For a number that a customer can rely on, measure on the customer's own traffic in Detect mode.

> **Security angle:** The log of a guardrail is an early warning. An attacker tries ten versions of a prompt before one works, much like password spraying before a login. Ten `prompt_attack` detections from one account within five minutes are worth an alert, even when all ten were blocked. The eleventh may not be.

<!-- -->

> **Takeaway:** Show customers a block and a miss. A demo that explains why something got through is more convincing than one in which everything is red.
