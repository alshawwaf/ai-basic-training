# Batch Normalisation

> **How to use this page:** Read this page first, then open the [lab](handson.md). The finished script is [solution_batch_normalisation.py](solution_batch_normalisation.py).

---

## What you will learn

- How `BatchNormalization` normalises layer activations within each mini-batch
- How BatchNorm speeds up training and gives a smoother training loss
- How to combine BatchNorm and Dropout in a single architecture
- How the placement of BatchNorm layers affects training behaviour

---

## Concept: Internal covariate shift

As training progresses, the weights in early layers change. This shifts the distribution of inputs to later layers, forcing them to constantly re-adapt. This is called **internal covariate shift**.

Example without BatchNorm (invented numbers, to show the idea):

```text
Epoch 1:   layer 2 receives inputs with mean=0.5,  std=1.2
Epoch 10:  layer 2 now receives inputs with mean=2.1,  std=3.8
Epoch 20:  layer 2 now receives inputs with mean=-0.3, std=0.4
```

Layer 2 must continuously adjust to a moving target — slowing learning and causing instability.

---

## Concept: What BatchNorm does

```python
keras.layers.BatchNormalization()
```

For each mini-batch, this layer:

1. Computes mean μ and variance σ² of each feature across the batch
2. Normalises: `z = (x - μ) / sqrt(σ² + ε)`
3. Applies learned scale γ and shift β: `output = γ·z + β`

The result: the next layer receives inputs with a stable mean and spread, regardless of what happened in earlier layers. Training starts with β=0 and γ=1, so with mean 0 and std 1, and then adjusts both.

<div class="lecture-visual">
  <img src="/static/lecture_assets/dr_batchnorm_distribution.png" alt="Three side-by-side histograms of the same 4000 activations. Left 'Before BN — drifted' (grey): a wide bell shape stretching from -10 to 14, mean ≈ 2.1, std ≈ 3.8 with a red dashed line at the mean. Middle 'Centred + scaled' (cyan): a tighter bell from -4 to 4, mean ≈ 0, std ≈ 1, red dashed line at zero. Right 'After learned γ·z + β' (green): a similar tight bell shifted slightly so mean ≈ 0.3, std ≈ 0.8.">
  <div class="vis-caption">What BatchNorm does to one feature inside a mini-batch, with example numbers. First the activations are centred and scaled to mean ≈ 0, std ≈ 1. Then the learned <code>γ</code> and <code>β</code> reshape them, which gives the layer the freedom to undo BN if it's unhelpful.</div>
</div>

| Stage                           | Distribution mean | Distribution std | Notes                                                                                        |
|:--------------------------------|:-----------------:|:----------------:|:---------------------------------------------------------------------------------------------|
| Before BatchNorm (layer input)  |        2.1        |       3.8        | drifts as earlier layers train                                                               |
| After step 2 (centre + rescale) |        0.0        |       1.0        | mean and variance computed across the batch                                                  |
| After step 3 (`γ·z + β`)        |         β         |        γ         | learned scale `γ` and shift `β` give the layer freedom to undo BN if it's actually unhelpful |

The key effect: every later layer receives inputs whose statistics are pinned to a stable target instead of drifting around as training progresses, which is what the original paper credits for the faster training. Later research questions that explanation, but the speed-up itself is well established.

---

## Concept: Effect on training

| Without BatchNorm                  | With BatchNorm               |
|:-----------------------------------|:-----------------------------|
| Spiky, noisy loss curves           | Smooth, steady loss decrease |
| Slow convergence                   | Faster convergence           |
| Must use small learning rate       | Can use larger learning rate |
| Sensitive to weight initialisation | More robust                  |

<div class="lecture-visual">
  <img src="/static/lecture_assets/dr_batchnorm_smoothing.png" alt="Two side-by-side line charts. Left 'Training loss — BN falls faster and rises less often': the grey curve without BatchNorm starts lower but jumps up several times, the cyan With-BatchNorm curve starts higher, drops below it by epoch 3 and falls more smoothly. Right 'Validation loss — both still overfit': both curves climb after the first epochs, to about 0.78 without and about 0.56 with BatchNorm.">
  <div class="vis-caption">Real lab numbers. With BatchNorm the training loss falls faster and goes back up in fewer epochs (4 against 12 in this run). The validation loss still climbs in both networks. Your own numbers can differ a little: another TensorFlow version or processor changes the last digits.</div>
