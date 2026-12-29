# Scaling and Validation

> Back to [Lesson 2.1: Feature Engineering](../README.md)

---

## What You Will Learn

- The difference between `StandardScaler` and `MinMaxScaler`
- Why you must fit scalers on training data only
- How to validate that your feature engineering pipeline produces sensible results
- Which models need scaling, and what it does to their score
- How to assemble a complete feature matrix and verify it is ML-ready

---

## Concept: StandardScaler vs MinMaxScaler

| Scaler | Formula | Output range | Best for |
|:--|:--|:--|:--|
| `StandardScaler` | z = (x - mean) / std | Unbounded; ~[-3, 3] typical | Linear models, neural networks |
| `MinMaxScaler` | z = (x - min) / (max - min) | [0, 1] on the data it was fitted on | KNN, when you need bounded output |

**Same five values scaled two different ways**

| Raw value | StandardScaler (z-score) | MinMaxScaler ([0, 1]) | Notes |
|:--|:--|:--|:--|
| 10 | -0.55 | 0.00 |  |
| 100 | -0.51 | 0.02 |  |
| 150 | -0.48 | 0.03 |  |
| 200 | -0.46 | 0.04 |  |
| 5,000 | +2.00 | 1.00 | the outlier |

One extreme value squeezes the normal values with either scaler. `StandardScaler` puts them between `-0.55` and `-0.46`, because the outlier inflates both the mean and the standard deviation. `MinMaxScaler` is forced to fit *everything* into `[0, 1]`, so the outlier pins itself to `1.00` and the four normal values land between `0.00` and `0.04`.

**For network security data:**

- `bytes_per_second` can have extreme outliers (a single large transfer → very high value)
- `StandardScaler` has no fixed upper bound, so new extreme values stay visible, but outliers still shift its mean and standard deviation. When they dominate, `RobustScaler` (median and interquartile range) or a log transform is the usual fix
- `MinMaxScaler` is sensitive to outliers: one extreme value compresses all others

<div class="lecture-visual">
  <img src="/static/lecture_assets/fe_scaler_compare.png" alt="Three histograms of bytes_per_second for the 1,600 training rows of the lab. Left grey histogram shows the raw values: median 3,731, a long tail and a largest value of 89,627 bytes per second. Middle cyan histogram shows the StandardScaler version: range -0.9 to 15.6, median -0.30. Right orange histogram shows the MinMaxScaler version: range 0 to 1, median 0.039. All three have the same shape, with most rows at the far left.">
  <div class="vis-caption">Same column, three views. Both scalers only shift and stretch the values, so the shape stays the same and only the axis changes. The long tail pushes the normal rows close together in both; <code>MinMaxScaler</code> also fixes the largest value at 1.0.</div>
</div>

