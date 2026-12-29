# Add Dropout

> **How to use this page:** Read this page first, then open the [lab](handson.md). The finished script is [solution_add_dropout.py](solution_add_dropout.py).

---

## What you will learn

- How `Dropout(rate)` randomly silences neurons during training
- Why Dropout acts as an implicit ensemble of smaller networks
- How to measure the reduction in overfitting (comparing val_loss curves)
- How different dropout rates trade off regularisation strength vs capacity

---

## Concept: What dropout does

```python
keras.layers.Dropout(0.3)
```

For each sample in a training batch, this layer:

1. Generates a random binary mask (1 = keep, 0 = zero)
2. Multiplies each neuron output by its mask value
3. Scales remaining outputs by `1/(1 - rate)` to preserve expected magnitude

With `rate=0.3`, each neuron has a 30% chance of being zeroed. Every sample gets its own random selection.

<div class="lecture-visual">
  <img src="/static/lecture_assets/dr_dropout_concept.png" alt="Three side-by-side panels each showing a small grid of 8 circular neurons. Left panel labelled 'TRAINING — sample 1, Dropout(0.3) zeroes 3 of 8 here': five cyan filled circles and three faded circles with red Xs through them. Middle panel labelled 'TRAINING — sample 2, a different random set is zeroed': again five active and three crossed-out, but at different positions. Right panel labelled 'PREDICTION (model.predict), all neurons active': all eight neurons cyan and active.">
  <div class="vis-caption">During training, <code>Dropout(0.3)</code> gives each neuron a 30% chance of being zeroed, with a new random selection for every sample. During <code>model.predict()</code>, no neurons are dropped: the full network runs at inference time.</div>
</div>

**Training vs Prediction behaviour:**

| Phase                        | Dropout active? | Effect                                |
|:-----------------------------|:---------------:|:--------------------------------------|
| Training (`model.fit`)       |       YES       | 30% of neurons zeroed randomly        |
| Prediction (`model.predict`) |       NO        | All neurons active, outputs unchanged |

This asymmetry is important: the model trains in a noisy, regularised way, but predicts with its full capacity.

---

## Concept: Why dropout prevents overfitting

Without Dropout, neurons can develop **co-adaptation** — neuron A learns to correct for neuron B's mistakes. If B is always present, A never learns an independent feature.

With Dropout:

- A cannot rely on B being there
- Each neuron must learn a robust, independent feature
- The trained network acts like an average of ~2^n sub-networks (where n = number of dropout neurons)

This ensemble effect is what makes Dropout so effective. A model with Dropout(0.3) effectively averages thousands of slightly different network configurations.

---

## Concept: Choosing the dropout rate

| Rate    | Effect     | When to use                                 |
|:--------|:-----------|:--------------------------------------------|
| 0.1     | Very mild  | Small models, slightly over-parameterised   |
| 0.2–0.3 | Standard   | Default starting point for most networks    |
| 0.4–0.5 | Strong     | Large networks with significant overfitting |
| >0.5    | Aggressive | Rarely useful — often causes underfitting   |

<div class="lecture-visual">
  <img src="/static/lecture_assets/dr_dropout_rates.png" alt="Bar chart titled 'Final validation loss by dropout rate (lower is better)' with three bars: rate = 0.1 at 0.523, rate = 0.3 at 0.353 and rate = 0.5 at 0.257. The bar for rate = 0.5 is the lowest and has a green border.">
  <div class="vis-caption">Real numbers from <code>solution_add_dropout.py</code>. This network is far too big for its 1,280 training rows, so the strongest rate gives the lowest validation loss. The validation accuracies differ by only two rows, which is noise.</div>
</div>

<div class="lecture-visual">
  <img src="/static/lecture_assets/dr_dropout_vs_baseline.png" alt="Two side-by-side line charts. Left 'Val loss — Dropout slows the upward drift': the grey baseline curve climbs steeply after the first few epochs to about 0.78, while the cyan Dropout(0.3) curve rises slowly and ends at about 0.35. Right 'Val accuracy — both end at about 0.93': the grey baseline dips to about 0.88 on the way, the cyan Dropout(0.3) curve stays between about 0.92 and 0.94 after the first epochs.">
  <div class="vis-caption">Real lab numbers: <code>Dropout(0.3)</code> cuts the final validation loss by more than half, from about 0.78 to about 0.35. The curve still drifts upward, only much more slowly, and the final accuracy is the same. Your own numbers can differ a little: another TensorFlow version or processor changes the last digits.</div>
</div>

The original Dropout paper (Srivastava et al.) recommended 0.5 for fully connected layers. In practice, 0.2–0.3 is the most common starting point. Raise it when the network is large for its data, as in this lab.

> **Want to go deeper?** [Dropout regularisation (Wikipedia)](https://en.wikipedia.org/wiki/Dilution_(neural_networks))

---

## What each task asks you to do

### Task 1: Add Dropout(0.3) after each Dense layer

Rebuild the 3×256 architecture and add a `Dropout(0.3)` layer after each Dense layer (not after the output). Train for 50 epochs. Compare final val_loss to the baseline printed at startup.

### Task 2: Plot val loss comparison

Plot both val_loss curves on the same graph. The Dropout curve should be clearly lower. Print the numerical improvement in val_loss.

### Task 3: Compare rates 0.1, 0.3, 0.5

Train three models with different rates. Print a table of val_accuracy and val_loss. In the lab, val_loss falls with every step: about 0.52, 0.35 and 0.26. Rate 0.5 wins because the network is heavily oversized. On a small network the same rate can cause underfitting (the model loses too much capacity).

### Task 4: Verify dropout is off during prediction (bonus)

Make 5 identical `model.predict()` calls on the same input. All outputs should be identical — confirming Dropout is disabled in inference mode.

---

## Common mistakes

- **Adding Dropout AFTER the output layer**: The output layer should not have Dropout. During training it would zero some of the predictions themselves, which corrupts the loss the model learns from.
- **Using Dropout during evaluation manually**: Keras handles train/eval mode automatically. You do not need to do anything special; calling `model.predict()` always uses inference mode.
- **Setting rate too high and underfitting**: If train accuracy is also poor (around the same as val), the dropout rate is too high and the model cannot learn at all.

**Next step**

- Do the [lab](handson.md)
- Back to the [lesson index](../README.md)
