# The Token Machine

A language model is hard to picture. This lesson explains one as a machine you can follow by eye: a board of tubes with a knob on each tube. It goes through the whole life of a model in ten animated stages, from random knobs to an AI factory. At the end you can say what training is, what inference is, why a model needs many GPUs, and where the firewall stands.

> **Stage:** 6  |  **Lesson:** 6.1  |  **Time:** 45 min  |  **Format:** Interactive lesson

---

## Overview

The animation is a game with simple rules, and behind it runs a small real model with 108 weights that you can train on the page. Everything you see in the film is that model at work. The last step lists the six places where the game is simpler than a real model.

The animation has no sound. The lines beside it tell you what to watch, and this text tells the story in full.

| Step | Stage of the film | What it shows                                             |
|:-----|:------------------|:----------------------------------------------------------|
| 1    | 1                 | The rules: tokens in, one pass, a score for every word    |
| 2    | 2                 | Untrained: the text as a quiz, and the error              |
| 3    | 3 and 4           | Feedback and training                                     |
| 4    | 5                 | Export: the model is a file                               |
| 5    | 6 and 7           | Inference and the loop                                    |
| 6    | 8                 | Real size: 175 billion knobs                              |
| 7    | 9                 | Across GPUs                                               |
| 8    | 10                | The AI factory                                            |
| 9    | none              | Where the game simplifies, and the sources                |

---

## Step 1: The rules of the game

Your prompt is broken into **tokens**. In the film the prompt is the five words "the cat sat on the", and each word runs down the board as a token.

The board has two layers of nodes and, at the bottom, six word bins: on, stop, cat, mat, the, sat. Every tube between them has a **knob**. The knob's setting is that tube's **weight**: it sets how much of a number the tube lets through.

A **pass** is one calculation. Each number goes down every tube below it, scaled by that tube's knob, and each node adds up what arrives. The bottom row ends with a score for every word. Nothing in a pass is random: the same settings always give the same scores.

The toy has 108 knobs, 36 in each of three bands: tokens to layer 1, layer 1 to layer 2, layer 2 to the word bins.

- With random knobs the machine prefers "sat", and the right word "mat" gets about 10%.
- Turn one knob that feeds "mat" up to 69% and "mat" climbs from 10% to 21%.
- Set every knob right and "mat" wins with 53%. Most tubes go faint and a few carry the signal.

Nothing else changed, only the settings. **What the machine knows is in its knob settings.**

---

## Step 2: Untrained

How bad are random knobs? To measure it, the machine gets a text and is asked, at every position, for the next word. The text is the sentence "the cat sat on the mat". Each position is a **quiz**, six in all. The last quiz asks for "stop", the sign that the text is over.

| Quiz | The machine sees   | Right word | Score with random knobs | Error |
|:-----|:-------------------|:-----------|:------------------------|:------|
| 1    | the                | cat        | 17%                     | 1.76  |
| 2    | the cat            | sat        | 29%                     | 1.25  |
| 3    | the cat sat        | on         | 24%                     | 1.44  |
| 4    | the cat sat on     | the        | 9.6%                    | 2.35  |
| 5    | the cat sat on the | mat        | 9.9%                    | 2.31  |
| 6    | the cat sat on the mat | stop   | 9.7%                    | 2.33  |

The **error** of a quiz looks only at the right word. It is the negative natural logarithm of that word's score: a score of 100% gives 0, a small score gives a large number. Engineers call it the loss.

With random knobs the machine picks "sat" on every quiz. On the second quiz the answer really is "sat", so one quiz is right, by luck. Averaged over the six quizzes the error is **1.91**. That number is what training works from.

---

## Step 3: Feedback and training

The error is more than a grade. It says which word should have scored higher: "mat" up, the rest down. That message travels **back up the same tubes** the calculation came down. On the way every knob is marked: open a little, or close a little. Then each knob takes one small step.

For the quiz that wants "mat":

| Nudges | Score of "mat" |
|:-------|:---------------|
| 0      | 10%            |
| 1      | 18%            |
| 2      | 28%            |
| 3      | 37%            |
| 4      | 43%            |

That was one quiz. **Training** repeats it for every quiz in the text. One round runs the six quizzes, sends all six errors back as one, and gives each knob one nudge. After the first round the average error is 1.89.

Then hundreds of rounds go by. Look at the shape of the error line: it falls steadily, levels off for many rounds, then drops again. A flat stretch is normal in training. By round 1,500 every quiz comes out right and the average error is 0.51.

Real models do the same with billions of knobs and trillions of words.

---

## Step 4: Export

Training produced one thing only: **the setting of every knob**. The text, the errors and the feedback did their job, and none of them is in the result.

The settings are written into a file, table by table. **That file is the model.** Here it holds 108 numbers. A real one holds billions.

Often each number is rounded to fewer notches. In the film the settings are rounded to 16 notches: the file shrinks and the scores barely move.

Any machine with the same build can load the file. A new machine starts blank, the file sets every knob, and then the knobs are **locked**. One file can be copied into as many machines as there are.

This is the turning point of the story: **training sets the knobs, inference only runs them.**

---

## Step 5: Inference and the loop

A prompt comes in. The knobs are locked, so the machine can only calculate.

