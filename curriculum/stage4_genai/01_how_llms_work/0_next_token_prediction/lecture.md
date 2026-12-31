# Next-Token Prediction

An analyst pastes an alert into a chat window and gets a tidy summary back. Yet no part of the model was built to write summaries. A large language model (LLM) does one thing: it reads the text so far and predicts the next small piece of text, called a **token**.

## One loop writes every answer

The model never plans a whole answer and then types it out. It runs the same short loop for every token:

1. Read all the tokens so far.
2. Give every token in the vocabulary a probability of coming next.
3. Choose one of them and add it to the end of the text.
4. Start again with the longer text, until the chosen token is a special end mark.

An answer of 200 tokens means that the loop ran 200 times. Emails, Python functions and incident reports all come out of the same loop. There is no separate part for each of them.

Here are the first three turns for a sentence about a server. The percentages are made up to show the idea, and one word counts as one token here:

| Turn | Text so far | Most likely next tokens | Chosen |
|:--|:--|:--|:--|
| 1 | Port 443 is open on the | server 41%, firewall 22%, host 12% | server |
| 2 | Port 443 is open on the server | and 30%, because 21%, but 14% | and |
| 3 | Port 443 is open on the server and | accepts 26%, listens 19%, serves 11% | accepts |

Each chosen token becomes input for the next turn. If turn 1 had chosen "firewall", every later turn would have started from a different text.

## Why the same question can get two answers

The model itself only delivers the list of probabilities. The program around it makes the choice. It can always take the top token, or it can roll weighted dice, so that a token with 22% is chosen in about one case out of five.

Many chat programs use the dice, because the text sounds more natural. This is why the same question can give two different wordings, and why one test run of an AI tool proves little.

## Why such a narrow task teaches so much

To finish the sentence "TCP port 443 is used for", the model needs to know something about protocols. To finish a Python loop, it needs the rules of Python. To finish a paragraph from an advisory, it needs an idea of what an exploit does.

Nobody programs these skills into the model. They form during training, because each of them makes the next prediction a little better. The step Pretraining shows how that happens.

> **Note:** Is a bigger model always better? No, the data counts as much as the size. Meta's Llama 3 with 8 billion parameters answers [68.4% of the MMLU exam questions](https://github.com/meta-llama/llama3/blob/main/MODEL_CARD.md) correctly. The older Llama 2 with 70 billion answers 52.9%. The small one had read [seven times as much text](https://ai.meta.com/blog/meta-llama-3/).

## Fluent is not the same as true

The loop rewards text that looks likely. Nothing in it opens a database or checks a fact. When the model has read about a topic often, the likely text is usually also the correct one. When it has not, it still produces text in the right shape.

A CVE number is a good example. The model has seen the pattern thousands of times, so it can write one that looks perfect and does not exist. Such invented facts are called **hallucinations**.

> **Security angle:** Attackers can use invented names. In a [study of code written by 16 models](https://arxiv.org/abs/2406.10279), at least 5.2% of the software packages recommended by commercial models did not exist, and 21.7% for open-source models. Somebody can register such a name and fill it with malware. So check every package, CVE number, file hash and command from an LLM against its real source before you use it.

<!-- keeps the two boxes apart -->

> **Takeaway:** An LLM writes one token at a time and always picks something likely. Likely text is often correct, but the model does not check it. That part stays with you.
