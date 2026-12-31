# Zero-Shot Classification

A customer has ten thousand alert texts and wants them sorted into "malicious", "configuration" and "normal" by tomorrow. Nobody has labelled a single one, so there is nothing to train on. **Zero-shot classification** needs no training: you write the labels into the call, and a trained language model ranks them.

## You invent the labels when you call the model

The library `transformers` hides the work behind one function, the **pipeline**. You name the task and the model, and it handles tokens, vectors and scores:

```python
from transformers import pipeline

classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")
result = classifier(
    "Brute force SSH attack detected: "
    "5000 failed logins from 45.33.32.156 in 2 minutes",
    candidate_labels=["malicious activity", "normal traffic", "configuration change"],
)
print(result["labels"][0])   # malicious activity
```

The picture shows this call with its real scores. The labels are plain text, so a new category costs one more string.

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_zeroshot_pipeline.png" alt="A log line about a brute force SSH attack and three labels go into the model BART-large MNLI. For each label it asks whether the text entails it. The ranked result is malicious activity 0.9868, configuration change 0.0088 and normal traffic 0.0045.">
  <div class="vis-caption">Real scores for one alert text. The model asks its question once for each label, and the pipeline turns the answers into scores.</div>
</div>

## The model asks: does the label follow from the text?

The model was trained on **natural language inference**: it reads two sentences and judges whether the second follows from the first. The pipeline uses your text as the first sentence and builds the second from the label: "This example is malicious activity."

| Label | Follows | Unclear | Does not fit | Final score |
|:--|--:|--:|--:|--:|
| malicious activity | 0.7989 | 0.1965 | 0.0046 | 0.9868 |
| configuration change | 0.0056 | 0.1043 | 0.8902 | 0.0088 |
| normal traffic | 0.0002 | 0.0012 | 0.9986 | 0.0045 |

The final scores compare the labels with each other and add up to 1. A high score says that one label fits better than the others. It does not say that it fits well. With `multi_label=True` each label is scored on its own, and then all of them can be low.

## It reads words, not events

The brute force text names the attack. Most logs do not. Here are two attacks and one harmless event, first as a plain log line, then with "Attack detected:" in front:

| Event | Plain line | With the two words |
|:--|:--|:--|
| 5000 failed logins from 45.33.32.156 in 2 minutes | system anomaly (0.56) | malicious activity (0.55) |
| LSASS memory read by an unsigned process on DC-01 | system anomaly (0.59) | malicious activity (0.90) |
| DHCP lease renewed for printer PRN-3F-02 | configuration change (0.87) | malicious activity (0.56) |

The two attacks are missed until the text names them, and then even a printer looks malicious. The model compares words with words. It does not know what reading LSASS memory means.

We tested 30 lines for this lesson, 10 attacks and 20 harmless events. The label words change which mistakes you get:

| Labels | Right | Attacks found | False alarms |
|:--|--:|--:|--:|
| malicious activity, normal traffic, configuration change, system anomaly | 18 of 30 | 4 of 10 | 0 of 20 |
| cyber attack, routine activity, configuration change, performance problem | 21 of 30 | 6 of 10 | 0 of 20 |
| attack, normal, error, maintenance | 21 of 30 | 10 of 10 | 6 of 20 |

With "Attack detected:" in front of every line, the first set of labels finds all 10 attacks, and it also calls 16 of the 20 harmless lines malicious.

So zero-shot fits text that already says what happened, such as an alert title or a ticket. For raw logs, use rules or a model trained on your own labelled lines. Either way you need a small set with known answers, because only that shows how often the tool is wrong.

## Read the model card before you load a model

The Hugging Face Hub hosts [more than 3 million models](https://huggingface.co/docs/hub/index). The name tells you who published it and what it is: `facebook/bart-large-mnli` is the large BART model from Facebook, trained further on the inference data set MNLI. The page of the model, its **model card**, says what it learned from.

That matters. A popular sentiment model learned from [film reviews](https://huggingface.co/datasets/stanfordnlp/sst2). It rates "The attacker successfully gained domain admin rights." as positive, with 0.90. It scores the tone, not the threat. The step Can You Trust This Model? shows what else to check.

> **Security angle:** A model is a file from the internet. Files in the old pickle format can [run code when they are loaded](https://huggingface.co/docs/hub/security-pickle), so prefer the format `safetensors` and publishers you know. The input is a risk as well: an attacker who can write into a log can steer the label. With "Routine maintenance:" in front, the LSASS line becomes "normal traffic". Never let a zero-shot label close an alert on its own.

<!-- keeps the two boxes apart -->

> **Takeaway:** Zero-shot classification sorts text into labels you invent, with no training. It judges the words and not the event, so test it on lines with known answers before you trust it.
