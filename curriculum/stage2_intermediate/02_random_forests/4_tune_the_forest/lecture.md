# Tune the Forest

> Back to [Lesson 2.2: Random Forests](../README.md)

---

## What You Will Learn

- How `n_estimators` affects accuracy and training time
- How `max_features` controls tree diversity vs individual tree quality
- When adding more trees stops helping (the learning curve plateau)
- How to pick the most cost-effective forest size

---

## Concept: n_estimators — More Trees, Diminishing Returns

Adding trees always reduces variance — but the improvement shrinks quickly:

| n_estimators | Accuracy gain (lab data) | Training time |
|:-------------|:-------------------------|:--------------|
| 1 → 10       | +8.4%                    | Low           |
| 10 → 50      | +2.5%                    | Moderate      |
| 50 → 100     | +0.2%                    | Moderate      |
| 100 → 500    | +0.1%                    | High          |
| 500 → 1000   | -0.1%                    | Very high     |

<div class="lecture-visual">
  <img src="/static/lecture_assets/rf_learning_curve.png" alt="Line chart of test accuracy versus n_estimators on a log x-axis with markers at 1, 5, 10, 25, 50, 100, 200, 500. The line jumps steeply from 0.733 at 1 tree to 0.817 at 10 and 0.838 at 25, reaches 0.842 at 50, then stays between 0.844 and 0.845 through 500. A vertical orange dashed line marks the elbow at 50 trees.">
  <div class="vis-caption">Real lab learning curve. Steep gains up to 25 trees, a small one at 50, then almost nothing. Beyond the elbow at 50 trees you pay CPU time for less than 0.5% on this data.</div>
</div>

The "elbow" of the learning curve is where accuracy starts to plateau. In this lesson it means the smallest forest that scores within 0.5% of the best one: 50 trees here. Beyond the elbow, you are paying CPU time for tiny gains.

Treat the elbow as the minimum and 100 trees as the default. On the lab data, 20 forests that differ only in their seed spread with a std of 0.004 at 10 trees, 0.002 at 50 and 0.001 at 100. The step from 50 to 100 mostly buys a steadier score, not a higher one, and it costs a fraction of a second.

