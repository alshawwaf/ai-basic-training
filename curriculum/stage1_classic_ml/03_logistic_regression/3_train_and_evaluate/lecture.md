# Train and Evaluate the Phishing Classifier

> Back to [Lesson 1.3: Logistic Regression](../README.md)

---

## What You Will Learn

- How to scale features before logistic regression and why it matters
- How to train a multi-feature logistic regression classifier
- How to interpret a classification report (precision, recall, F1)
- How to read a confusion matrix in a security context

---

## Concept: Feature Scaling

> **Want to go deeper?** [Logistic regression — Wikipedia](https://en.wikipedia.org/wiki/Logistic_regression)

Logistic regression uses a numerical optimiser (a relative of gradient descent) to find the best weights. If features are on very different scales (e.g., `url_length` ranges 10–250 while `has_at_symbol` is 0/1), the optimiser converges slowly, and you cannot compare the weights with each other.

`StandardScaler` fixes this by transforming each feature to have **mean=0 and std=1**:

```text
z = (x - mean) / std
```

**Critical rule:** Fit the scaler on training data only, then apply (transform) to both training and test data:

```python
from sklearn.preprocessing import StandardScaler
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)  # fits AND transforms
X_test_scaled = scaler.transform(X_test)  # transforms only (no fit!)
```

If you fit the scaler on `X_test` or the full dataset, you leak information about the test distribution into the model.

**Correct scaling workflow**

| Step          | Train side                                                       | Test side                                                          |
|:--------------|:-----------------------------------------------------------------|:-------------------------------------------------------------------|
| 1. Start with | `X_train` (raw values)                                           | `X_test` (raw values)                                              |
| 2. Call       | `scaler.fit_transform(X_train)` — *learns* mean/std *and* scales | `scaler.transform(X_test)` — uses **train's** mean/std, no fitting |
| 3. End with   | `X_train_scaled` (mean ≈ 0, std ≈ 1)                             | `X_test_scaled` (same scale as train)                              |

The scaler is fitted exactly once, on training data only. The test set is then squeezed through that **same** scaler — never re-fitted — so the model meets test inputs on the same scale it learned during training.

---

## Concept: Classification Report

`classification_report()` prints a table of per-class and aggregate metrics:

```text
              precision    recall  f1-score   support

  legitimate       0.91      0.88      0.89       100
    phishing       0.88      0.91      0.90       100

    accuracy                           0.90       200
   macro avg       0.90      0.90      0.89       200
weighted avg       0.90      0.90      0.89       200
```

| Metric        | Formula                            | Security meaning                                                                            |
|:--------------|:-----------------------------------|:--------------------------------------------------------------------------------------------|
| **Precision** | TP / (TP + FP)                     | Of all URLs flagged as phishing, what fraction actually were? (low = analyst alert fatigue) |
| **Recall**    | TP / (TP + FN)                     | Of all actual phishing URLs, what fraction did we catch? (low = missed attacks)             |
| **F1-score**  | 2 × P × R / (P + R)                | Harmonic mean; balances both concerns                                                       |
| **Support**   | count of true labels in that class | Shows class balance                                                                         |

---

## Concept: Confusion Matrix

> **Want to go deeper?** [Confusion matrix — Wikipedia](https://en.wikipedia.org/wiki/Confusion_matrix)

The confusion matrix shows the 4 possible outcomes for a binary classifier:

```text
                     Predicted: Legitimate   Predicted: Phishing
Actual: Legitimate   TN                      FP
Actual: Phishing     FN                      TP
```

| Cell | Name           | Security meaning                                     |
|:----:|:---------------|:-----------------------------------------------------|
|  TN  | True Negative  | Legitimate URL correctly ignored                     |
|  FP  | False Positive | Legitimate URL wrongly blocked (analyst wastes time) |
|  FN  | False Negative | Phishing URL missed! (most dangerous)                |
|  TP  | True Positive  | Phishing URL correctly caught                        |

A good phishing detector **minimises FN** (missed phishing) even at the cost of higher FP (more analyst work).

**Confusion matrix — security perspective**

|                     | Predicted **Legit**        | Predicted **Phishing** | Operational meaning                                        |
|:--------------------|:---------------------------|:-----------------------|:-----------------------------------------------------------|
| **Actual Legit**    | **TN = 88** (correct)      | FP = 12 (false alarm)  | FPs cost analyst time investigating legit URLs             |
| **Actual Phishing** | **FN = 9** (MISSED ATTACK) | **TP = 91** (correct)  | FNs are the dangerous cell — real phishing slipped through |

Read the rows as *what really happened* and the columns as *what the model said*. The diagonal (TN, TP) is the "got it right" cells. The off-diagonal cells are where the costs live — and in a security context, the FN cell is almost always the most expensive.

<div class="lecture-visual">
  <img src="/static/lecture_assets/logreg_confusion_matrix.png" alt="2x2 confusion matrix heatmap from the trained logistic regression model: top-left dark blue TN=88, top-right light FP=12, bottom-left light FN=9 highlighted in red, bottom-right dark blue TP=91. The title shows accuracy, recall and precision">
  <div class="vis-caption">Real <code>confusion_matrix(y_test, model.predict(X_test_scaled))</code> on the held-out test set. The FN cell (9 missed phishing URLs) is highlighted in red — that is the cell to push toward zero in security work.</div>
</div>

---

## Concept: Model Coefficients

After fitting, `model.coef_[0]` contains a weight for each feature. Positive weights push the model toward phishing, negative toward legitimate. Larger absolute values indicate stronger influence.

This interpretability is one reason logistic regression is valued in security: you can explain to a stakeholder *why* a URL was flagged (for example "the model flagged it primarily due to url_length=184 and has_at_symbol=1").

<div class="lecture-visual">
  <img src="/static/lecture_assets/logreg_coefficients.png" alt="Horizontal bar chart of the eight coefficients from the trained logistic regression model. Red bars (positive, push toward phishing), longest first: url_length, path_length, num_dots, num_hyphens, num_subdomains, has_ip_address, has_at_symbol. One cyan bar (negative, push toward legitimate) for uses_https">
  <div class="vis-caption">Real <code>model.coef_[0]</code> from the fitted lab model. <code>url_length</code> has the largest weight (1.78); <code>uses_https</code> is the only feature that pushes toward "legitimate". This is the readout that lets you explain a flag to a stakeholder.</div>
</div>

---

## What Each Task Asks You to Do

### Task 1: Scale Features

Split the dataset (80/20), fit a `StandardScaler` on training data, transform both sets. Print the mean and std of a raw feature vs the scaled version to confirm the transformation worked.

### Task 2: Fit the Model and Print Coefficients

Fit `LogisticRegression(max_iter=1000)` on scaled training data. Print each feature's coefficient sorted by absolute magnitude. Write a comment identifying the most influential features.

### Task 3: Evaluate: Classification Report and Confusion Matrix

Call `predict()` on the test set. Print `classification_report()`. Then print the confusion matrix and label each cell (TP, TN, FP, FN).

### Task 4 (BONUS) — Compare Scaled vs Unscaled

Train a second logistic regression *without* scaling. Compare accuracy and convergence warnings. In this dataset the accuracy hardly changes. The difference is in training: without scaling, the solver does not finish within 100 iterations. With scaling it needs 8.

---

## Expected Outputs

```text
TASK 1 — Feature scaling
Raw url_length:    mean=64.8, std=25.4
Scaled url_length: mean=0.00, std=1.00

TASK 2 — Model coefficients
       feature  coefficient
    url_length     1.776841
   path_length     1.323493
      num_dots     1.218363
   num_hyphens     1.155400
num_subdomains     0.779025
has_ip_address     0.653351
 has_at_symbol     0.381729
    uses_https    -0.344013

TASK 3 — Evaluation: classification report + confusion matrix
              precision    recall  f1-score   support

  legitimate       0.91      0.88      0.89       100
    phishing       0.88      0.91      0.90       100

    accuracy                           0.90       200
   macro avg       0.90      0.90      0.89       200
weighted avg       0.90      0.90      0.89       200

Confusion matrix:
                Predicted Legit  Predicted Phishing
Actual Legit        88 (TN)          12 (FP)
Actual Phish         9 (FN)          91 (TP)

TASK 4 (BONUS) — Scaled vs unscaled comparison
Warning: lbfgs failed to converge after 100 iteration(s) (status=1):
Scaled model accuracy:   0.895
Unscaled model accuracy: 0.890
```

The two accuracies differ by one URL out of 200, so scaling did not make this model more accurate. It made training converge and the coefficients comparable. `uses_https` is negative because HTTPS is more common on the legitimate URLs.

---

## Common Mistakes

| Mistake                                    | Consequence                                              | Fix                                          |
|:-------------------------------------------|:---------------------------------------------------------|:---------------------------------------------|
| `scaler.fit_transform(X_test)`             | Data leakage                                             | Use `scaler.transform(X_test)`               |
| Low `max_iter`                             | `ConvergenceWarning`; model may be sub-optimal           | Set `max_iter=1000` or higher                |
| Ignoring FN count                          | Missing phishing attacks seems acceptable until it isn't | Always check FN in security classifiers      |
| Reading confusion matrix rows as predicted | Rows are actual labels; columns are predicted            | Remember: rows = actual, columns = predicted |

---

## Where next

- **Do the lab:** [Lab 3: Train and Evaluate the Phishing Classifier](handson.md)
- **Solution script:** [solution_train_and_evaluate.py](solution_train_and_evaluate.py)
- **Next exercise:** [Threshold Tuning](../4_threshold_tuning/lecture.md)
- **Lesson index:** [Lesson 1.3: Logistic Regression](../README.md)