> **Want to go deeper?** [Standard score (Wikipedia)](https://en.wikipedia.org/wiki/Standard_score)

---

## Concept: Fit on Train, Transform Both

This rule cannot be broken:

```python
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)  # learns mean and std from train
X_test_scaled = scaler.transform(X_test)  # applies SAME mean/std to test
```

**The contract — fit once, on the train side; reuse on the test side**

| Step | Input     | Call                                                                        | Output           |
|-----:|:----------|:----------------------------------------------------------------------------|:-----------------|
|    1 | `X_train` | `scaler.fit_transform(X_train)` — *learns* mean & std from train and scales | `X_train_scaled` |
|    2 | `X_test`  | `scaler.transform(X_test)` — applies the **same** mean & std (no `fit`)     | `X_test_scaled`  |

Calling `.fit()` on the test side leaks the test distribution into the scaler and corrupts your evaluation.

If you fit the scaler on `X_test` or the full dataset, the test set's distribution leaks into the scaling parameters, giving optimistic performance estimates.

<div class="lecture-visual">
  <img src="/static/lecture_assets/fe_scaler_leakage.png" alt="Two-panel diagram. Left panel 'Correct: fit on TRAIN, transform BOTH' in green: X_train (green) and X_test (orange) both flow through a single scaler.fit box that learned mean and std only from X_train; both produce scaled outputs. Right panel 'Wrong: fit on EVERYTHING (data leakage)' in red: X_train and X_test both feed a scaler.fit on train+test box (red), which then scales both. Caption beneath right panel: test set leaks its mean and std into the scaler, optimistic scores.">
  <div class="vis-caption">The scaler must learn its parameters from training data alone. Letting test rows enter <code>fit()</code> contaminates the evaluation.</div>
</div>

**In a pipeline:**

```python
from sklearn.pipeline import Pipeline
pipeline = Pipeline([
    ('scaler', StandardScaler()),
    ('model', LogisticRegression())
])
pipeline.fit(X_train, y_train)  # scaler fits only on X_train inside the pipeline
pipeline.score(X_test, y_test)  # scaler uses train statistics on X_test
```

<div class="lecture-visual">
  <img src="/static/lecture_assets/fe_pipeline_flow.png" alt="Horizontal flow diagram. From left to right: green box raw X_train, arrow to cyan box scaler.fit_transform, arrow to violet box model.fit, arrow to dark trained pipeline box. Title above shows the literal sklearn code: Pipeline open bracket scaler StandardScaler comma model LogisticRegression close bracket. Caption: .fit() automatically learns the scaler from train, then .predict() applies transform-only to new data, leakage impossible.">
  <div class="vis-caption">A two-stage <code>Pipeline</code> bakes the fit-on-train-transform-both rule into the API. There is no way to call <code>fit_transform</code> on the test side by accident.</div>
</div>

---

## Concept: Feature Validation Checklist

After engineering features, validate before training:

1. **Shape**: `X.shape` — correct number of rows and features?
2. **Types**: `X.dtypes` — all numeric (float64 or int64)?
3. **Missing values**: `X.isnull().sum()` — any NaN?
4. **Ranges**: `.describe()` — do ranges make physical sense?
5. **Correlations**: `.corr()` — any feature pairs perfectly correlated (multicollinearity)?
6. **Label distribution**: `y.value_counts()` — check class imbalance

---

## What Each Task Asks You to Do

### Task 1: Assemble the Full Feature Matrix

Combine all derived features (bytes_per_second, packet_rate, bytes_ratio, port_risk_score, protocol dummies) into one DataFrame `X`. Print shape, dtypes, and `.describe()`.

### Task 2: Scale with StandardScaler

Split into train/test. Fit StandardScaler on training data. Transform both sets. Verify that the mean of each column in the scaled training set is ~0 and std is ~1.

### Task 3: Compare StandardScaler vs MinMaxScaler

Scale the `bytes_per_second` feature with both scalers, once as it is and once with an extreme outlier in row 0. Print the range of the normal rows each time. See how the outlier squeezes them with either scaler, and where each scaler puts the outlier itself.

### Task 4 (BONUS) — Full Pipeline

Use sklearn `Pipeline` to combine scaler and LogisticRegression. Fit on training data. Score on test data. Then run the same pipeline on the raw columns, and fit LogisticRegression and KNN with and without the scaler, to see what the engineered features and the scaling each add.

---

## Expected Outputs

These lines come from a run of the solution script. `...` marks lines left out.

```text
TASK 1 — Assemble the full feature matrix

Shape: (2000, 6)
All dtypes:
bytes_per_second    float64
packet_rate         float64
bytes_ratio         float64
port_risk_score       int64
proto_TCP             int64
proto_UDP             int64
dtype: object

Missing values: 0

Descriptive statistics:
       bytes_per_second  packet_rate  bytes_ratio  port_risk_score  proto_TCP  proto_UDP
...
mean            5310.48        15.85         1.25             1.80       0.69       0.18
...
min              276.68         0.79         0.04             1.00       0.00       0.00
...
max            89626.79       200.00        14.22             5.00       1.00       1.00

TASK 2 — Scale with StandardScaler (fit on train only)

Column means after scaling (should all be ~0.00):
  bytes_per_second     -0.0000
  packet_rate          +0.0000
...

Column stds after scaling (should all be ~1.00):
  bytes_per_second     1.0000
  packet_rate          1.0000
...

TASK 3 — StandardScaler vs MinMaxScaler on bytes_per_second

Largest real value: 89,627, outlier: 5,000,000

StandardScaler:
  no outlier normal rows -0.939 to 15.606, median -0.300, row 0 at 0.300
  outlier    normal rows -0.066 to 0.650, median -0.038, row 0 at 39.950

MinMaxScaler:
  no outlier normal rows 0.000 to 1.000, median 0.039, row 0 at 0.075
  outlier    normal rows 0.000 to 0.018, median 0.001, row 0 at 1.000

One outlier squeezes the normal rows with either scaler. MinMaxScaler also
caps the outlier at 1.0; StandardScaler leaves it far outside the usual range.
When outliers dominate, use RobustScaler or a log transform.

TASK 4 (BONUS) — Full Pipeline

Pipeline training accuracy: 0.860
Pipeline test accuracy:     0.868

The pipeline automatically applies fit_transform to train and
transform-only to test — no manual scaler management needed.

Always ALLOW:               0.693
Raw columns, same pipeline: 0.760

Engineered features  Unscaled   Scaled
LogisticRegression      0.865    0.868
KNN                     0.677    0.863
```

Always answering ALLOW scores 0.693, so read every score against that:

- **Engineered features** lift the pipeline from 0.760 on the raw columns to 0.868.
- **Scaling** lifts KNN from 0.677 to 0.863, because KNN compares distances and unscaled `bytes_per_second` drowns the other columns. Logistic regression learns one weight per column and hardly changes (0.865 against 0.868).

---

## Common Mistakes

| Mistake                                | Consequence                       | Fix                                       |
|:---------------------------------------|:----------------------------------|:------------------------------------------|
| `scaler.fit_transform(X_test)`         | Data leakage                      | Use `scaler.transform(X_test)`            |
| Forgetting NaN handling before scaling | `ValueError` when the model fits  | Fill or drop NaN before scaling           |
| Including the target `y` in `X`        | Perfect prediction (data leakage) | Never include target in feature matrix    |
| Scaling binary features (0/1)          | No harm, but unnecessary          | Skip scaling for already-bounded features |

---

## Where next

- **Do the lab:** [Lab 4: Scaling and Validation](handson.md)
- **Solution script:** [solution_scaling_and_validation.py](solution_scaling_and_validation.py)
- **Next lesson:** [Lesson 2.2: Random Forests](../../02_random_forests/README.md)
- **Lesson index:** [Lesson 2.1: Feature Engineering](../README.md)
