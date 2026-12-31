# Feedback and Training

The untrained machine has an average error of 1.91 and 108 knobs that could be the cause. Trying every combination is hopeless. The way out is to use the error itself: it can tell each knob which way to turn. Training is that message, repeated until the error is small.

## The error travels back up

The calculation ran down the tubes. The feedback runs up the same tubes, from the word bins to the tokens. On the way every knob receives two things: a direction (open or close) and a size (how much this knob contributed to the error). Then all 108 knobs take one small step at the same moment.

Engineers call the way back **backpropagation** and the small step **gradient descent**. You met both in the lesson "First Neural Network in Keras". Here you can watch one quiz, where the right word is "mat":

| Nudges | Score of "mat" | Average error over all six quizzes |
|--:|--:|--:|
| 0 | 9.9% | 1.91 |
| 1 | 18% | 1.88 |
| 2 | 28% | 1.91 |
| 3 | 37% | 1.97 |
| 4 | 43% | 2.03 |

## Why one quiz is not enough

Read the last column again. "mat" climbs with every nudge, but from the second nudge on the machine as a whole gets worse. It is learning to say "mat" and forgetting the other five answers.

So a real **round** of training runs all six quizzes, combines the six errors into one message, and gives each knob one nudge. A step that helps "mat" and ruins "cat" is held back by the quiz that wants "cat". The settings that survive are the ones that serve the whole text.

## The error does not fall in a straight line

The film shows 1,500 rounds. These are the measured values of the toy:

| Round | Average error | Quizzes right |
|--:|--:|--:|
| 0 | 1.91 | 1 of 6 |
| 50 | 1.65 | 2 of 6 |
| 100 | 0.88 | 5 of 6 |
| 300 | 0.67 | 5 of 6 |
| 1,000 | 0.67 | 5 of 6 |
| 1,200 | 0.66 | 6 of 6 |
| 1,500 | 0.51 | 6 of 6 |

Between rounds 300 and 1,000 almost nothing seems to happen. The knobs still drift, and around round 1,130 the sixth quiz tips over. Someone who stops at round 500 because "it no longer improves" ships a machine that gets one answer wrong.

Large models repeat the same loop on far more text. Qwen3 from Alibaba, for example, was trained on [36 trillion tokens](https://arxiv.org/abs/2505.09388) (2025).

> **Security angle:** Whoever can place text in the training data can turn knobs. In a [study from October 2025](https://arxiv.org/abs/2510.07192), 250 planted documents were enough to build a hidden trigger into models from 600 million to 13 billion parameters. The larger models needed no more of them than the small ones. Ask where training and fine-tuning data comes from, and who can write to that store.

<!-- keeps the two boxes apart -->

> **Takeaway:** Training is one loop: quiz, error, feedback, one small nudge for every knob. It must serve all quizzes at once, and it needs patience.
