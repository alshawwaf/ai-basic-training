# Validation Curve

> Back to [Lesson 2.4: Cross-Validation & Overfitting](../README.md)

---

## What You Will Learn

- How `validation_curve()` automates a cross-validated parameter sweep
- How to interpret the three regions of a validation curve (underfit, sweet spot, overfit)
- How to plot train vs validation score with standard deviation bands
- Why overfitting boundary identification matters for model selection

---

## Concept: What is a Validation Curve?

A validation curve answers the question: **"How does model performance change as I vary one hyperparameter?"**

In Exercise 1 you wrote a manual loop over `max_depth` values. `validation_curve()` does the same thing but:

1. Uses cross-validation (not a single split) for each parameter value
2. Returns both train and validation scores
3. Handles the loop internally — you just specify the parameter name and range

```python
from sklearn.model_selection import validation_curve

train_scores, val_scores = validation_curve(
    DecisionTreeClassifier(random_state=42),
    X_train, y_train,
    param_name='max_depth',
    param_range=np.arange(1, 21),
    cv=5,
    scoring='accuracy'
)
```

The result shapes are both `(n_param_values, n_cv_folds)`. Take `.mean(axis=1)` and `.std(axis=1)` for summary statistics.

> **Want to go deeper?** [Cross-validation (Wikipedia)](https://en.wikipedia.org/wiki/Cross-validation_(statistics))

---

## Concept: Reading the Three Regions

As `max_depth` increases, train and validation scores tell different stories:

<div class="lecture-visual">
  <img src="/static/lecture_assets/cv_validation_curve.png" alt="Line chart of accuracy versus max_depth from 1 to 20 produced by validation_curve with 5-fold CV. The cyan train line with a shaded band of one standard deviation rises from 0.783 to 0.996. The red validation line with its shaded band rises to a peak of 0.838 at depth 6 and falls to 0.762 at depth 20. A green dashed vertical line marks the best depth at 6.">
  <div class="vis-caption">The lab <code>validation_curve()</code> output. Train climbs towards 1.000; validation peaks at depth 6 and then falls. The shaded bands are ±1 std across the 5 CV folds: a narrow band is a trustworthy estimate.</div>
</div>

| `max_depth` | Train score | Val score | Diagnosis |
|:--|:--|:--|:--|
| **1–2 (shallow)** | Low | Low | High bias, model too simple (underfitting) |
| **3–7 (moderate)** | High | **Peaks here** (at 6) | Best complexity, choose a depth here |
| **8–20 (deep)** | Climbs towards 1.000 | Drops | High variance, model memorises training data (overfitting) |

The lab data shows all three regions. The val score is 0.777 at depth 1, peaks at 0.838 at depth 6 and drops to 0.762 at depth 20, while the train score climbs from 0.783 to 0.996.

<div class="lecture-visual">
  <img src="/static/lecture_assets/cv_three_regions.png" alt="The same train and validation curves as above, with the background shaded into three regions. Red shading on the left labelled UNDERFIT (high bias) covers depths 1 and 2. Green shading in the middle labelled SWEET SPOT covers depths 3 to 7. Orange shading on the right labelled OVERFIT (high variance) covers depths 8 to 20.">
  <div class="vis-caption">The same curves with the three regions made explicit. The left red zone is limited by bias; the middle green zone is the sweet spot; in the right orange zone the tree starts memorising noise.</div>
</div>

The gap between train and val score at any point shows how much the model is overfitting. A large gap means the model learned noise that does not generalise.

---

## Concept: std Bands Tell You About Stability

The shaded ±1 std region shows how much the score varies across CV folds.

- **Narrow band**: score is stable — model behaves consistently on different data subsets
- **Wide band**: score is noisy — model is sensitive to which data it sees

When choosing between two depths with similar mean val scores, prefer the one with the narrower band. In the lab, depth 4 scores 0.834 ± 0.007 and depth 6 scores 0.838 ± 0.019, so depth 4 is a sensible choice even though depth 6 has the highest mean.

---

## Concept: RandomForest vs Decision Tree on Validation Curves

A single decision tree overfits dramatically as depth increases — the validation curve drops sharply on the right.

RandomForests are resistant to this because averaging many trees cancels out individual tree noise. The RandomForest validation curve for `n_estimators` typically shows:

- Score improving at small n_estimators values
- Score plateauing — adding more trees stops helping after a point
- Score never dropping significantly

In the lab the forest scores 0.856 with 10 trees, 0.866 with 25 and 0.868 with 200. Its training score reaches 1.000, yet its validation score stays above the best single tree (0.838).

<div class="lecture-visual">
  <img src="/static/lecture_assets/cv_rf_validation_curve.png" alt="Line chart of accuracy versus n_estimators from 10 to 200 for a RandomForestClassifier. The cyan train line rises from 0.987 to 1.000. The red validation line climbs from 0.856 with 10 trees to 0.866 with 25 and stays flat at about 0.868 up to 200. A green dotted horizontal line marks the plateau value.">
  <div class="vis-caption">The lab Random Forest sweep on the same training data. Validation climbs to a plateau and does not drop: more trees cost compute, not accuracy.</div>
</div>

This is why Random Forests are often described as "easier to tune" than single trees.

---

## What Each Task Asks You to Do

### Task 1: Run validation_curve() for max_depth 1-20

Call `validation_curve()` and print a table of mean train and val scores for each depth. See how training accuracy rises towards 1.000 while validation peaks and then falls.

### Task 2: Plot with std bands

Use `plt.fill_between()` to add a shaded ±1 std region around each curve. Add a vertical dashed line at the best depth. This plot visualises the entire bias-variance tradeoff in one chart.

### Task 3: Identify the optimal depth and measure overfitting gap

Extract the best depth by finding `np.argmax(val_mean)`. Print the exact train score, val score, and overfit gap at the best depth. Compare this gap to the one at depth=20.

### Task 4 (BONUS) — RandomForest n_estimators validation curve

Run the same analysis for `RandomForestClassifier` sweeping `n_estimators`. Observe that the validation curve plateaus rather than dropping — Random Forests do not overfit the way single trees do.

---

## Common Mistakes

- **Passing X (all data) instead of X_train**: `validation_curve` should only see training data. The test set must remain untouched for final evaluation.
- **Using `param_range` as a list of strings**: sklearn expects numeric values for numeric parameters. `np.arange(1, 21)` works; `['1','2',...]` does not.
- **Ignoring std bands**: A depth where val score is 0.970 ± 0.001 is more trustworthy than 0.972 ± 0.015. Always look at the band width.
- **Confusing train_scores and val_scores shapes**: Both are `(n_params, n_folds)` — use `axis=1` for the mean across folds, not `axis=0`.

---

## Where next

- **Do the lab:** [Lab 4: Validation Curve: Automatic Parameter Sweep](handson.md)
- **Solution script:** [solution_validation_curve.py](solution_validation_curve.py)
- **Stage project:** [intrusion_detector.py](../../project/intrusion_detector.py)
- **Lesson index:** [Lesson 2.4: Cross-Validation & Overfitting](../README.md)