> **Want to go deeper?** [Random forest (Wikipedia)](https://en.wikipedia.org/wiki/Random_forest)

---

## Concept: max_features — Diversity vs Quality

| max_features       | Trees use                   | Effect                                              |
|:-------------------|:----------------------------|:----------------------------------------------------|
| `None` (all)       | All features at every split | Trees are similar → less diversity → worse ensemble |
| `'sqrt'` (default) | √7 ≈ 2.6 → 2 features       | Good diversity; most common choice                  |
| `'log2'`           | log₂(7) ≈ 2.8 → 2 features  | Same as `'sqrt'` here; fewer with many features     |
| `0.5`              | 50% of features → 3         | Less diversity than `'sqrt'`                        |

For PE file features (7 features), `max_features='sqrt'` → 2 features per split. The lab shows both sides of the tradeoff:

- **Too few (1):** each tree must split on whatever feature it is dealt. One tree alone scores 0.708, against 0.721 to 0.724 for the larger settings.
- **Too many (`None`, all 7):** one tree alone is as good as the others (0.722), but the trees agree more, so the vote corrects less. The OOB score falls to 0.834, against 0.837 to 0.839 for 2 to 5 features.
- **In between (2 to 5):** the best OOB scores. The default `'sqrt'` is among them.

The differences are small, under one percentage point. `max_features` is fine tuning, while going from 1 tree to 50 gains 11 points.

<div class="lecture-visual">
  <img src="/static/lecture_assets/rf_max_features.png" alt="Bar chart of OOB score for max_features in 1, 2, 3, 4, 5, sqrt, log2 and None. The sqrt bar is highlighted in cyan; the others are grey. Values: 1 gives 0.834, 2 gives 0.837, 3 gives 0.839, 4 gives 0.838, 5 gives 0.837, sqrt and log2 give 0.837, None gives 0.834. The y-axis starts just below the lowest bar, so small gaps look large.">
  <div class="vis-caption">Real lab numbers, ranked by OOB score so that the test set is not used for tuning. The y-axis is cut: the whole spread is about half a percentage point, and the default <code>sqrt</code> is close to the best.</div>
</div>

<div class="lecture-visual">
  <img src="/static/lecture_assets/rf_time_vs_accuracy.png" alt="Scatter plot with training time (CPU seconds on one core) on the x-axis and test accuracy on the y-axis. Eight cyan dots, each annotated with its n_estimators (1, 5, 10, 25, 50, 100, 200, 500). Accuracy climbs steeply at almost no cost up to 50 trees; the dot for 500 trees is far to the right at nearly the same accuracy. Title: Sweet spot, cheapest training time at the accuracy plateau.">
  <div class="vis-caption">Cost against benefit, with the time measured on one core. The sweet spot is the cheapest dot already on the plateau: 50 trees on this data. Your times will differ.</div>
</div>

---

## What Each Task Asks You to Do

### Task 1: n_estimators Learning Curve

Train forests with n_estimators = [1, 5, 10, 25, 50, 100, 200, 500]. Record test accuracy and training time for each. Print a table and plot accuracy vs n_estimators.

### Task 2: Find the Elbow

From the learning curve, identify the smallest n_estimators whose accuracy is within 0.5% of the best one on the curve. Print this "recommended minimum" value.

### Task 3: max_features Comparison

For n_estimators=100, compare max_features = [1, 2, 3, 4, 5, 'sqrt', 'log2', None]. For each, print the average accuracy of one tree alone, the OOB score of the forest and its test accuracy. Sort by OOB score, so that you do not tune on the test set.

### Task 4 (BONUS) — Training Time vs Accuracy Tradeoff

Create a 2D scatter plot with training time on x-axis and test accuracy on y-axis. Label each point with n_estimators. Identify the "sweet spot" (high accuracy, low training time).

---

## Expected Outputs

```text
TASK 1 — n_estimators learning curve
 n_estimators |  Test Acc |  Time (s)
--------------------------------------
            1 |     0.733 |      0.05
            5 |     0.792 |      0.07
           10 |     0.817 |      0.09
           25 |     0.838 |      0.17
           50 |     0.842 |      0.27
          100 |     0.844 |      0.51
          200 |     0.844 |      0.91
          500 |     0.845 |      2.22

TASK 2 — Find the elbow of the learning curve
Elbow at n_estimators=50: 0.842 is within 0.5% of the best (0.845)
Recommended minimum n_estimators: 50

TASK 3 — max_features comparison
max_features |  One tree |       OOB |      Test
--------------------------------------------------
           3 |     0.722 |     0.839 |     0.842 ← best
           4 |     0.724 |     0.838 |     0.842
           2 |     0.721 |     0.837 |     0.844
        sqrt |     0.721 |     0.837 |     0.844
        log2 |     0.721 |     0.837 |     0.844
           5 |     0.723 |     0.837 |     0.841
        None |     0.722 |     0.834 |     0.837
           1 |     0.708 |     0.834 |     0.846
```

Your times will differ. The accuracies will not.

---

## Common Mistakes

| Mistake                                           | Consequence                                 | Fix                                 |
|:--------------------------------------------------|:--------------------------------------------|:------------------------------------|
| Using n_estimators=10                             | High variance, unreliable predictions       | Use 100; never go below the elbow   |
| Using max_features=None                           | Trees are more correlated, less diverse     | Use 'sqrt' or 'log2'                |
| Picking n_estimators based on training time alone | May sacrifice accuracy                      | Use the elbow of the accuracy curve |
| Forgetting n_jobs=-1 for the timing test          | Timing on 1 core; misleading for production | Use n_jobs=-1 consistently          |

---

## Where next

- **Do the lab:** [Lab 4: Tune the Forest](handson.md)
- **Solution script:** [solution_tune_the_forest.py](solution_tune_the_forest.py)
- **Next lesson:** [Lesson 2.3: k-Means Clustering (Unsupervised Learning)](../../03_clustering_anomaly/README.md)
- **Lesson index:** [Lesson 2.2: Random Forests](../README.md)
