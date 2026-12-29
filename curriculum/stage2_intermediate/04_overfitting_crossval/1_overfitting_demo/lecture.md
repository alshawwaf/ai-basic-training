# Overfitting Demo

> Back to [Lesson 2.4: Cross-Validation & Overfitting](../README.md)

---

## What You Will Learn

- How to generate an overfitting diagnostic plot (train vs validation accuracy vs depth)
- At which depth the model transitions from generalising to memorising
- Why the validation curve peaks before training accuracy does
- How to identify the overfitting point programmatically

---

## Concept: The Train/Validation Split for Hyperparameter Selection

When tuning hyperparameters (like tree depth), you cannot use the test set — that would make the test set information influence your model selection (a form of leakage). Instead:

- **Training set** (60%): the model learns from this
- **Validation set** (20%): used to choose hyperparameters
- **Test set** (20%): final evaluation ONLY — never touched during tuning

This three-way split ensures the test set truly measures generalisation to unseen data.

<div class="lecture-visual">
  <img src="/static/lecture_assets/cv_three_way_split.png" alt="Horizontal stacked bar chart split into three coloured segments. Cyan train segment 1200 samples labelled 'fit the model'; orange validation segment 400 samples labelled 'tune hyperparameters'; red test segment 400 samples labelled 'final evaluation only'. Title: Three-way split: train / validation / test.">
  <div class="vis-caption">Each slice has exactly one job. The test set is sealed in an envelope until the very end — touch it during tuning and you no longer know how the model will behave on new data.</div>
</div>

> **Want to go deeper?** [Overfitting (Wikipedia)](https://en.wikipedia.org/wiki/Overfitting)

---

## Concept: Reading the Divergence

The diagnostic plot shows:

- Training accuracy (blue): rises monotonically with depth
- Validation accuracy (red): rises to a peak, then plateaus or drops

| Curve | At depth 1 | As depth grows |
|:--|:--|:--|
| **Training accuracy** | 0.767 | Rises at every step and reaches 1.000 at depth 20 |
| **Validation accuracy** | 0.787 | Peaks at 0.863 at depth 5, then drops to 0.787 at depth 20 |

A growing gap between the two curves is overfitting. In the lab the gap is 0.019 at depth 5, 0.126 at depth 10 and 0.213 at depth 20. The sweet spot is depth 5, where validation accuracy is highest. A depth-20 tree is perfect on its training data, yet it does no better on new data than a tree with a single split.

The lab data makes this happen for realistic reasons. Benign and attack traffic overlap, and about 10% of the labels are wrong. A deep tree keeps splitting until it has memorised those wrong labels too.

<div class="lecture-visual">
  <img src="/static/lecture_assets/cv_overfit_curve.png" alt="Line chart of accuracy versus max_depth from 1 to 20. The cyan training-accuracy line rises from 0.767 at depth 1 to 1.000 at depth 20. The red validation-accuracy line rises to a peak of 0.863 at depth 5 and then falls back to 0.787 at depth 20. A green dashed vertical line marks the sweet spot at depth 5. An orange double-headed arrow at depth 20 labels the train-val gap as 0.21.">
  <div class="vis-caption">The numbers from <code>solution_overfitting_demo.py</code>. Training accuracy climbs to 1.000 at depth 20, validation peaks at depth 5 and falls back to where it started. The widening gap on the right is overfitting in plain sight.</div>
</div>

The **overfitting point** is where the gap between training and validation becomes "too large" — typically where validation accuracy starts to decline or plateau while training continues to rise.

---

## What Each Task Asks You to Do

### Task 1: Three-Way Split

Split the intrusion detection dataset into 60% train, 20% validation, 20% test. Print sizes.

### Task 2: Depth Sweep

Sweep max_depth 1–20. Record train accuracy and validation accuracy for each. Print table.

### Task 3: Plot and Identify Overfitting Point

Plot the two curves. Identify the depth where validation accuracy is highest. Mark it on the plot.

### Task 4 (BONUS) — Report the Gap at Key Depths

Print the train-val gap at depths 1, 5, 10, and 20. See how the gap grows.

---

## Expected Outputs

```text
TASK 1 — Three-way split
Train size:      1200 (60%)
Validation size: 400  (20%)
Test size:       400  (20%)
...
TASK 2 — Depth sweep
Depth |   Train |     Val |    Gap
-----------------------------------
    1 |   0.767 |   0.787 | -0.020
    2 |   0.823 |   0.828 | -0.004
...
    5 |   0.882 |   0.863 |  0.019
...
   10 |   0.951 |   0.825 |  0.126
...
   20 |   1.000 |   0.787 |  0.213
...
TASK 3 — Overfitting plot
Best validation accuracy at depth=5: 0.863
```

The gap is slightly negative at depths 1 and 2 because this validation set happened to be a little easier than the training set. A single split always carries some luck of this kind.

---

## Common Mistakes

| Mistake                                     | Consequence                                    | Fix                                          |
|:--------------------------------------------|:-----------------------------------------------|:---------------------------------------------|
| Using test set to pick depth                | Leakage — final evaluation is optimistic       | Use validation set for hyperparameter tuning |
| Overfitting to the validation set           | Same problem, smaller scale                    | Use cross-validation (Exercise 3)            |
| Mistaking training curve plateau for "good" | Training always reaches 100% with enough depth | Focus on the validation curve                |

---

## Where next

- **Do the lab:** [Lab 1: Overfitting Demo](handson.md)
- **Solution script:** [solution_overfitting_demo.py](solution_overfitting_demo.py)
- **Next exercise:** [Bias-Variance Tradeoff](../2_bias_variance/lecture.md)
- **Lesson index:** [Lesson 2.4: Cross-Validation & Overfitting](../README.md)
