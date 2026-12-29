# Depth and Overfitting

> Back to [Lesson 1.4: Decision Trees](../README.md)

---

## What You Will Learn

- How tree depth controls the complexity of the model
- Why deep trees overfit (memorise training data) and shallow trees underfit
- How to find the "sweet spot" depth using a train/test accuracy sweep
- How to read a depth sweep plot

---

## Concept: Depth Controls Complexity

> **Want to go deeper?** [Overfitting — Wikipedia](https://en.wikipedia.org/wiki/Overfitting)

Every additional level in a decision tree allows the model to create finer and finer distinctions:

|      Depth       | Behaviour                                                              | Risk                              |
|:----------------:|:-----------------------------------------------------------------------|:----------------------------------|
|        1         | Single yes/no question — predicts the majority class on each side      | Underfit — too simple             |
|       4–6        | Captures major patterns without memorising noise                       | Good generalisation               |
|       10+        | Creates tiny leaf nodes that may represent individual training samples | Overfit — memorises training data |
| None (unlimited) | Tree will grow until all leaves are pure                               | Severe overfitting                |

---

## Concept: Overfitting in Decision Trees

An unlimited decision tree will achieve ~100% training accuracy, because it keeps splitting until every leaf is pure, even if a leaf holds a single sample. But when tested on new data, those hyper-specific rules generalise poorly. On the lab data an unlimited tree grows to depth 21 and 240 leaves, scores 1.000 on the training set and only 0.785 on the test set.

**Underfit vs good fit vs overfit**

| Depth | Behaviour                                           | Train accuracy | Test accuracy |   Gap | Verdict      |
|------:|:----------------------------------------------------|---------------:|--------------:|------:|:-------------|
|     1 | one split only — too simple to capture the patterns |            47% |           48% | -1 pp | **underfit** |
|     6 | captures the real patterns, ignores most noise      |            88% |           88% |  1 pp | **good fit** |
|    15 | memorises individual training samples               |            98% |           81% | 17 pp | **overfit**  |

<div class="lecture-visual">
  <img src="/static/lecture_assets/dt_overfit_compare.png" alt="Three side-by-side decision-region plots on the connection_rate vs bytes_sent slice. Left: max_depth=1 with two huge regions, train=0.471 test=0.480. Middle: max_depth=6 with a few large rectangles, train=0.796 test=0.770. Right: max_depth=15 with many thin strips and small regions, train=0.949 test=0.748">
  <div class="vis-caption">Same data, three depths. These trees see only two features, so their scores are lower than in the table. As <code>max_depth</code> grows, the regions break up into thin strips around individual training points: train accuracy rises, test accuracy falls. That is overfitting in pictures.</div>
</div>

The diagnostic is the **gap** between train and test accuracy. A small gap with low scores means underfitting; a small gap with high scores means a good model; a large gap means the model has memorised the training set instead of learning generalisable rules.

**Signs of overfitting:**

- Training accuracy >> Test accuracy
- The gap grows as depth increases
- The tree has many leaf nodes relative to training samples

**Signs of underfitting:**

- Both training and test accuracy are low
- The scores still rise together with each extra level
- The tree is very shallow (depth=1 or 2)
- The model cannot separate classes even in training data

---

## Concept: The Depth Sweep Plot

By training models at every depth from 1 to 15 and plotting both accuracies, you get a diagnostic chart with two curves, one for training accuracy and one for test accuracy:

| Depth range | Training curve           | Test curve                      | What's happening                                                    |
|:------------|:-------------------------|:--------------------------------|:--------------------------------------------------------------------|
| 1 – 3       | climbing                 | climbing alongside it           | **underfit**, the model is still gaining real signal                |
| 4 – 6       | rising slowly            | reaches its peak, 0.877         | **sweet spot** — pick the depth where the test curve first plateaus |
| 7 – 9       | still climbing           | flat, 0.875 to 0.877            | extra depth buys nothing, and the gap starts to grow                |
| 10 +        | climbs to 0.983          | falls to about 0.81             | **overfitting**: the tree memorises noise and wrong labels         |

The "elbow" of the test curve — the point where adding depth stops helping — is the recommended depth. Any deeper and you are paying complexity for memorisation, not generalisation.

<div class="lecture-visual">
  <img src="/static/lecture_assets/dt_depth_sweep.png" alt="Line plot of train accuracy (cyan solid) and test accuracy (red dashed) against max_depth from 1 to 15. Both rise together from about 0.48 to 0.88 at depth 6. Then train climbs on to 0.98, while test stays flat to depth 9 and falls to 0.81. A vertical violet dotted line marks the sweet spot at depth=6. The widening gap between the curves is shaded in red">
  <div class="vis-caption">Real depth sweep on the lab dataset. The two curves move together until depth 6, then they split: the widening red band is the overfit gap. Depth 6 has the best test accuracy (0.877) and almost no gap.</div>
</div>

---

## Concept: Choosing the Best Depth

Two common approaches:

1. **Visual inspection**: Plot the curve and pick the depth where test accuracy first reaches its plateau. This is the "elbow" of the test curve.

2. **Cross-validation** (more robust): Use `cross_val_score()` to evaluate each depth on multiple train/test folds and pick the depth with highest mean CV score. (Covered in Lesson 2.4.)

For this dataset the best depth is 6. Depths 5 to 9 are all within 0.01 of it, so the exact winner depends on the random draw of the data. The fall after depth 10 does not.

---

## What Each Task Asks You to Do

### Task 1: Depth Sweep

Train models with `max_depth` from 1 to 15. Record training and test accuracy for each. Print a formatted table.

### Task 2: Find the Sweet Spot

Identify the depth with the highest test accuracy. Print it with its accuracy.

### Task 3: Plot the Depth Sweep

Create a line plot with depth on the x-axis and accuracy on the y-axis. Plot training accuracy (blue solid) and test accuracy (red dashed). Mark the sweet-spot depth with a vertical dotted line.

### Task 4 (BONUS) — Compare Models

Train three models: depth=1 (underfit), depth=sweet_spot (good), depth=15 (overfit). Print classification reports for all three. Compare the per-class scores at depth=15 with the sweet spot.

---

## Expected Outputs

```text
TASK 1 — Depth sweep (max_depth 1 to 15)
Depth | Train Acc | Test Acc |    Gap
----------------------------------------
    1 |     0.471 |    0.480 | -0.009
    2 |     0.657 |    0.660 | -0.003
    3 |     0.821 |    0.840 | -0.019
    4 |     0.844 |    0.858 | -0.014
    5 |     0.871 |    0.870 |  0.001
    6 |     0.884 |    0.877 |  0.007
    7 |     0.891 |    0.875 |  0.016
    8 |     0.907 |    0.875 |  0.032
    9 |     0.917 |    0.877 |  0.039
   10 |     0.931 |    0.855 |  0.076
   11 |     0.944 |    0.838 |  0.107
   12 |     0.956 |    0.845 |  0.111
   13 |     0.966 |    0.818 |  0.148
   14 |     0.975 |    0.810 |  0.165
   15 |     0.983 |    0.812 |  0.170

TASK 2 — Find the optimal depth
Best test accuracy: 0.877 at depth=6
Recommended max_depth: 6

TASK 3 — Train vs test accuracy plot
Depth sweep plot created.
```

---

## Common Mistakes

| Mistake                                   | Consequence                           | Fix                                                          |
|:------------------------------------------|:--------------------------------------|:-------------------------------------------------------------|
| Only plotting training accuracy           | Cannot see overfitting                | Always plot both train and test                              |
| Using `max_depth=None` (unlimited)        | Severe overfitting                    | Always set a depth limit                                     |
| Picking the depth with the lowest gap     | May choose a depth with poor accuracy | Pick the depth with the highest *test* accuracy              |
| Not re-fitting a new model for each depth | Reusing the same fitted model         | Create a new `DecisionTreeClassifier` in each loop iteration |

---

## Where next

- **Do the lab:** [Lab 4: Depth and Overfitting](handson.md)
- **Solution script:** [solution_depth_and_overfitting.py](solution_depth_and_overfitting.py)
- **Next lesson:** [Lesson 1.5: Model Evaluation](../../05_model_evaluation/README.md)
- **Lesson index:** [Lesson 1.4: Decision Trees](../README.md)
