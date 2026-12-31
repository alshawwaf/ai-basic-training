# The Rules of the Game

You know the parts from the lesson "How LLMs Work". Here you see the machine run as a whole. A customer who asks where a model keeps its knowledge, or why it needs so many GPUs, needs a picture that is easy to follow. This lesson uses one: a board of tubes with a knob on each tube.

## A board, tubes and knobs

The prompt enters at the top as **tokens**. In the film it is "the cat sat on the", and each of the five words is one token. At the bottom wait six bins, one for each word the machine can say: on, stop, cat, mat, the, sat. Between top and bottom lie two layers of six nodes.

Tubes join every node to every node of the next row. Each tube has a knob, and its setting is the tube's **weight**: the share of a number that the tube lets through. There are 108 knobs in three bands of 36.

| Band | From | To | Knobs |
|:--|:--|:--|--:|
| 1 | six token places | six nodes of layer 1 | 36 |
| 2 | layer 1 | six nodes of layer 2 | 36 |
| 3 | layer 2 | six word bins | 36 |

The six knobs below one node share 100% between them. Open one wider and the other five close a little.

## One pass gives a score for every word

A **pass** is one calculation from top to bottom. Each number goes down every tube below it, scaled by the knob, and each node adds up what arrives. The bottom row then holds one score per word, and the six scores add up to 100%.

Nothing in a pass is random. The same prompt and the same settings give the same scores every time. Keep this in mind for later, because the answers of a chatbot do vary. That variation enters after the pass.

## The settings hold the knowledge

Now compare two machines with the same tubes and the same prompt. Only the knobs differ.

| Settings | Top word | Score of "mat" |
|:--|:--|--:|
| Random | sat, 30% | 9.9% |
| One knob turned up to 69% | sat, 28% | 21% |
| All 108 set right | mat, 53% | 53% |

A single knob moves the answer, but it takes the whole set to make it right. No part of the machine contains the sentence "the cat sat on the mat" as text. The knowledge is in how the knobs are set together.

A real model works on the same principle with billions of knobs. When someone says a model has 175 billion **parameters**, they are counting these settings.

> **Security angle:** In a rule base you can open rule 14, read it and correct it. A model has no such line. Nobody can point to the knob that leaks a secret or lets a bad request through. So controls stand around the model: at what goes in, at what comes out, and at who can reach the file that holds the settings.

<!-- keeps the two boxes apart -->

> **Takeaway:** A language model is a fixed calculation. Everything it knows is in the settings of its knobs, and training is the search for those settings.
