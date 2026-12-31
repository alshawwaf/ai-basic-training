# Add Dropout

A SOC in which one analyst knows everything about phishing works well until that analyst is on holiday. A network can end up in the same position, with one neuron that carries a decision and others that lean on it. Dropout sends random neurons on holiday during training, so that none of them becomes indispensable.

## What the layer does

`Dropout(0.3)` stands behind a hidden layer. For every sample in training it draws a new random selection: each neuron has a 30% chance to be set to zero. The picture shows two samples and a prediction. Compare the positions of the crosses.

<div class="lecture-visual"><img src="/static/lecture_assets/dr_dropout_concept.png" alt="Three groups of eight neurons. Training, sample 1: three neurons are crossed out. Training, sample 2: three others are crossed out. Prediction: all eight are active."><div class="vis-caption">A drawing of a layer with eight neurons. The selection changes for every sample. When the model predicts, all neurons work.</div></div>

The neurons that stay on are made stronger to keep the total level. Keras multiplies their output by 1 / (1 − rate), which is 1.43 for a rate of 0.3. That is why the full network can predict later without any correction.

In code it is one line per hidden layer:

```python
keras.layers.Dense(256, activation='relu'),
keras.layers.Dropout(0.3),
```

## Why silence helps

Without dropout, neurons adapt to each other. One learns a detail of a few training rows, and the next one learns to correct it. Such a chain fits the training data and fails on everything else.

With dropout a neuron cannot count on its neighbour. It has to find something that is useful in many combinations, and that is usually a real pattern rather than the noise of one row.

You can also read it as a crowd. Every sample trains a slightly different, thinner network, and all of them share their weights. The full network at the end behaves roughly like the average of them. Random Forests use the same idea with many trees, each of which sees different data.

## What it does in the lab

The next chart compares the large network from the first lab with and without dropout. Look at the end of the left chart.

<div class="lecture-visual"><img src="/static/lecture_assets/dr_dropout_vs_baseline.png" alt="Two line charts over 50 epochs. Validation loss: without dropout it climbs to 0.779, with Dropout(0.3) it ends at 0.353. Validation accuracy: both lines end at about 0.93."><div class="vis-caption">Measured in the lab. Dropout cuts the final validation loss by more than half. The accuracy at the end is the same for both networks.</div></div>

The line with dropout still drifts upward. Dropout slows overfitting down and does not remove it, so you still need to know when to stop.

## How to choose the rate

A rate is a trade: more silence means less memorising and less capacity.

| Rate | Final validation loss in the lab | When it fits |
|:--|--:|:--|
| None | 0.779 | Small network, much data |
| 0.1 | 0.523 | A network that is slightly too large |
| 0.3 | 0.353 | A good first try |
| 0.5 | 0.257 | A network that is far too large |
| 0.8 | 0.236 | Rarely: it begins to cost capacity |

Higher rates win here because the network has capacity to spare. The gain ends at 0.8. If you compare the best epoch of each run, 0.5 reaches 0.226 and 0.8 only 0.236.

The paper that introduced dropout (Srivastava and others, 2014) also found 0.5 close to the best value for hidden layers in many tests. On a small network 0.5 can starve the model. You notice it when the training accuracy is poor too: the network then learns too little, not too much.

## Security angle: the same event, the same verdict

Dropout is random, and randomness has no place in an alert. If it stayed on in production, the same connection could score 80% now and 40% a second later. No analyst could explain that, and no case could be reproduced.

Keras switches dropout off in `predict`, and the last task of the lab proves it with five identical answers. Teams that write their own serving code in other frameworks have to switch it off themselves, and forgetting this is a known mistake. A simple acceptance test finds it: send the same event five times and compare the scores.

> **Takeaway:** Dropout trains a network with random gaps, so that no single neuron carries the verdict. It is active only in training. In production the full network answers, and it answers the same way every time.
