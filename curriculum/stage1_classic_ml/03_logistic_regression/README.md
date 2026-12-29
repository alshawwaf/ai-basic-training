# Logistic Regression

Logistic regression answers yes or no. You turn URLs into features, train a classifier that gives each one a probability of being phishing, and then choose the threshold at which a probability becomes an alert.

---

## Concept: Yes or No Decisions

Linear regression predicts a number. Logistic regression predicts a **probability** and then converts it into a binary decision: 0 or 1, yes or no, malicious or benign.

```text
P(phishing) = sigmoid( w₁×url_length + w₂×num_dots + ... + bias )
```

The sigmoid function squashes any number into the range [0, 1], making it interpretable as a probability:

| Linear score  | Sigmoid output | Interpretation                |
|:--------------|:---------------|:------------------------------|
| Very negative | Near 0.0       | Very likely legitimate        |
| Near 0        | 0.5            | Decision boundary — uncertain |
| Very positive | Near 1.0       | Very likely phishing          |

```text
sigmoid(x) = 1 / (1 + e^(-x))
```

If P(phishing) > 0.5 → classify as phishing.

---

## Real-Life Example: Phishing URL Detector

A phishing URL often has telltale signs:

- Very long URL (to hide the real domain)
- Many dots (e.g. paypal.verify.account.evil.com)
- Contains `@` symbol (when it sits in the host part, the browser ignores everything before it)
- Uses an IP address instead of a domain name
- Has many hyphens in the domain

We extract these as features and train a model to classify URLs as phishing (1) or legitimate (0).

---

## Key Concepts

### Decision Boundary

The model learns a line (in 2D) or hyperplane (in many dimensions) that separates the two classes. Everything on one side = phishing, the other = legit.

### Probability vs Hard Label

```python
model.predict_proba(X)  # returns [P(legit), P(phishing)] for each sample
model.predict(X)  # returns 0 or 1 (uses 0.5 threshold by default)
```

You can lower the threshold (e.g. 0.3) to catch more phishing — at the cost of more false positives. You tune the threshold in exercise 4, and Lesson 1.5 goes deeper.

### Feature Coefficients

```python
model.coef_  # positive = increases P(phishing), negative = decreases it
```

If you scale the features first, as in exercise 3, the size also tells you which features matter most — great for explaining your detector to non-technical stakeholders.

---

## Key sklearn API

In the exercises you work with features from 1,000 generated URLs. Each row has `url_length`, `num_dots`, `has_at_symbol`, and similar columns. Half are phishing (label=1), half are legitimate (label=0). Here's how you train and apply the classifier:

```python
from sklearn.linear_model import LogisticRegression

model = LogisticRegression(max_iter=1000)
model.fit(X_train, y_train)
y_pred = model.predict(X_test)
y_proba = model.predict_proba(X_test)[:, 1]  # probability of being phishing
```

---

## What to Notice When You Run It

1. The classification report — precision, recall, F1 (explained fully in Lesson 1.5). Accuracy on the 200 test URLs is 0.895.
2. Feature coefficients — which URL features are most suspicious? `url_length` comes first, with 1.78.
3. The confusion matrix — how many phishing URLs slipped through? At the default threshold it is 9 of 100.
4. The threshold table: lowering the threshold from 0.5 to 0.2 cuts the missed URLs from 9 to 2, and raises the false alarms from 12 to 28.

---

## Workshop: Phishing URL Classifier

In this workshop you will build a logistic regression classifier that distinguishes phishing URLs from legitimate ones. You will move from linear regression's continuous outputs to classification's probability outputs, engineer security-relevant features from URL metadata, evaluate your model with a proper classification report and confusion matrix, and then tune the decision threshold to match operational priorities (catching every phish vs minimising analyst alert fatigue).

Read each lecture, do its lab, then compare your script with the solution.

| # | Exercise | What it covers | Read | Do | Check |
|:--|:--|:--|:--|:--|:--|
| 1 | **From Regression to Classification** | What makes it classification, the sigmoid function, probability outputs | [Lecture](1_from_regression_to_classification/lecture.md) | [Lab](1_from_regression_to_classification/handson.md) | [Solution](1_from_regression_to_classification/solution_from_regression_to_classification.py) |
| 2 | **Feature Engineering for URL Phishing Detection** | Why URL features matter for phishing detection, dataset creation and inspection | [Lecture](2_feature_engineering_urls/lecture.md) | [Lab](2_feature_engineering_urls/handson.md) | [Solution](2_feature_engineering_urls/solution_feature_engineering_urls.py) |
| 3 | **Train and Evaluate the Phishing Classifier** | LogisticRegression, StandardScaler, classification_report, confusion matrix | [Lecture](3_train_and_evaluate/lecture.md) | [Lab](3_train_and_evaluate/handson.md) | [Solution](3_train_and_evaluate/solution_train_and_evaluate.py) |
| 4 | **Threshold Tuning** | predict_proba(), why 0.5 is not always right, precision-recall tradeoff | [Lecture](4_threshold_tuning/lecture.md) | [Lab](4_threshold_tuning/handson.md) | [Solution](4_threshold_tuning/solution_threshold_tuning.py) |

### Run a solution

Start the script in the main folder of the project, the one that holds `curriculum`:

```bash
python curriculum/stage1_classic_ml/03_logistic_regression/1_from_regression_to_classification/solution_from_regression_to_classification.py
```

---

## Where next

- **Next lesson:** [Lesson 1.4: Decision Trees](../04_decision_trees/README.md)
- **Stage index:** [Stage 1: Classic ML](../README.md)