</div>

BatchNorm does not stop overfitting. In the lab the network with BatchNorm still reaches 100% training accuracy, and its val_loss still climbs.

> **Want to go deeper?** [Batch normalisation (Wikipedia)](https://en.wikipedia.org/wiki/Batch_normalization)

---

## Concept: Where to place BatchNorm

Two common conventions:

**After activation (simpler, used in the lab):**

```text
Dense(256, activation='relu') → BatchNormalization()
```

**Before activation (original paper, and networks such as ResNet):**

```text
Dense(256) → BatchNormalization() → Activation('relu')
```

In practice the difference is small for most problems. Use the first (simpler) placement unless you have a specific reason not to.

**Combined with Dropout:**
The standard order is: `Dense → BatchNorm → Dropout → next Dense`
BatchNorm comes before Dropout because Dropout raises the variance of its outputs during training, but not at prediction time. A BatchNorm placed after it would store statistics that do not fit at prediction time.

<div class="lecture-visual">
  <img src="/static/lecture_assets/dr_combined_block.png" alt="Horizontal flow diagram of four boxes connected by left-to-right arrows. Cyan box 'Dense(256, relu)' with caption 'compute activations'. Orange box 'BatchNormalization()' with caption 'stabilise mean ≈ 0, std ≈ 1'. Violet box 'Dropout(0.3)' with caption 'zero 30% of neurons'. Grey box '→ next block' with caption 'or final Dense head'.">
  <div class="vis-caption">The recommended block: <code>Dense → BatchNorm → Dropout</code>. BatchNorm goes before Dropout because Dropout raises the variance of its outputs during training, but not at prediction time.</div>
</div>

Stack two or three of these blocks back-to-back, then finish with `Dense(1, sigmoid)` (or `Dense(N, softmax)`). The final output layer gets neither BatchNorm nor Dropout — its job is to produce the actual prediction distribution, and both regularisers would distort it.

---

## What each task asks you to do

### Task 1: Add BatchNorm after each Dense layer

Insert `BatchNormalization()` after each of the three Dense(256) layers. Train for 50 epochs. The first epoch starts with a higher loss than in Exercise 1, but by epoch 3 it is lower.

### Task 2: Compare training stability

Build a matching model without BatchNorm and plot both training loss curves side by side. The BatchNorm version falls faster and goes back up less often: 4 epochs against 12 in the lab.

### Task 3: Combine BatchNorm + dropout

Add both BatchNorm and Dropout(0.3) after each Dense layer. Compare the final val_loss to the BatchNorm-only model from Task 1, and to Dropout(0.3) alone from Exercise 2. In the lab the combination clearly beats BatchNorm alone, but not dropout alone (about 0.37 against 0.35). Always measure the combination instead of assuming it is best.

### Task 4: Asymmetric placement (bonus)

Remove BatchNorm from the middle layer only. Count the epochs in which the training loss went up: more of them means noisier, less stable training. In a network this shallow, one missing layer makes no clear difference.

---

## Common mistakes

- **Placing BatchNorm after the output layer**: The sigmoid output needs to remain in [0,1]. BatchNorm would distort this distribution. Only use BatchNorm in hidden layers.
- **Using Dropout before BatchNorm**: Dropout raises the variance of its outputs, but only during training. If applied before BatchNorm, the stored statistics do not fit at prediction time. Always apply BatchNorm first, then Dropout.
- **Expecting BatchNorm to cure overfitting by itself**: BatchNorm provides very mild regularisation as a side effect. It is primarily a training stability technique, not a regulariser. Use it alongside Dropout.

**Next step**

- Do the [lab](handson.md)
- Back to the [lesson index](../README.md)
