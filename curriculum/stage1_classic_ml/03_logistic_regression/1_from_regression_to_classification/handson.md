# From Regression to Classification

You fit a straight line and a logistic regression to the same 100 URL lengths and compare their answers. Work from top to bottom in one file, `01_from_regression_to_classification.py`, and run it after each step.

## Load the tools and the data

The two groups overlap on purpose: a legitimate URL has about 50 characters, a phishing URL about 80. The seed makes sure that you get the same numbers as this guide.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression, LogisticRegression

np.random.seed(42)
url_lengths_legit = np.random.normal(50, 15, 50).clip(10, 100)
url_lengths_phish = np.random.normal(80, 25, 50).clip(30, 250)
url_lengths = np.concatenate([url_lengths_legit, url_lengths_phish])
labels = np.array([0]*50 + [1]*50)   # 0 = legitimate, 1 = phishing
demo_df = pd.DataFrame({"url_length": url_lengths, "is_phishing": labels})
```

## Show that the line fails

Fit a line to the labels and ask it about a very short and a very long URL.

```python
print("=" * 60)
print("TASK 1 — Linear regression gives invalid probabilities")
print("=" * 60)
X_demo = demo_df[['url_length']]   # two brackets: a table with one column
y_demo = demo_df['is_phishing']
lin_model = LinearRegression().fit(X_demo, y_demo)
for length in [5, 500]:
    pred = lin_model.predict([[length]])[0]
    valid = "valid" if 0 <= pred <= 1 else "INVALID — outside [0,1]"
    print(f"url_length={length:4d}: prediction={pred:.3f}  ← {valid}")
```

```text
url_length=   5: prediction=-0.330  ← INVALID — outside [0,1]
url_length= 500: prediction=6.670  ← INVALID — outside [0,1]
```

> **Note:** Python also prints a `UserWarning` about feature names, here and further below. The model was trained on a table and now gets a plain list. The predictions are correct.

## Draw the sigmoid

```python
print("\n" + "=" * 60)
print("TASK 2 — Sigmoid function plot")
print("=" * 60)
z = np.linspace(-8, 8, 200)
sigmoid_z = 1 / (1 + np.exp(-z))
plt.figure(figsize=(8, 5))
plt.plot(z, sigmoid_z, linewidth=2)
plt.axhline(0.5, color="red", linestyle="--", alpha=0.5, label="threshold = 0.5")
plt.axvline(0, color="red", linestyle="--", alpha=0.5)
plt.xlabel("z (linear score)")
plt.ylabel("σ(z) = P(phishing)")
plt.title("Sigmoid Function (S-curve)")
plt.grid(alpha=0.3)
plt.legend()
plt.show()
```

The curve rises from almost 0 to almost 1 and crosses 0.5 where the score is 0. Close the window to let the script continue.

## Ask for probabilities

Train the logistic regression on the same data. `predict_proba()` returns two columns, first legitimate and then phishing, so `[0, 1]` picks the phishing value of the first row. `predict()` would give you only 0 or 1.

```python
print("\n" + "=" * 60)
print("TASK 3 — Logistic regression probabilities")
print("=" * 60)
log_model = LogisticRegression().fit(demo_df[['url_length']], demo_df['is_phishing'])
for length in [20, 50, 80, 120, 200]:
    prob = log_model.predict_proba([[length]])[0, 1]
    label = "phishing" if prob >= 0.5 else "legitimate"
    print(f"url_length={length:4d}: P(phishing)={prob:.2f} → {label}")
```

```text
url_length=  20: P(phishing)=0.01 → legitimate
url_length=  50: P(phishing)=0.21 → legitimate
url_length=  80: P(phishing)=0.87 → phishing
url_length= 120: P(phishing)=1.00 → phishing
url_length= 200: P(phishing)=1.00 → phishing
```

Every answer now lies between 0 and 1. The two values of 1.00 are rounded; the real ones are slightly smaller.

## Bonus: find the boundary

The model is undecided where the score is 0. Solve `coef × length + intercept = 0` for the length.

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Decision boundary")
print("=" * 60)
coef = log_model.coef_[0][0]
intercept = log_model.intercept_[0]
boundary = -intercept / coef
print(f"Decision boundary: url_length = {boundary:.1f} characters")
print("URLs longer than this are classified as phishing by the model.")
```

```text
Decision boundary: url_length = 62.0 characters
URLs longer than this are classified as phishing by the model.
```

## Try it yourself

Add one extreme value and see which model stays calm. Append a phishing URL of 2,000 characters to the lengths, add a 1 to the labels, and train both models again. Ask each for a URL of 80 characters. The line changes its answer clearly, because it has to pass close to the new point. The logistic regression barely moves: a very long phishing URL is a case it already had right.

Now compare your file with the solution. It prints the same numbers and also saves the plot as `sigmoid_curve.png`.
