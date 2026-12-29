# Types of LLMs

---

## What You Will Learn

- What a **mixture of experts** (MoE) model does differently from a **dense** model
- What the **router** does, and why an "expert" is not a specialist for one subject
- Why experts save computation but not memory
- Five other names you will meet: base, chat, reasoning, multimodal and small models
- How to choose a model with four simple questions

This text follows the video in the Explore tab (5 minutes). The times in brackets show where each topic starts.

---

## What All LLMs Share (0:27)

An LLM is like a storyteller who has read an enormous library and can continue any sentence you begin. It produces its answer one small piece of text at a time, and each piece is a **token**.

What it learned is stored in **parameters**. Picture them as billions of tiny dials that were adjusted during training. When the model reads your question, **attention** works like a highlighter: it picks out the earlier words that matter most for the next one.

That leaves one question: how many of those dials do we need to use each time?

---

## Dense Models and Expert Models (1:00)

Picture a hospital where every doctor examines every patient, even for a sprained ankle. That is roughly how a traditional, or **dense**, model works: practically all of its parameters are involved in processing every token.

Now picture a second hospital, where a receptionist sends each patient to just a few suitable doctors. This is the idea behind **mixture of experts**. The hospital can employ many more doctors, yet each visit takes only a few of them. In the same way, the model can hold a great deal of knowledge without using all of it at every step.

---

## The Router (1:32)

Inside the model, the receptionist is a small component called the **router**. For each token it does this:

1. **Score.** It rates the available experts for this token.
2. **Choose.** It sends the token only to the best matches.
3. **Blend.** The results of those experts are combined, with more weight for the better matches.

This does not happen once per question. It is repeated for every token, in many layers of the model, so a single sentence may visit many different combinations of experts.

---

## An Expert Is Not a Tiny Professor (2:04)

The name can mislead. It is tempting to imagine one expert for law, another for medicine and a third for cooking, but that is usually not what happens.

A restaurant kitchen is a better picture. One station chops, another grills, another prepares sauces, and no station makes the whole meal alone. Experts are **small networks inside one model**, and they divide the work among themselves during training. The split may follow patterns in the text, such as punctuation or code, rather than neat school subjects.

---

## Two Examples: DeepSeek and Mixtral (2:36)

- **DeepSeek-V3** has 671 billion parameters in total, but only about 37 billion of them are active for any one token. That is 37 / 671 = 5.5%, a little over one twentieth.
- **DeepSeek-R1** builds on the same foundation and adds training that encourages it to work through problems step by step. So it is both an expert model and a reasoning model.
- **Mixtral 8x7B**, from Mistral AI, has eight experts in each expert layer and uses two of them for each token.

---

## What Experts Cost (3:09)

Think of a company with a very large team. Only a few people work on each task, which saves effort, but everyone still needs a desk.

- **Computation goes down.** Each token needs less computation than in a dense model of the same total size.
- **Memory does not.** All the experts normally have to be kept in memory, ready to be called.
- **Training is delicate.** The router may keep choosing the same favourites while others sit idle, so designers have to spread the work around.

---

## The Rest of the Toolbox (3:40)

| Type | Think of | What it is like |
|---|---|---|
| **Base** | A well-read graduate on the first day at work | Full of knowledge, but not yet used to following requests |
| **Chat** | A helpful assistant | A base model with further training |
| **Reasoning** | A student who fills a page with working before the answer | Helps with difficult problems, but takes longer |
| **Multimodal** | A helper with more than one sense | Handles more than text, such as pictures or sound |
| **Small** | A pocketknife | Less capable overall, but easier to run on modest hardware |

These labels can overlap, much as a car can be both electric and a family car. *Mixture of experts* describes what is under the hood. Words like *chat* and *reasoning* describe how the model behaves.

---

## Choosing a Model (4:13)

Begin with the journey, not with the engine:

1. **Task.** A short summary may only need a small, fast model. A tricky math problem may deserve a reasoning model.
2. **Input.** What will you feed it: only text, or pictures and sound too?
3. **Limits.** What limits do you have, for example modest hardware?
4. **Test.** Try a few candidates on your own examples.

Whichever you pick, check important answers. Every type of LLM can sound confident and still be wrong.

---

## Try It Yourself (4:46)

Take one question from your own work and put it to two different types of model. Notice how the speed, the detail and the accuracy compare.

Next: [LLMs vs classic ML](../5_llms_vs_classic_ml/lecture.md), for the jobs where you do not need an LLM at all.
