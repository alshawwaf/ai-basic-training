# Lab -- Exercise 1: From Regression to Classification

> Follow each step in order. Write the code into your script file as you go. By the final step you will have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `01_from_regression_to_classification.py` in this folder.

---

## Step 2: Add the imports

Add these imports to the top of your file:

```python
import numpy as np               # NumPy: array math + random sampling
import pandas as pd              # pandas: tabular data
import matplotlib.pyplot as plt  # matplotlib: plotting
# Two algorithms side-by-side: linear (regression) vs logistic (classification)
from sklearn.linear_model import LinearRegression, LogisticRegression
```

---

## Step 3: Set up the dataset

This code creates the data for this exercise: 50 legitimate and 50 phishing URL lengths. The two groups overlap, so length alone cannot separate them. Add it after the imports:

```python
np.random.seed(42)  # reproducible RNG
# Legit URLs: shorter, mean ~50 chars, clipped to [10, 100]
url_lengths_legit   = np.random.normal(50, 15, 50).clip(10, 100)
# Phishing URLs: longer, mean ~80 chars, clipped to [30, 250]
url_lengths_phish   = np.random.normal(80, 25, 50).clip(30, 250)
url_lengths = np.concatenate([url_lengths_legit, url_lengths_phish])  # stack both groups
labels = np.array([0]*50 + [1]*50)   # 0=legitimate, 1=phishing
demo_df = pd.DataFrame({"url_length": url_lengths, "is_phishing": labels})
```

---

## Step 4: Show Why Linear Regression Fails

Fit a LinearRegression on demo_df['url_length'] and demo_df['is_phishing']. Then print predictions for url_length = 5 and url_length = 500. Show that at least one prediction is outside [0, 1].

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — Linear regression gives invalid probabilities")
print("=" * 60)
X_demo = demo_df[['url_length']]                                       # 2D feature matrix
y_demo  = demo_df['is_phishing']                                       # 1D label vector (0/1)
lin_model = LinearRegression().fit(X_demo, y_demo)                     # fit a STRAIGHT LINE to 0/1 data
for length in [5, 500]:  # try a very short and very long URL
    pred = lin_model.predict([[length]])[0]                            # the line keeps going forever — no clip
    valid = "valid" if 0 <= pred <= 1 else "INVALID — outside [0,1]!"  # probabilities must live in [0,1]
    print(f"url_length={length:4d}: prediction={pred:.3f}  ← {valid}")
```

Run your file. You should see:

```text
url_length=   5: prediction=-0.330  ← INVALID — outside [0,1]!
url_length= 500: prediction=6.670  ← INVALID — outside [0,1]!
```

A probability of -0.33 or 6.67 makes no sense. (You will also see a `UserWarning` about feature names here and in step 6, because the model was fitted on a DataFrame and now receives a plain list. The predictions are correct, so you can ignore it.)

---

## Step 5: Plot the Sigmoid Function

Create z = np.linspace(-8, 8, 200). Compute sigmoid(z) = 1 / (1 + np.exp(-z)). Plot the S-curve:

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

You should see an S-shaped curve that rises from about 0 on the left to about 1 on the right and crosses 0.5 at z=0.

---

## Step 6: Logistic Regression Probabilities

Fit a LogisticRegression on demo_df['url_length'] (X) and demo_df['is_phishing'] (y). For each url_length in [20, 50, 80, 120, 200], use predict_proba() to get P(phishing). Print the probability and whether the URL would be flagged (>= 0.5).

```python
print("\n" + "=" * 60)
print("TASK 3 — Logistic regression probabilities")
print("=" * 60)
# LogisticRegression wraps a sigmoid around the linear fit → outputs valid probabilities
log_model = LogisticRegression().fit(demo_df[['url_length']], demo_df['is_phishing'])
for length in [20, 50, 80, 120, 200]:
    # predict_proba returns [[P(class 0), P(class 1)]] — [0, 1] picks P(phishing)
    prob = log_model.predict_proba([[length]])[0, 1]
    label = "phishing" if prob >= 0.5 else "legitimate"  # default 0.5 threshold
    print(f"url_length={length:4d}: P(phishing)={prob:.2f} → {label}")
```

```text
url_length=  20: P(phishing)=0.01 → legitimate
url_length=  50: P(phishing)=0.21 → legitimate
url_length=  80: P(phishing)=0.87 → phishing
url_length= 120: P(phishing)=1.00 → phishing
url_length= 200: P(phishing)=1.00 → phishing
```

Every value is now between 0 and 1. The two values of 1.00 are rounded: the model gets very close to 1 but never reaches it.

---

## Step 7: TASK 4 (BONUS) — Find the Decision Boundary

For the 1-feature logistic model, find the url_length where P(phishing) = 0.5 exactly. At this point z=0, so: 0 = coef * url_length + intercept

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Decision boundary")
print("=" * 60)
coef      = log_model.coef_[0][0]    # how much P(phishing) changes per char (in log-odds)
intercept = log_model.intercept_[0]  # the bias term
# At the 0.5 boundary, sigmoid input z = 0  →  coef*x + intercept = 0  →  x = -intercept / coef
boundary  = -intercept / coef
print(f"Decision boundary: url_length = {boundary:.1f} characters")
print("URLs longer than this are classified as phishing by the model.")
```

```text
Decision boundary: url_length = 62.0 characters
URLs longer than this are classified as phishing by the model.
```

---

## Your completed script

At this point your file contains all the working code. Compare it against the matching solution file ([solution_from_regression_to_classification.py](solution_from_regression_to_classification.py)) if anything looks different. It uses the same data and prints the same numbers. It also saves the sigmoid plot as `sigmoid_curve.png` in the folder you run it from and prints one extra line to say so.

---

## Where next

- **Read the lecture:** [Exercise 1: From Regression to Classification](lecture.md)
- **Solution script:** [solution_from_regression_to_classification.py](solution_from_regression_to_classification.py)
- **Next exercise:** [Feature Engineering for URL Phishing Detection](../2_feature_engineering_urls/lecture.md)
- **Lesson index:** [Lesson 1.3: Logistic Regression](../README.md)
