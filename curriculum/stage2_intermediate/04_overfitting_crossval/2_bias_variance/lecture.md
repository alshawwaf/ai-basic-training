# Bias-Variance Tradeoff

> Back to [Lesson 2.4: Cross-Validation & Overfitting](../README.md)

---

## What You Will Learn

- What "high bias" (underfitting) and "high variance" (overfitting) mean
- How to visualise all three regimes: underfit, good fit, overfit
- How to describe bias-variance in terms of security model behaviour

---

## Concept: Bias and Variance

**Bias** is the error from wrong assumptions. A high-bias model is too simple to capture the true pattern — it underfits. Every time you train it on different data, you get the same wrong answer.

**Variance** is the error from sensitivity to small fluctuations in training data. A high-variance model is too complex — it overfits. Train it on different data subsets and you get wildly different models.

| Regime | Depth | Bias | Variance | Train | Val | Gap | Decision boundary |
|:--|:--|:--|:--|:--|:--|:--|:--|
| **Underfit** | 1 | High | Low | 76.7% | 78.7% | -2.0% | A flat line, too simple to learn the pattern |
| **Good fit** | 5 | Medium | Medium | 88.2% | 86.3% | 1.9% | A clean split that captures the real decision boundary |
| **Overfit** | 50 | Low | High | 100% | 78.7% | 21.3% | A wiggly line around noise that memorises every training point |

The Train, Val and Gap columns are the lab results. Underfit and overfit get the same validation score here, but the training score tells them apart: low for the underfit tree, perfect for the overfit one. The small negative gap at depth 1 is chance, because this validation set was slightly easier than the training set. The other columns describe the general pattern.

**The sweet spot** is the depth where both bias and variance are low enough — validation accuracy is highest.

<div class="lecture-visual">
  <img src="/static/lecture_assets/cv_decision_boundaries.png" alt="Three side-by-side scatter plots in 2D PCA space showing the decision regions for depth 1, depth 5 and depth 50, with cyan benign and red attack validation points on top. Depth 1 has one straight vertical boundary and scores 0.720. Depth 5 has one main boundary with a few steps and strips and scores 0.733. Depth 50 has many small jagged boxes and scores 0.667.">
  <div class="vis-caption">Same data, three depth regimes. Depth 1 cuts the plane in two: high bias. Depth 5 follows the edge between the two classes more closely. Depth 50 wraps individual training points: high variance. These trees see only two PCA values instead of six features, so they score lower than the trees in the table.</div>
</div>

<div class="lecture-visual">
  <img src="/static/lecture_assets/cv_learning_curves.png" alt="Three side-by-side line charts of accuracy versus training set size, from 96 to 960 rows. Depth 1: train and validation end together at about 0.77 (high bias, more data does not help). Depth 5: train falls from 0.93 to 0.89 while validation rises from 0.80 to 0.82, a small gap. Depth 50: train stays at 1.00 and validation stays near 0.75, a large gap that does not close with more data.">
  <div class="vis-caption">Learning curves show bias and variance at a glance. Both lines flat and low → bias. Both lines moving towards each other → good fit. A wide, stable gap → variance.</div>
</div>

> **Want to go deeper?** [Bias-variance tradeoff (Wikipedia)](https://en.wikipedia.org/wiki/Bias%E2%80%93variance_tradeoff)

---

## Concept: Security Implications

| Regime                  | Security impact                                                |
|:------------------------|:---------------------------------------------------------------|
| Underfit (high bias)    | Misses many attacks — model is too simple to learn the pattern |
| Good fit                | Balanced detection and false-positive rates                    |
| Overfit (high variance) | Works on training data but fails on new attack variants        |

In the lab, the underfit tree catches 68% of the attacks in the validation set, the good fit 85% and the overfit tree 81%. The overfit tree also flags more benign traffic by mistake: 23.5% against 12.5% for the good fit.

An overfitted intrusion detector may look perfect on its training data but miss new attacks in production because it has memorised the training set's specific noise, not the general attack pattern.

---

## What Each Task Asks You to Do

### Task 1: Train Three Models

Train depth=1 (underfit), depth=5 (good fit), depth=50 (overfit). Print train and val accuracy for each.

### Task 2: Compare Classification Reports

Print classification_report for all three on the validation set. Show how each regime manifests in per-class metrics.

### Task 3: Visualise the Three Regimes in PCA Space

Use PCA to project to 2D. Plot three side-by-side scatter plots showing the decision boundary for each depth.

### Task 4 (BONUS) — Learning Curves

Use `learning_curve()` from sklearn to show how training set size affects bias/variance for depth=1 vs depth=5 vs depth=50.

---

## Expected Outputs

```text
TASK 1 — Three regimes: underfit vs good vs overfit
Depth     Regime |   Train |     Val |    Gap
--------------------------------------------------
    1   UNDERFIT |   0.767 |   0.787 | -0.020
    5   GOOD FIT |   0.882 |   0.863 |  0.019
   50    OVERFIT |   1.000 |   0.787 |  0.213
```

---

## Where next

- **Do the lab:** [Lab 2: Bias-Variance Tradeoff](handson.md)
- **Solution script:** [solution_bias_variance.py](solution_bias_variance.py)
- **Next exercise:** [K-Fold Cross-Validation](../3_kfold_crossval/lecture.md)
- **Lesson index:** [Lesson 2.4: Cross-Validation & Overfitting](../README.md)
