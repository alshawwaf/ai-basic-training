# Lab -- Exercise 2: Feature Engineering for URL Phishing Detection

> Follow each step in order. Write the code into your script file as you go. By the final step you will have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `02_feature_engineering_urls.py` in this folder.

---

## Step 2: Add the imports

Add these imports to the top of your file:

```python
import numpy as np               # NumPy: array math + random sampling
import pandas as pd              # pandas: tabular data
import matplotlib.pyplot as plt  # matplotlib: plotting
```

---

## Step 3: Set up the dataset

This code creates the data for this exercise. The two classes overlap on purpose: every feature leans one way for phishing, but none of them separates the classes alone. Add it after the imports:

```python
np.random.seed(42)  # reproducible RNG
n = 1000
half = n // 2  # 500 legit + 500 phishing
def make_urls(n_legit, n_phish):
    # Legitimate URLs: shorter, fewer dots, mostly HTTPS, rare @ symbols and IPs
    legit = pd.DataFrame({
        'url_length':     np.random.normal(50, 15, n_legit).clip(10, 100).astype(int),
        'num_dots':       np.random.poisson(2.1, n_legit),               # ~2 dots typical
        'has_at_symbol':  (np.random.rand(n_legit) < 0.05).astype(int),  # 5% have @
        'uses_https':     (np.random.rand(n_legit) < 0.82).astype(int),  # 82% HTTPS
        'num_subdomains': np.random.poisson(0.8, n_legit),
        'has_ip_address': (np.random.rand(n_legit) < 0.02).astype(int),  # 2% use raw IPs
        'num_hyphens':    np.random.poisson(0.4, n_legit),
        'path_length':    np.random.normal(18, 10, n_legit).clip(0, 60).astype(int),
        'is_phishing':    0
    })
    # Phishing URLs: longer, more dots/subdomains, more @ symbols and IPs, less HTTPS
    phish = pd.DataFrame({
        'url_length':     np.random.normal(80, 25, n_phish).clip(30, 250).astype(int),
        'num_dots':       np.random.poisson(3.8, n_phish),
        'has_at_symbol':  (np.random.rand(n_phish) < 0.20).astype(int),  # 20% have @
        'uses_https':     (np.random.rand(n_phish) < 0.61).astype(int),  # 61% HTTPS
        'num_subdomains': np.random.poisson(1.8, n_phish),
        'has_ip_address': (np.random.rand(n_phish) < 0.12).astype(int),  # 12% use raw IPs
        'num_hyphens':    np.random.poisson(1.4, n_phish),
        'path_length':    np.random.normal(35, 18, n_phish).clip(0, 150).astype(int),
        'is_phishing':    1
    })
    # Concatenate then shuffle so phishing isn't all clustered at the bottom
    return pd.concat([legit, phish], ignore_index=True).sample(frac=1, random_state=42)
df = make_urls(half, half)
# The 8 numeric features the model will learn from (label is 'is_phishing')
FEATURES = ['url_length', 'num_dots', 'has_at_symbol', 'uses_https',
            'num_subdomains', 'has_ip_address', 'num_hyphens', 'path_length']
```

---

## Step 4: Inspect the Dataset

Print: shape, class balance (value_counts), first 5 rows, missing values.

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — Dataset inspection")
print("=" * 60)
print(f"Shape: {df.shape}")  # (rows, cols) — should be (1000, 9)
print("\nClass balance:")
print(df['is_phishing'].value_counts())  # 50/50 split — perfectly balanced
print(f"\nFirst 5 rows:\n{df.head()}")
print(f"\nMissing values: {df.isnull().sum().sum()}")  # double-sum collapses to a single number
```

Run your file. You should see:

```text
Shape: (1000, 9)

Class balance:
is_phishing
1    500
0    500
Name: count, dtype: int64

