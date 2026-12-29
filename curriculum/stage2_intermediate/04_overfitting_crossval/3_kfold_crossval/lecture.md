# K-Fold Cross-Validation

> Back to [Lesson 2.4: Cross-Validation & Overfitting](../README.md)

---

## What You Will Learn

- Why a single train/test split gives unreliable performance estimates
- How K-fold cross-validation uses all data for both training and validation
- How 5-fold and 10-fold CV compare: similar means, different spread between folds
- How to use `cross_val_score()` from sklearn

---

## Concept: Why Single Splits Are Unreliable

With a single 80/20 split, your test set is one random 20% sample. If that 20% happened to be "easy" examples, your score is optimistically high. If it was "hard", it's pessimistically low. You can't tell which.

**K-fold CV solution:**

1. Divide data into K equal folds
2. For k=1 to K: train on K-1 folds, evaluate on fold k
3. Average the K evaluation scores

<div class="lecture-visual">
  <img src="/static/lecture_assets/cv_kfold_diagram.png" alt="Diagram of 5 rows of 5 coloured cells. Each row is labelled Fold 1 through Fold 5 and contains 4 cyan 'train' cells and exactly one orange 'TEST' cell. The TEST cell shifts one position to the right with each row, so by row 5 every chunk has been the test set exactly once.">
  <div class="vis-caption">5-fold layout: rotate the test chunk through every position. Five model fits, five scores, one mean ± std at the end.</div>
</div>

Final estimate: **mean ± std** of the five scores (e.g. `0.837 ± 0.015`). Every sample serves as test exactly once and as training in K−1 iterations, so the score is averaged over the entire dataset. The spread (`std`) tells you how far a score from one single split could be off.

The K scores give you a distribution — mean and std — that is far more reliable than a single split.

<div class="lecture-visual">
  <img src="/static/lecture_assets/cv_single_vs_kfold.png" alt="Bar chart comparing three measurement methods at depth 5. Grey bar: single 80/20 split, one number, 0.858. Cyan bar: 5-fold CV mean 0.837 with an orange error bar of 0.015 and 5 individual fold dots. Violet bar: 10-fold CV mean 0.841 with an orange error bar of 0.017 and 10 individual fold dots.">
  <div class="vis-caption">The single split happened to land at 0.858, above all five fold scores; CV puts the model at 0.837 ± 0.015. On its own, the single number does not tell you that it was lucky.</div>
</div>

> **Want to go deeper?** [Cross-validation (Wikipedia)](https://en.wikipedia.org/wiki/Cross-validation_(statistics))

---

## Concept: 5-fold vs 10-fold

| Setting | Bias                                          | Spread between folds             | Compute   |
|:--------|:----------------------------------------------|:---------------------------------|:----------|
| 5-fold  | Slightly higher (each model uses 80% of data) | Usually smaller (larger folds)   | Fast      |
| 10-fold | Lower (each model uses 90%)                   | Usually larger (smaller folds)   | 2× slower |

Do not read the larger 10-fold spread as a worse estimate. Each fold is half the size, so each single score is noisier, but twice as many scores are averaged. Both means use every sample once, and in the lab they land close together: 0.837 for 5-fold and 0.841 for 10-fold.

For datasets with 2000+ samples, 5-fold is usually sufficient. 10-fold is used when data is scarce.

---

## What Each Task Asks You to Do

### Task 1: Single Split vs K-Fold

Compare a single 80/20 split score to 5-fold CV mean±std. Show the confidence you gain from CV.

### Task 2: 5-Fold vs 10-Fold Comparison

Run both. Compare mean and std of scores. See that the means agree closely, while the 10-fold scores spread a little more because each fold is smaller.

### Task 3: CV for Multiple Depths

Run 5-fold CV for depths 1-15. Plot mean CV accuracy ± std. Compare to the single-split validation curve from Exercise 1.

### Task 4 (BONUS) — StratifiedKFold

Verify that `cross_val_score` preserves class balance in each fold. Print the class ratio for 5 folds.

---

## Expected Outputs

```text
TASK 1 — Single split vs 5-fold CV
Single test split score: 0.858
5-fold CV mean: 0.837 ± 0.015
Individual fold scores:  [0.856 0.844 0.819 0.847 0.819]
...
TASK 2 — 5-fold vs 10-fold CV
5-fold CV: mean=0.837, std=0.0154
10-fold CV: mean=0.841, std=0.0173
...
TASK 3 — 5-fold CV across depths
Best depth by CV: 6 (mean CV acc = 0.838)
```

The single split (0.858) lands above all five fold scores. Judged by that one number, the model would look about two points better than its cross-validated average.

The Task 3 plot is drawn from the values in `cv_means` and `cv_stds`. At selected depths they are:

<div class="lecture-visual">
  <img src="/static/lecture_assets/cv_depth_sweep.png" alt="Line chart of 5-fold cross-validation accuracy versus max_depth from 1 to 15. Cyan line with markers and a light cyan band of one standard deviation around it. The mean climbs from 0.777 at depth 1 to a plateau around 0.835 between depths 3 and 7, with the highest point 0.838 at depth 6, then falls back to 0.777 at depth 15. A green dashed vertical line marks the best depth at 6.">
  <div class="vis-caption">CV-based depth sweep on the lab data. The shaded ±1 std band shows not just the best depth but how confident the answer is: a depth where the band is narrow is a more trustworthy choice.</div>
</div>

| Depth | CV mean | CV std | Reading |
|:--|:--|:--|:--|
| 1 | 0.777 | 0.021 | Underfit |
| 4 | 0.834 | 0.007 | Close to the best, with a small spread |
| 5 | 0.837 | 0.015 | Close to the best |
| 6 | 0.838 | 0.019 | Highest mean |
| 10 | 0.806 | 0.021 | Overfitting |
| 15 | 0.777 | 0.026 | No better than depth 1 |

Exercise 1 picked depth 5 from a single validation split, and CV picks depth 6. The two differ by less than 0.001 in CV mean, far less than the spread between folds. Treat depths 4 to 6 as equally good and prefer the simpler tree.

---

## Common Mistakes

| Mistake                       | Consequence                           | Fix                                                                |
|:------------------------------|:--------------------------------------|:-------------------------------------------------------------------|
| Not using stratify in CV      | Folds may have different class ratios | Use `StratifiedKFold` (default in cross_val_score for classifiers) |
| Using test set in CV loop     | Leakage                               | CV uses only training data                                         |
| Reporting CV mean without std | Hides reliability concerns            | Always report mean ± std                                           |

---

## Where next

- **Do the lab:** [Lab 3: K-Fold Cross-Validation](handson.md)
- **Solution script:** [solution_kfold_crossval.py](solution_kfold_crossval.py)
- **Next exercise:** [Validation Curve](../4_validation_curve/lecture.md)
- **Lesson index:** [Lesson 2.4: Cross-Validation & Overfitting](../README.md)
