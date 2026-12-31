# Pretraining

A new language model knows nothing. Its billions of weights are random numbers, and its first answers are noise. Some months later it explains a firewall rule. The phase in between is called **pretraining**: the model practises one exercise, predicting the next token, trillions of times.

## The text supplies its own answers

The classifiers of the earlier stages needed labels: somebody had to mark each email as phishing or not. Pretraining needs nobody. Cut a sentence at any point, and the next token is the right answer:

| What the model sees | Right answer |
|:--|:--|
| The firewall blocked | the |
| The firewall blocked the | malicious |
| The firewall blocked the malicious | traffic |

One sentence of ten tokens gives nine such exercises, and a corpus of one trillion tokens gives about one trillion. This is called **self-supervised learning**, because the label is already inside the data.

## One training step, repeated a million times

The loop is the one you know from the neural networks of stage 3, only far larger:

1. Take a batch of text, up to millions of tokens, and turn it into token IDs.
2. Let the model predict the next token at every position.
3. Measure the error. The **loss** is high when the right token got a low probability.
4. Work out for each weight in which direction it must move to lower the loss.
5. Move every weight a tiny step in that direction.

One step changes almost nothing. Meta's largest Llama 3 model took [1.2 million steps over 15.6 trillion tokens](https://arxiv.org/abs/2407.21783). The picture shows how the loss falls during such a run. Note that the scale at the bottom grows by a factor of ten from mark to mark:

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_pretraining_loss_curve.png" alt="A falling loss curve over the number of training tokens, from one million to ten trillion. A dotted line at 11.5 marks a random guess. The curve starts at 7.2, reaches 4.6 at 100 million tokens, 3.4 at one billion, 2.3 at 100 billion and 1.7 at ten trillion.">
  <div class="vis-caption">A drawing of the typical shape, not a measured run. The loss never reaches zero, because most sentences can continue in more than one sensible way.</div>
</div>

Word frequencies and grammar come early. Knowledge and reasoning come from the long, flat part on the right, where each small gain needs ten times more text. The structure of the model stays the same all the time. Only the values of the weights change.

## What it costs, and who pays

Most companies keep these numbers secret. Meta published them for its Llama 3.1 models:

| Model | GPU hours | Remark |
|:--|--:|:--|
| Llama 3.1 8B | 1.46 million | One GPU would need more than 160 years |
| Llama 3.1 70B | 7.0 million | One GPU would need about 800 years |
| Llama 3.1 405B | 30.84 million | About 90 days on up to 16,000 GPUs |

The GPU hours come from the [model card](https://github.com/meta-llama/llama-models/blob/main/models/llama3_1/MODEL_CARD.md). For the largest of the three, the [AI Index Report 2025](https://hai.stanford.edu/ai-index/2025-ai-index-report) estimates a cost of about $170 million. So almost every company uses a model that somebody else has pretrained.

## From raw model to assistant

Pretraining gives a **base model**. It continues any text, but it does not follow requests. Two cheaper kinds of training come after it, as the picture shows from left to right:

<div class="lecture-visual">
  <img src="/static/lecture_assets/gn_pretraining_pipeline.png" alt="Five boxes from left to right, joined by arrows: web text, books and code; pretraining, about a million updates; base model, completes any text but is not yet a chatbot; fine-tuning and human feedback, which add instruction-following and safety; product model, for example ChatGPT, Claude or Gemini.">
  <div class="vis-caption">The path from raw text to the model behind an API. The figures are those of Llama 3.1 405B, and the cost is an estimate.</div>
</div>

- **Fine-tuning** continues the training on a much smaller set of examples, such as questions with good answers. It is good at teaching a style or a format, and poor at teaching new facts.
- **Human feedback** (RLHF) shows the model which of its own answers people prefer. This makes it helpful and teaches it to refuse some requests.
- **Inference** is no training at all. It is what happens at every call of an API: the weights are read, never changed.

After that the weights are frozen. The model does not know a CVE from yesterday or your new policy, and your questions do not teach it. You can only change the text that you send. The lesson Retrieval-Augmented Generation uses this to give the model fresh documents.

> **Security angle:** Text from the open web is also an entry point. In [experiments of October 2025](https://arxiv.org/abs/2510.07192), 250 prepared documents were enough to plant a hidden trigger in models from 600 million up to 13 billion parameters. The number did not grow with the size of the model. The trigger only produced nonsense, but it shows that the origin of a model matters. Ask who trained it and on what data, as you ask for the origin of any other software.

<!-- keeps the two boxes apart -->

> **Takeaway:** Pretraining turns random weights into a language model by predicting the next token, trillions of times. It is so expensive that you use the result, and you steer it with the text you send.
