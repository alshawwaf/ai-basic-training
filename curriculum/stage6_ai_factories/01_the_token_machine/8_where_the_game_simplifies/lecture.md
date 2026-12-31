# Where the Game Simplifies

A good picture wins a meeting, until an engineer in the room says "but that is not how it works". The token machine leaves six things out. If you know them, you can use the picture without fear and name its limits before someone else does.

## Two shortcuts about tokens

**One number per token.** In the game a token drops into the board as a single number. In GPT-3 it is a list of 12,288 numbers. A list that long has room for meaning, for the place in the sentence and for the neighbours.

**The newest token counts most.** The game uses a fixed rule. With five tokens, the newest makes up 61% of the calculation, and each older one counts 0.4 times as much as the one after it. A real model has no such rule. In every layer, **attention** decides again which tokens matter, so a word from page 1 can decide the answer on page 30.

This shortcut also explains a number you have seen all along. The trained toy gives "mat" 53% and not 99%. The newest token votes for "mat" with its 61%, and the older tokens keep voting for their own next words. A real model could use attention to ignore them.

## Three shortcuts about knobs

**A node only adds up.** In a real model it adds up and then bends the result, with an activation function. Without the bend, two layers could be multiplied into one, and depth would be worthless.

**A knob goes from 0 to 100%.** A real weight can be any number, also a negative one. It can hold a word back and not only push it less.

**One tube carries the answer.** In the trained toy every row has one tube that is about 95% open. You can follow a word with your finger. In a real model what was learned is spread over billions of settings. Nobody can follow it by eye, and nobody can cleanly cut out a single fact.

## One shortcut about words

**Six words.** GPT-3 chooses among 50,257 pieces. Many are whole words, others are parts of words, and rare names are built from several. That is why a model's bill counts tokens and not words.

The toy also helps itself here: it treats the first and the second "the" of the sentence as two different tokens. Without attention it could not tell which of them comes before "cat" and which before "mat".

## What stays true

These statements hold for the toy and for the largest model alike:

- The knowledge is in the settings, and the settings are a file.
- Training sets the knobs, inference runs them.
- Every token of an answer takes one pass and one pick.
- A model that does not fit into one GPU is cut, and the pieces have to talk.

## Where the numbers come from

The figures of the toy (108 knobs, 1.91, 53% and the others) are calculated by the small model on these pages. The figures of real systems have public sources:

| Figure | Source |
|:--|:--|
| GPT-3: 175 billion knobs, 96 layers, 12,288 wide | [GPT-3 paper](https://arxiv.org/abs/2005.14165), OpenAI, 2020 |
| 50,257 word pieces | The word list of GPT-2, which GPT-3 reuses |
| DeepSeek-V3: 671 billion stored, 37 billion used | [Technical report](https://arxiv.org/abs/2412.19437), 2024 |
| GLaM: 1.2 trillion knobs (film) | [GLaM paper](https://arxiv.org/abs/2112.06905), Google, 2021 |
| Qwen3: 36 trillion training tokens | [Technical report](https://arxiv.org/abs/2505.09388), 2025 |
| 80 GB on one H100 | [NVIDIA product page](https://www.nvidia.com/en-us/data-center/h100/) |
| 8 GPUs, 8 SuperNICs, 1 DPU per server | [NVIDIA reference design](https://docs.nvidia.com/enterprise-reference-architectures/hgx-ai-factory-h100-h200-b200/latest/components.html) |

> **Security angle:** The fifth shortcut is the one to mention to a security team. A customer may ask you to "delete our data from the model". There is no row to delete, as there is in a database. The safe order is to decide what may enter the training data before training begins.

<!-- keeps the two boxes apart -->

> **Takeaway:** Use the picture to explain, and say where it stops: real models have longer lists of numbers, attention, and knowledge that is spread everywhere.
