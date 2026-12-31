# Types of LLMs

A customer asks: "Should we use a reasoning model, a mixture of experts or a small one?" The question mixes two things. One name describes how a model is built inside, the others describe what it does well. This text sorts the names and gives you four questions for the choice.

## Two ways to use billions of parameters

What a model has learned is stored in its **parameters**, the weights that were set during training. In a **dense** model practically all of them take part in the calculation of every token. A model that is twice as large needs about twice the computation.

A **mixture of experts** (MoE) breaks this link. Think of two hospitals. In the first, every doctor examines every patient. In the second, a receptionist sends each patient to the two doctors who fit best. The second hospital can employ many more doctors without making a visit longer.

## The router chooses for every token

Inside the model the receptionist is a small network called the **router**. It sits in many of the layers and does three things for each token:

1. **Score.** It rates how well each expert fits this token.
2. **Choose.** It sends the token only to the best ones.
3. **Blend.** It adds their results, with more weight for the better matches.

So the choice is made again for every token and in every such layer, not once for each question. One sentence can pass through hundreds of different combinations.

The word "expert" misleads. There is no expert for law and none for firewalls. Experts are small networks that share the work out among themselves during training. The split often follows patterns in the text, such as punctuation or code, and rarely a school subject.

## Experts save computation, not memory

Two published models show the effect:

| Model | Parameters in total | Used for one token |
|:--|:--|:--|
| [Mixtral 8x7B](https://arxiv.org/abs/2401.04088) | 47 billion | 13 billion, two of eight experts in each layer |
| [DeepSeek-V3](https://arxiv.org/abs/2412.19437) | 671 billion | 37 billion, or 5.5% |

DeepSeek-V3 therefore calculates about as much per token as a dense model with 37 billion parameters. But the next token may need any of the other experts, so normally all 671 billion parameters stay in memory. A company that wants to run such a model itself still has to buy that memory.

Training is harder as well. A router that keeps choosing the same favourites leaves the other experts idle, so the designers have to spread the work.

## Names that describe behaviour

These five names tell you what a model does, what it accepts or how large it is. They can overlap: DeepSeek-R1 is a mixture of experts and a reasoning model at the same time.

| Type | What it does | Good for |
|:--|:--|:--|
| **Base** | Continues text, does not follow requests | A starting point for your own fine-tuning |
| **Chat** | Follows instructions | Summaries, questions, drafts |
| **Reasoning** | Writes out steps before it answers | Hard problems, when you can wait and pay for more tokens |
| **Multimodal** | Also accepts pictures or sound | Screenshots, scanned documents, diagrams |
| **Small** | Knows less, runs on modest hardware | Simple tasks, offline or on a laptop |

## Four questions before you choose

1. **What is the task?** A short summary needs only a small, fast model. A chain of events across many logs may need a reasoning model.
2. **What goes in?** Text only, or also screenshots and scans?
3. **What are the limits?** Hardware, waiting time, price and where the data may go.
4. **Does it work on your own examples?** Put the same twenty real cases to two candidates and compare the answers.

The fourth question is the one that people skip. A public ranking says little about your alerts, your language and your document types.

> **Security angle:** The third question is often the first one for a security team. A hosted model sees every log line you send, so you need to know where the data goes and how long it stays there. An **open-weight** model can be downloaded and run on your own servers. Then no log leaves the building, but updates, access control and filtering become your job. The type of the model does not decide this. The way you run it does.

<!-- keeps the two boxes apart -->

> **Takeaway:** "Mixture of experts" says how a model is built: less computation for each token, but the full memory. Choose by task, input and limits, and then test on your own cases.
