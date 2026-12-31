# Bias and Variance

Two detectors reach the same poor score on new traffic. One asks a single question; the other asks up to twenty. Do they have the same problem? No, and the cure for one makes the other worse. Before you change a model, find out in which direction it is wrong.

## Two ways to be wrong

**Bias** is the error of a model that is too simple. It cannot follow the real pattern, whatever data it gets. Think of one alarm threshold for the whole day. It is too strict at midday and too loose at night, and another month of logs will not repair it. This is underfitting.

**Variance** is the error of a model that reacts too strongly to its training data. Train it on the logs of two different weeks and you get two different detectors. Each has learned the accidents of its own week. This is overfitting, seen from the side: the model depends on which rows it happened to see.

Usually you trade one for the other. More depth lowers the bias and raises the variance. The best model lies between the extremes, where the sum of both errors is smallest.

## How to tell them apart

Compare two numbers: the score on the training data and the score on validation data. The lab does this for three trees.

| Tree | Training | Validation | Gap | Diagnosis |
|:--|--:|--:|--:|:--|
| Depth 1 | 0.767 | 0.787 | -0.020 | High bias |
| Depth 5 | 0.882 | 0.863 | 0.019 | Good balance |
| Depth 50 | 1.000 | 0.787 | 0.213 | High variance |

The validation score alone cannot separate the first tree from the last: both have 0.787. The training score can. The simple tree is weak even on the data it learned from. The complex tree is perfect there and loses 21 points on new data. The small negative gap at depth 1 is chance: these 400 validation rows were slightly easier than the training rows.

The picture shows the same three depths as maps. Look at the shape of the border between the two areas.

<div class="lecture-visual">
  <img src="/static/lecture_assets/cv_decision_boundaries.png" alt="Three maps of the same connections. Depth 1 has one straight border and scores 0.720. Depth 5 has a border with a few steps and strips and scores 0.733. Depth 50 has many small boxes and scores 0.667">
  <div class="vis-caption">One cut, a few steps, many small boxes. These trees see only two combined values (PCA) instead of six features, so they score lower than in the table.</div>
</div>

## Does more data help?

It depends on the problem. A **learning curve** trains the same model on more and more rows and records both scores each time.

<div class="lecture-visual">
  <img src="/static/lecture_assets/cv_learning_curves.png" alt="Three charts of accuracy against the number of training rows, from 96 to 960. Depth 1: both lines end together near 0.77. Depth 5: the lines move towards each other, to 0.89 and 0.82. Depth 50: training stays at 1.00 and validation ends near 0.75">
  <div class="vis-caption">Learning curves of the lab, each point an average of five runs. Two low lines that meet mean bias. A wide gap means variance.</div>
</div>

At depth 1 both lines meet near 0.77. More rows of the same kind will not lift them; the model needs more depth or better features. At depth 5 the lines move towards each other, so more data can still pay off. At depth 50 the gap stays wide: ten times the rows lift validation only from 0.72 to 0.75. A simpler tree helps much more.

This decides where the budget goes. Labelling another 10,000 alerts can help against variance, but it is wasted against bias. A random forest is another cure for variance: it averages many deep trees whose accidents differ.

> **Security angle:** You already sell both extremes. A fixed threshold in a monitoring rule has high bias: easy to explain, wrong at every unusual hour. A blocklist of file hashes has no tolerance at all: one changed byte, and the known file is unknown again. In the lab, the simple tree misses 64 of 200 attacks. The overfit tree misses 38 but raises 47 false alarms on 200 benign connections, against 25 for the balanced one.

<!-- -->

> **Takeaway:** Low scores everywhere mean the model is too simple. A perfect training score with a weak validation score means it is too complex. Look at both numbers before you change anything.
