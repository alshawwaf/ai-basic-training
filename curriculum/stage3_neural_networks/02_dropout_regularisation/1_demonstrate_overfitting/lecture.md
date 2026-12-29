# Demonstrate Overfitting

> **How to use this page:** Read this page first, then open the [lab](handson.md). The finished script is [solution_demonstrate_overfitting.py](solution_demonstrate_overfitting.py).

---

## What you will learn

- How too much model capacity relative to training data causes overfitting
- How to read the diverging loss curves that signal overfitting
- How to measure the overfitting gap numerically
- Whether going deeper changes the problem

---

## Concept: Model capacity and overfitting

**Model capacity** = how many distinct functions the model can represent. A network with more parameters has higher capacity — it can fit more complex patterns.

With 3 x Dense(256) layers and 10 input features, this model has 134,657 parameters. The lab trains it on 1,280 samples, because 320 of the 1,600 are held out for validation. That is about 105 parameters per training sample. The model has enough capacity to memorise every training example, including the random noise in the data.

<div class="lecture-visual">
  <img src="/static/lecture_assets/dr_capacity_vs_data.png" alt="Side-by-side blocks. Left: a large red block containing the number 134,657 labelled 'trainable parameters (3 × Dense(256))'. Right: a smaller cyan block containing the number 1,280 labelled 'training samples'. Below both: a banner reading 'approximately 105 parameters per training sample — far too much capacity'.">
  <div class="vis-caption">The 3 × Dense(256) network has about 105 trainable parameters for every training sample. With that much capacity it can simply memorise the noise in the training set instead of learning the real attack pattern.</div>
</div>

**The overfit architecture:**

| Layer     | Size | Activation | Parameters               |
|:----------|-----:|:-----------|:-------------------------|
| Input     |   10 | —          | —                        |
| Dense     |  256 | relu       | 10 x 256 + 256 = 2,816   |
| Dense     |  256 | relu       | 256 x 256 + 256 = 65,792 |
| Dense     |  256 | relu       | 256 x 256 + 256 = 65,792 |
| Output    |    1 | sigmoid    | 256 x 1 + 1 = 257        |
| **Total** |      |            | **134,657**      |

```text
Too much capacity:
  model learns: "training sample #47 had these exact values → label=1"
  Real pattern: "high connection_rate AND many failed_connections → attack"

Result:
  Training accuracy: 100% (memorised examples)
  Validation accuracy: 93% (noise patterns don't generalise)
```

---

## Concept: The diverging loss signature

In a healthy training run, train loss and val loss both decrease and track each other. With too much capacity, they pull apart:

<div class="lecture-visual">
  <img src="/static/lecture_assets/dr_overfit_curves.png" alt="Two side-by-side line charts of 50 training epochs for the 3 × Dense(256) baseline. Left panel 'Loss — train falls towards zero, val turns upward': cyan train loss decreases to almost zero, red val loss is lowest at epoch 2, marked by a green dashed line, then climbs to about 0.78. Right panel 'Accuracy — gap = 0.072 at epoch 50': cyan train accuracy reaches 1.0 while red val accuracy wobbles below 0.94 and ends at about 0.93, leaving a clear gap.">
  <div class="vis-caption">Real numbers from <code>solution_demonstrate_overfitting.py</code>. Train loss falls to almost zero. Val loss reaches its minimum at about epoch 2 and then climbs for the rest of the run: the textbook overfitting signature.</div>
</div>

**Healthy training:** Both train and val loss decrease together and converge toward the same low value.

**Overfitting signature:** Val loss stops falling, then starts rising, while train loss continues decreasing. A big network on a small dataset gets there very quickly. These are the numbers of the lab run. Your own numbers can differ a little: another TensorFlow version or processor changes the last digits.

| Epoch range | Train loss     | Val loss                   | What's happening                     |
|:------------|:---------------|:---------------------------|:-------------------------------------|
| 1 to 2      | 0.351 to 0.199 | 0.268 to **0.245 (best)**  | Both learning: healthy               |
| 3 to 10     | falls to 0.075 | starts rising, 0.305 at 10 | Validation has already turned        |
| 10 to 50    | falls to 0.001 | **rises to 0.779**         | Overfitting: model memorising noise  |

The point where val loss hits its minimum is the ideal stopping point. Training beyond that point makes the model worse on unseen data.

> **Want to go deeper?** [Overfitting (Wikipedia)](https://en.wikipedia.org/wiki/Overfitting)

---

## What each task asks you to do

### Task 1: Build and train the large network

Build 3 × Dense(256) with sigmoid output, train for 50 epochs with no regularisation. Print the total parameter count (should be >130,000) and final train vs val accuracy.

### Task 2: Plot the diverging curves

Plot train loss vs val loss on a single graph. You should see val loss start rising within the first few epochs while train loss continues falling. This is the core overfitting signal.

### Task 3: Measure the gap

Print the numerical overfitting gap. An accuracy gap above 0.05 is significant. A loss gap has no such limit, so look at how it grows: here from 0.05 at epoch 2, where the val loss is lowest, to 0.78 at epoch 50. These numbers give you a baseline to compare against in exercises 2-4.

### Task 4: More depth (bonus)

Add 2 more Dense(256) layers (5 total) and compare the final gaps. Both models fit the training data almost perfectly, so the accuracy gaps are about equal. The loss gap shows the difference: it is larger for the deeper model in the lab. Extra depth without regularisation does not help.

---

## Common mistakes

- **Training for too few epochs**: With only a few epochs you may not see divergence. Use 50.
- **Using small Dense layers**: Dense(16)×3 won't overfit much. You need Dense(256) to see the effect clearly.
- **Forgetting to set random seed**: Without `keras.utils.set_random_seed(42)`, results vary significantly between runs.

**Next step**

- Do the [lab](handson.md)
- Back to the [lesson index](../README.md)
