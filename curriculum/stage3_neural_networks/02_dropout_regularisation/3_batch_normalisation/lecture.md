# Batch Normalisation

You scale your features once, before training, because a byte count of 50,000 would drown a failed-login count of 3. Inside a network the same problem comes back at every layer, and there it changes all the time. Batch normalisation repeats the scaling between the layers, during training, for every batch.

## Why the layers get out of step

Every correction of the weights changes what a layer passes on. The second layer may have learned to work with values around 0.5. A few epochs later the first layer sends values around 2, with a much wider spread. The second layer now has to learn the pattern and follow the moving numbers at the same time.

A small learning rate keeps the movement small and makes training slow. Batch normalisation goes the other way: it fixes the scale, so that the layers can move faster.

> **Note:** The authors of the method (Ioffe and Szegedy, 2015) called this movement internal covariate shift. Later work (Santurkar and others, 2018) found that it does not explain the benefit well. A better explanation is that normalised layers make the loss change more evenly with each step.

## What the layer does with a batch

The lab trains on batches of 32 rows. For each neuron, the layer looks at the 32 values of the batch and does three things:

1. It measures their mean and spread.
2. It subtracts the mean and divides by the spread. Now the mean is 0 and the spread is 1.
3. It multiplies by γ (gamma) and adds β (beta). Both are learned.

The picture shows the same values after each step. Watch the numbers under the charts, because the scale of the axis changes too.

<div class="lecture-visual"><img src="/static/lecture_assets/dr_batchnorm_distribution.png" alt="Three histograms of the same values. Before: mean 2.14, spread 3.80. Centred and scaled: mean 0, spread 1. After the learned gamma and beta: mean 0.30, spread 0.80."><div class="vis-caption">Example numbers for one neuron. The shape of the distribution stays the same. Only its place and its width change.</div></div>

Step 3 looks as if it undid step 2. The difference is that the scale is now one setting per neuron that training controls directly. It no longer depends on everything that happened in the layers before.

## What it brings in the lab

In the left chart, compare the first ten epochs. In the right chart, look at the end.

<div class="lecture-visual"><img src="/static/lecture_assets/dr_batchnorm_smoothing.png" alt="Two line charts over 50 epochs. Training loss: with BatchNorm it starts higher and falls faster. Validation loss: both networks climb, to 0.78 without and 0.56 with BatchNorm."><div class="vis-caption">Measured in the lab. BatchNorm makes training faster and steadier. It does not stop overfitting: both validation curves climb.</div></div>

| Network, 50 epochs | Training loss rose in | Final validation loss |
|:--|--:|--:|
| Plain | 12 epochs | 0.779 |
| With BatchNorm | 4 epochs | 0.565 |
| With Dropout(0.3) | 17 epochs | 0.353 |
| With both | 15 epochs | 0.375 |

BatchNorm is a tool for training, not a cure for overfitting. On this data it adds nothing on top of dropout. It shows its worth in deep networks and when you want large steps. We repeated the run with a learning rate a hundred times larger. The plain network stopped learning and found 3 of the 48 attacks in the test rows. The network with BatchNorm still reached 95% accuracy in training.

## Where to put it

The common block is `Dense`, then `BatchNormalization`, then `Dropout`:

<div class="lecture-visual"><img src="/static/lecture_assets/dr_combined_block.png" alt="A chain of four boxes: Dense with 256 neurons and relu, BatchNormalization, Dropout 0.3, and the next block or the final Dense layer."><div class="vis-caption">One block of the combined network. You repeat it for each hidden layer. The output layer gets neither BatchNorm nor dropout.</div></div>

The original paper puts the layer between `Dense` and its activation. The lab puts it after the activation, which is shorter to write. For most problems the difference is small. A dropout layer directly before it is a mistake, because dropout changes the spread in training only.

## Security angle: one score must not depend on its neighbours

In training, a value is judged against the other 31 rows of its batch. In production that would be dangerous. We judged normal connections by their batch, first among normal traffic, then among attacks. In an extreme case the score fell from 93% to 0%; over 40 connections it moved by 16 points on average. An attacker could hide by sending the right company.

Keras avoids this. During training the layer keeps running averages of mean and spread, and `predict` uses those.

The stored values are a picture of the training traffic. After a merger or a new proxy the traffic looks different, and the old averages no longer fit. Check the score distribution after every large change in the network, and retrain when it has moved.

> **Takeaway:** Batch normalisation keeps the numbers inside a network on a common scale, so training is faster and steadier. Against overfitting you still need dropout or early stopping.