1. **One pass.** Every token, every tube, and one score per word at the end.
2. **One pick.** The scores are the odds. A ball is dropped, and where it lands is the next token. Most often it lands on the top word, sometimes on another. That is why the same prompt can give different answers.
3. **The loop.** The picked token joins the prompt. The context is one token longer, and the calculation runs again for the next token.
4. **Stop.** The loop ends when "stop" is picked.

With the prompt "the cat" the machine writes "sat on the mat": four words out, five passes in total, because the pass that picks "stop" has to run too.

Each pass only has to work out the newest token. What was calculated before is kept. Lesson 6.2 comes back to this.

**One pass and one pick for every token.** A real answer of 500 words is 500 passes or more. The film's counter stops at 650.

---

## Step 6: Real size

Now the same machine at the size of a real model. The build in the film is GPT-3, from 2020, because its numbers are public.

|                                      | The toy | GPT-3       |
|:-------------------------------------|:--------|:------------|
| Width: numbers for every token, in every layer | 6 | 12,288   |
| Depth: layers                        | 2       | 96          |
| Word bins                            | 6       | 50,257      |
| Knobs                                | 108     | 175 billion |

One token still means one pass through all of it: about one multiply-and-add for each knob, so about 175 billion for one token.

Newer models store even more knobs, in **expert groups**, and use only a few groups for each token. DeepSeek-V3, from 2024, stores 671 billion knobs and uses 37 billion of them per token. A research model of 2021, GLaM from Google, already had 1.2 trillion knobs. Lesson 4.1 has a step on these model types.

---

## Step 7: Across GPUs

The settings of a real model must sit in GPU memory. At 16 bits a setting, GPT-3 needs **350 GB**. One GPU holds 80 GB, so 270 GB are left over.

So the board is cut up:

- **Slices inside a server.** Every layer is sliced across the eight GPUs of one server, 44 GB on each. The slices must trade numbers at every layer, over direct links between the GPUs.
- **Blocks of layers across servers.** When one server is not enough, the stack is cut too. With two servers the first takes layers 1 to 48 and the second takes layers 49 to 96. The numbers cross between the servers once per pass, over the cluster network.

Every hop costs time.

---

## Step 8: The AI factory

An AI factory is the last picture many times over: racks of GPU servers running copies and slices of the model. Prompts from many users go through together, in the same passes. What comes out is tokens, the product.

There are two kinds of traffic:

| Traffic     | What it is                                             | Its door on every server |
|:------------|:-------------------------------------------------------|:-------------------------|
| East-west   | The model's own numbers, GPU to GPU                    | 8 SuperNICs              |
| North-south | Everything else: prompts in, tokens out, data from storage | 1 DPU                |

A **DPU** is a small computer of its own inside the server. The firewall runs on that DPU. It checks what goes in and out with the DPU's own processor and memory, so it takes no GPU time.

Lesson 6.2 goes through the factory floor by floor. Lesson 6.3 opens the DPU and the firewall on it.

---

## Step 9: Where the game simplifies

| In the game                                  | In a real model                                     |
|:---------------------------------------------|:----------------------------------------------------|
| One number per token                         | Thousands of numbers per token                      |
| The newest token counts most                 | Each layer works out which tokens matter: attention |
| A node adds up what arrives                  | It adds up, then bends the result                   |
| A knob lets through 0 to 100%                | A weight can be any number, negative too            |
| A trained row of knobs mostly opens one tube | What was learned is spread over billions of knobs   |
| Six words to choose from                     | About 50,000 word pieces, or more                   |

---

## Sources

| Number                                                                   | Source                                                                                                                                                              |
|:-------------------------------------------------------------------------|:--------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| 175 billion knobs, 96 layers, 12,288 numbers per token, 50,257 word bins | [Language Models are Few-Shot Learners](https://arxiv.org/abs/2005.14165), the GPT-3 paper (OpenAI, 2020). The word list is GPT-2's.                                |
| 671 billion knobs stored, 37 billion used per token                      | [DeepSeek-V3 Technical Report](https://arxiv.org/abs/2412.19437) (DeepSeek-AI, 2024)                                                                                |
| A model with 1.2 trillion knobs, in 2021                                 | [GLaM: Efficient Scaling of Language Models with Mixture-of-Experts](https://arxiv.org/abs/2112.06905) (Google, 2021)                                               |
| Trillions of words of training text                                      | [Qwen3 Technical Report](https://arxiv.org/abs/2505.09388): about 36 trillion tokens (Alibaba, 2025)                                                                |
| 80 GB of memory on one GPU                                               | [NVIDIA H100 Tensor Core GPU](https://www.nvidia.com/en-us/data-center/h100/), datasheet                                                                            |
| Layers sliced inside a server, blocks of layers across servers           | [vLLM documentation: Parallelism and Scaling](https://docs.vllm.ai/en/stable/serving/parallelism_scaling/)                                                          |
| 8 GPUs, 8 SuperNICs and 1 DPU in every server                            | [NVIDIA Enterprise Reference Architecture: HGX AI Factory](https://docs.nvidia.com/enterprise-reference-architectures/hgx-ai-factory-h100-h200-b200/latest/components.html) |
| The firewall on the DPU of every server                                  | [Check Point AI Factory Firewall](https://www.checkpoint.com/ai/factory-firewall/)                                                                                  |

The numbers of the toy (17%, 1.91, 53% and the rest) are not from a paper. They come from the small model itself, which runs on the lesson pages.
