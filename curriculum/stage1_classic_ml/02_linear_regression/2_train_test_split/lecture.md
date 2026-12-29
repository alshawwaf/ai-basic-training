# Train/Test Split

> Back to [Lesson 1.2: Linear Regression](../README.md)

---

## What You Will Learn

- Why evaluating a model on training data gives falsely optimistic results
- How `train_test_split()` works and what its parameters mean
- How to verify a split is proportionally correct
- The concept of data leakage and why it matters in security ML

---

## Concept: The Problem With Evaluating on Training Data

> **Want to go deeper?** [Cross-validation — Wikipedia](https://en.wikipedia.org/wiki/Cross-validation_(statistics))

Imagine you study for an exam using a practice test, then take the *exact same* test as the real exam. Your score looks great — but it does not tell you whether you actually *learned* the material, only that you *memorised* the questions.

The same problem applies to ML models. If you train and evaluate on the same data:

- The model has already "seen" those examples during training
- It can memorise specific data points rather than learn general patterns
- Your error metric can be far lower (better) than it would be on unseen data
- The model may completely fail in production, and your score gives no warning

A model that memorises its training rows is **overfitting**. Scoring on the training data hides it, which is one of the most common errors in beginner ML.

---

## Concept: Train/Test Split

The fix is to hold out a portion of your data *before* training and never touch it until final evaluation. This is an 80/20 split of the server dataset: 400 training points and 100 test points, mixed over the same range of load:

<div class="lecture-visual">
  <img src="/static/lecture_assets/lr_train_test_split.png" alt="Scatter plot of 500 server data points coloured by split: 400 small cyan points for the training set and 100 larger orange points for the test set, spread across the same range">
  <div class="vis-caption">Real <code>train_test_split(test_size=0.2, random_state=42)</code> on the lab dataset. The model never sees the orange test points during <code>fit()</code>.</div>
</div>

**Splitting a 500-row dataset 80/20**

| Subset                              | Rows      | Used by                       | When                           |
|:------------------------------------|:----------|:------------------------------|:-------------------------------|
| **Full dataset**                    | 500       | —                             | starting point                 |
| ⬇ `train_test_split(test_size=0.2)` |           |                               |                                |
| **Training set**                    | 400 (80%) | `model.fit(X_train, y_train)` | model learns the patterns here |
| **Test set**                        | 100 (20%) | `model.score(X_test, y_test)` | LOCKED until final evaluation  |

sklearn provides `train_test_split()`:

```python
from sklearn.model_selection import train_test_split

X_train, X_test, y_train, y_test = train_test_split(
    X,  # features array
    y,  # target array
    test_size=0.2,  # 20% goes to test set
    random_state=42  # reproducible shuffle
)
```

| Parameter      | Purpose                                                         |
|:---------------|:----------------------------------------------------------------|
| `test_size`    | Fraction (0–1) or row count of test data                        |
| `random_state` | Fix the random shuffle for reproducibility                      |
| `shuffle`      | Default True; set False for time-series data                    |
| `stratify`     | Pass the label column to keep class ratios equal in both splits |

---

## Concept: Why the Split Must Be Random

If your data has a natural order (e.g., time-sorted logs), taking the last 20% as test gives a test set that is systematically different from training. The model trains on older traffic and is tested on newer traffic — realistic but often harder. Using `shuffle=True` (default) avoids accidentally encoding any ordering.

**Security exception:** For time-series anomaly detection, you *sometimes* want a chronological split to simulate real deployment. In that case, set `shuffle=False` and take the most recent data as your test set.

---

## Concept: Data Leakage

Data leakage means information from the test set "leaks" into the training process, making results unrealistically good. Common sources:

| Leakage type     | Example                                                               | Fix                                |
|:-----------------|:----------------------------------------------------------------------|:-----------------------------------|
| Direct leakage   | Evaluating on training data                                           | Always split first                 |
| Feature leakage  | Computing statistics (mean, std) on the full dataset before splitting | Fit scalers/encoders on train only |
| Temporal leakage | Using future data to predict the past                                 | Use chronological splits           |
| Label leakage    | Features derived from the target                                      | Audit feature construction         |

In a security context, data leakage can make a model look 99% accurate on your benchmark but fail completely on live traffic.

**Data leakage — what NOT to do**

| Step                                            | Train set     | Test set         | Problem                                          |
|:------------------------------------------------|:--------------|:-----------------|:-------------------------------------------------|
| 1. Have full dataset                            | ✓            | ✓               | fine                                             |
| 2. Call `scaler.fit()` on the **whole** dataset | feeds in      | **feeds in too** | test statistics leak into the scaler             |
| 3. Train model                                  | sees scaled X | —                | model has indirectly seen test distribution      |
| 4. Evaluate on test                             | —             | scored           | the test set is no longer **unseen** data        |

The fix: split first, then fit the scaler on `X_train` only and call `scaler.transform(X_test)` (never `fit_transform`) when the test set arrives.

Fitting on test rows by mistake is a leak too. On this clean data it changes almost nothing:

<div class="lecture-visual">
  <img src="/static/lecture_assets/lr_data_leakage.png" alt="Two side-by-side scatter plots of the server data: left titled WRONG fit on FULL dataset with a red fitted line that has seen the orange test points, right titled RIGHT fit on TRAIN only with a green fitted line that ignored the test points">
  <div class="vis-caption">Same data, two pipelines. The left line was fitted on all 500 rows, the right one on the 400 training rows. Both have a slope of 1.82 and a test R² of 0.979, so the score alone does not show the mistake.</div>
</div>

How much harm a leak does depends on what leaks. The scaler leak is usually tiny: in 100 random splits of the phishing data of Lesson 1.3 it never changed the accuracy. A leaked label is the dangerous kind. With one extra column that repeats the label in 99% of the rows, the same model scored 0.99 on the test set, and only 0.68 once that column was empty, as it is on live traffic (average of 30 random draws). Without the leaked column it scores 0.895.

---

## What Each Task Asks You to Do

### Task 1: Evaluate on Training Data (the Wrong Way)

Intentionally fit a model on all 500 rows and evaluate on the same 500 rows. Record the R² score. The score looks great, but on its own it says nothing about new data.

### Task 2: Perform the Split

Use `train_test_split(X, y, test_size=0.2, random_state=42)`. Print the shape of all four arrays. Verify that train + test = 500 rows.

### Task 3: Compare Train vs Test Evaluation

Fit a model on `X_train`/`y_train`. Evaluate it on `X_train` (training R²) and on `X_test` (test R²). Print both. The gap between them reveals how much the model has overfit. Here the gap is tiny, because a line with two parameters cannot memorise 400 rows.

### Task 4 (BONUS) — Stratified Split Exploration

The `stratify` parameter is used for classification. Create a binary column `high_load` (True if `requests_per_second > 100`) and demonstrate that `stratify=high_load` keeps the same proportion of high-load samples in both splits. In this dataset 53.4% of the rows are high load. With `stratify` you get 53.5% in the training set and 53.0% in the test set. Without it, the same `random_state=42` gives 54.8% and 48.0%.

---

## Expected Outputs

```text
TASK 1 — Evaluating on training data (WRONG)
R² on full dataset (train=test): 0.980

TASK 2 — Train/test split shapes
X_train: (400, 1)   y_train: (400,)
X_test:  (100, 1)    y_test:  (100,)
Total rows: 500 ✓

TASK 3 — Train vs Test R²
Training R²: 0.980
Test R²:     0.979
Gap (overfit indicator): 0.002
```

The small gap means the model generalises well.

---

## Common Mistakes

| Mistake                                                       | Consequence                                      | Fix                                                    |
|:--------------------------------------------------------------|:-------------------------------------------------|:-------------------------------------------------------|
| Fitting on all data, evaluating on test                       | Still data leakage (model saw test during fit)   | Fit on `X_train` only                                  |
| Forgetting `random_state`                                     | Different split each run; irreproducible results | Always set `random_state=42`                           |
| Reshaping X incorrectly                                       | `ValueError: Expected 2D array`                  | Use `X.values.reshape(-1, 1)`                          |
| Computing feature statistics on full dataset before splitting | Feature leakage                                  | Split first, then compute statistics on train set only |

---

## Where next

- **Do the lab:** [Lab 2: Train/Test Split](handson.md)
- **Solution script:** [solution_train_test_split.py](solution_train_test_split.py)
- **Next exercise:** [Fit and Predict](../3_fit_and_predict/lecture.md)
- **Lesson index:** [Lesson 1.2: Linear Regression](../README.md)
