# From Probability to Decision

You read the probabilities of the model, try five thresholds and find the one that reaches a given goal. Work from top to bottom in one file, `04_threshold_tuning.py`.

## Rebuild the model

Data, split and model are the same as in the lab Train and Evaluate. If you have that file, copy its first part up to `model.fit` and add the new imports from the last line here.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import (precision_score, recall_score, f1_score,
                             precision_recall_curve)

np.random.seed(42)
def make_urls(n_legit, n_phish):
    legit = pd.DataFrame({
        'url_length':     np.random.normal(50, 15, n_legit).clip(10, 100).astype(int),
        'num_dots':       np.random.poisson(2.1, n_legit),
        'has_at_symbol':  (np.random.rand(n_legit) < 0.05).astype(int),
        'uses_https':     (np.random.rand(n_legit) < 0.82).astype(int),
        'num_subdomains': np.random.poisson(0.8, n_legit),
        'has_ip_address': (np.random.rand(n_legit) < 0.02).astype(int),
        'num_hyphens':    np.random.poisson(0.4, n_legit),
        'path_length':    np.random.normal(18, 10, n_legit).clip(0, 60).astype(int),
        'is_phishing':    0
    })
```

```python
    phish = pd.DataFrame({
        'url_length':     np.random.normal(80, 25, n_phish).clip(30, 250).astype(int),
        'num_dots':       np.random.poisson(3.8, n_phish),
        'has_at_symbol':  (np.random.rand(n_phish) < 0.20).astype(int),
        'uses_https':     (np.random.rand(n_phish) < 0.61).astype(int),
        'num_subdomains': np.random.poisson(1.8, n_phish),
        'has_ip_address': (np.random.rand(n_phish) < 0.12).astype(int),
        'num_hyphens':    np.random.poisson(1.4, n_phish),
        'path_length':    np.random.normal(35, 18, n_phish).clip(0, 150).astype(int),
        'is_phishing':    1
    })
    both = pd.concat([legit, phish], ignore_index=True)
    return both.sample(frac=1, random_state=42)   # shuffle the rows

df = make_urls(500, 500)
FEATURES = ['url_length', 'num_dots', 'has_at_symbol', 'uses_https',
            'num_subdomains', 'has_ip_address', 'num_hyphens', 'path_length']
```

```python
X = df[FEATURES]
y = df['is_phishing']
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled  = scaler.transform(X_test)
model = LogisticRegression(max_iter=1000, random_state=42)
model.fit(X_train_scaled, y_train)
```

## Look at the probabilities

`[:, 1]` picks the phishing column. Pass the scaled test data, because the model was trained on scaled data.

```python
print("=" * 60)
print("TASK 1 — Probability scores vs hard labels")
print("=" * 60)
probs = model.predict_proba(X_test_scaled)[:, 1]
results = pd.DataFrame({
    'P(phishing)':     probs,
    'predicted_label': (probs >= 0.5).astype(int),
    'actual':          y_test.values
})
print(results.head(10).to_string(index=False))
p = results['P(phishing)']
close_calls = results[(p > 0.4) & (p < 0.6)]
print(f"\nClose calls (P between 0.4 and 0.6): {len(close_calls)}")
```

The first ten answers are all right, and the last line reports 9 close calls. The mistakes sit further down: 21 of the 200 URLs lie on the wrong side of 0.5.

## Compare five thresholds

```python
print("\n" + "=" * 60)
print("TASK 2 — Threshold comparison table")
print("=" * 60)
print(f"{'Threshold':>10} | {'Precision':>9} | {'Recall':>7} | "
      f"{'F1':>6} | {'Flagged':>8}")
print("-" * 55)
for thresh in [0.2, 0.3, 0.5, 0.7, 0.8]:
    y_pred = (probs >= thresh).astype(int)
    p = precision_score(y_test, y_pred, zero_division=0)
    r = recall_score(y_test, y_pred)
    f = f1_score(y_test, y_pred)
    print(f"{thresh:>10.2f} | {p:>9.3f} | {r:>7.3f} | "
          f"{f:>6.3f} | {y_pred.sum():>8}")
```

```text
 Threshold | Precision |  Recall |     F1 |  Flagged
-------------------------------------------------------
      0.20 |     0.778 |   0.980 |  0.867 |      126
      0.30 |     0.829 |   0.920 |  0.872 |      111
      0.50 |     0.883 |   0.910 |  0.897 |      103
      0.70 |     0.946 |   0.870 |  0.906 |       92
      0.80 |     0.977 |   0.840 |  0.903 |       86
```

Precision rises, recall falls. F1 hardly moves, so it cannot make the choice for you.

## Reach a goal

Your manager wants at least 95% of the phishing caught. Start at 0.90 and go down. The first threshold that reaches the goal is the highest one, so it has the fewest false alarms.

```python
print("\n" + "=" * 60)
print("TASK 3 — Find threshold for recall >= 0.95")
print("=" * 60)
for thresh in np.arange(0.9, 0.0, -0.01):
    y_pred = (probs >= thresh).astype(int)
    r = recall_score(y_test, y_pred)
    if r >= 0.95:
        p = precision_score(y_test, y_pred, zero_division=0)
        print(f"Highest threshold for recall>=0.95: {thresh:.2f}")
        print(f"  Actual recall:    {r:.3f}")
        print(f"  Precision:        {p:.3f}")
        print(f"  URLs flagged:     {y_pred.sum()} / {len(y_test)}")
        break
```

```text
Highest threshold for recall>=0.95: 0.24
  Actual recall:    0.960
  Precision:        0.800
  URLs flagged:     120 / 200
```

The goal costs you one false alarm in every five alerts.

## Bonus: draw every threshold at once

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Precision-recall curve")
print("=" * 60)
precision_vals, recall_vals, thresholds_pr = precision_recall_curve(y_test, probs)
plt.figure(figsize=(8, 6))
plt.plot(recall_vals, precision_vals, label='PR Curve')
idx_05 = np.argmin(np.abs(thresholds_pr - 0.5))   # the point closest to 0.5
plt.scatter(recall_vals[idx_05], precision_vals[idx_05],
            color='red', zorder=5, label='Threshold=0.5')
plt.xlabel('Recall')
plt.ylabel('Precision')
plt.title('Precision-Recall Curve — Phishing Classifier')
plt.legend()
plt.grid(True)
plt.show()
```

Each point on the curve is one threshold. The curve stays high for a long time and then drops: the last few attacks are the expensive ones.

## Try it yourself

Suppose a missed attack costs you as much as ten false alarms. Loop over the thresholds from 0.05 to 0.95, calculate `10 * missed + false_alarms` for each, and print the cheapest one. Then change the 10 to 1 and watch the best threshold move.

At the end compare your file with the solution. It prints the same numbers.