Missing values: 0
```

---

## Step 5: Compare Feature Means by Class

Group by 'is_phishing' and compute the mean of each feature. Print the result transposed (features as rows, classes as columns). Identify the top 3 features with the largest absolute difference between classes.

```python
print("\n" + "=" * 60)
print("TASK 2 — Feature means by class")
print("=" * 60)
# .groupby('is_phishing') splits the table into 0-rows and 1-rows; .mean() averages each feature per group
means = df.groupby('is_phishing')[FEATURES].mean()
print(means.T.to_string())  # transpose so features are rows
# Rank by the raw gap between the class means (features with large values win this ranking)
diff = (means.loc[1] - means.loc[0]).abs().sort_values(ascending=False)
print(f"\nTop 3 most discriminative features:")
print(diff.head(3))
```

```text
is_phishing          0       1
url_length      49.610  79.834
num_dots         2.092   3.658
has_at_symbol    0.060   0.164
uses_https       0.820   0.628
num_subdomains   0.776   1.874
has_ip_address   0.016   0.124
num_hyphens      0.420   1.412
path_length     16.972  34.168

Top 3 most discriminative features:
url_length     30.224
path_length    17.196
num_dots        1.566
dtype: float64
```

This ranking compares raw differences, so features with large values win. `url_length` and `path_length` are counted in characters, while `has_at_symbol` can never differ by more than 1. The correlations in step 7 put all features on the same scale.

---

## Step 6: Plot Feature Distributions

Create a 2x2 grid of histograms for: url_length, num_dots, num_subdomains, path_length For each, plot overlapping histograms for phishing (red) and legitimate (blue)

```python
print("\n" + "=" * 60)
print("TASK 3 — Feature distribution plots")
print("=" * 60)
print("Distribution plots created.")
fig, axes = plt.subplots(2, 2, figsize=(10, 8))  # 2x2 grid of histograms
plot_features = ['url_length', 'num_dots', 'num_subdomains', 'path_length']
for ax, feat in zip(axes.flat, plot_features):  # axes.flat = walk grid as 1D
    # Boolean mask for legit rows; alpha=0.5 lets the two histograms overlap
    df[df['is_phishing']==0][feat].hist(ax=ax, bins=20, alpha=0.5,
                                        color='steelblue', label='Legitimate')
    df[df['is_phishing']==1][feat].hist(ax=ax, bins=20, alpha=0.5,
                                        color='red', label='Phishing')
    ax.set_title(feat)  # show which feature this panel is
    ax.legend()
plt.tight_layout()
plt.show()
```

---

## Step 7: TASK 4 (BONUS) — Correlation with Phishing Label

Compute the Pearson correlation of each feature with 'is_phishing'. Print the correlations sorted descending. Identify which features are most positively correlated and which (if any) are negatively correlated.

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Feature-label correlations")
print("=" * 60)
# Pearson correlation between every feature and the label; drop the self-correlation
correlations = df[FEATURES + ['is_phishing']].corr()['is_phishing'].drop('is_phishing')
print(correlations.sort_values(ascending=False))  # positive = predicts phishing, negative = predicts legit
```

```text
url_length        0.603146
path_length       0.520324
num_hyphens       0.463948
num_dots          0.446927
num_subdomains    0.426444
has_ip_address    0.211643
has_at_symbol     0.164888
uses_https       -0.214757
Name: is_phishing, dtype: float64
```

`uses_https` is negative because HTTPS is less common among the phishing URLs. On this common scale `num_hyphens` moves ahead of `num_dots`.

---

## Your completed script

At this point your file contains all the working code. Compare it against the matching solution file ([solution_feature_engineering_urls.py](solution_feature_engineering_urls.py)) if anything looks different. It uses the same data and prints the same numbers.

---

## Where next

- **Read the lecture:** [Exercise 2: Feature Engineering for URL Phishing Detection](lecture.md)
- **Solution script:** [solution_feature_engineering_urls.py](solution_feature_engineering_urls.py)
- **Next exercise:** [Train and Evaluate the Phishing Classifier](../3_train_and_evaluate/lecture.md)
- **Lesson index:** [Lesson 1.3: Logistic Regression](../README.md)
