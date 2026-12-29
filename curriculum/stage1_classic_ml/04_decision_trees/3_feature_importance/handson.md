# Lab -- Exercise 3: Feature Importance

> Follow each step in order. Write the code into your script file as you go. By the final step you will have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `03_feature_importance.py` in this folder.

---

## Step 2: Add the imports

Add these imports to the top of your file:

```python
import numpy as np                                    # NumPy: array math
import pandas as pd                                   # pandas: tabular data
import matplotlib.pyplot as plt                       # matplotlib: plotting
from sklearn.tree import DecisionTreeClassifier       # the tree algorithm
from sklearn.model_selection import train_test_split  # holdout-set helper
```

---

## Step 3: Set up the dataset

This code creates the data for this exercise. The four traffic types overlap, and about 8% of the rows get a random label to act as labelling mistakes. All four labs of this lesson use the same data. Add the code after the imports:

```python
np.random.seed(42)
n_per_class = 500
def make_traffic():
    benign = pd.DataFrame({
        'connection_rate':    np.random.normal(15, 6, n_per_class).clip(1, 60),
        'bytes_sent':         np.random.normal(5000, 2500, n_per_class).clip(100, 20000),
        'bytes_received':     np.random.normal(8000, 3000, n_per_class).clip(100, 20000),
        'unique_dest_ports':  np.random.poisson(4, n_per_class).clip(1, 20),
        'duration_seconds':   np.random.normal(30, 15, n_per_class).clip(1, 120),
        'failed_connections': np.random.poisson(1, n_per_class),
        'label': 0
    })
    port_scan = pd.DataFrame({
        'connection_rate':    np.random.normal(25, 10, n_per_class).clip(1, 100),
        'bytes_sent':         np.random.normal(2500, 1500, n_per_class).clip(50, 15000),
        'bytes_received':     np.random.normal(5000, 2500, n_per_class).clip(0, 15000),
        'unique_dest_ports':  np.random.normal(15, 6, n_per_class).clip(1, 60).astype(int),
        'duration_seconds':   np.random.normal(12, 8, n_per_class).clip(0.1, 60),
        'failed_connections': np.random.poisson(4, n_per_class),
        'label': 1
    })
    exfil = pd.DataFrame({
        'connection_rate':    np.random.normal(12, 5, n_per_class).clip(1, 60),
        'bytes_sent':         np.random.normal(15000, 6000, n_per_class).clip(1000, 60000),
        'bytes_received':     np.random.normal(5000, 2500, n_per_class).clip(100, 15000),
        'unique_dest_ports':  np.random.poisson(3, n_per_class).clip(1, 20),
        'duration_seconds':   np.random.normal(60, 30, n_per_class).clip(1, 300),
        'failed_connections': np.random.poisson(0.7, n_per_class),
        'label': 2
    })
    dos = pd.DataFrame({
        'connection_rate':    np.random.normal(90, 30, n_per_class).clip(5, 300),
        'bytes_sent':         np.random.normal(1500, 1000, n_per_class).clip(40, 10000),
        'bytes_received':     np.random.normal(3000, 2000, n_per_class).clip(0, 10000),
        'unique_dest_ports':  np.random.poisson(3, n_per_class).clip(1, 20),
        'duration_seconds':   np.random.normal(6, 5, n_per_class).clip(0.1, 40),
        'failed_connections': np.random.poisson(3, n_per_class),
        'label': 3
    })
    return pd.concat([benign, port_scan, exfil, dos], ignore_index=True).sample(
        frac=1, random_state=42
    )
df = make_traffic()
# About 8% of the rows get a random label, as in messy real alert data
flip = np.random.rand(len(df)) < 0.08
df.loc[flip, 'label'] = np.random.randint(0, 4, flip.sum())
FEATURES    = ['connection_rate', 'bytes_sent', 'bytes_received',
               'unique_dest_ports', 'duration_seconds', 'failed_connections']
CLASS_NAMES = ['benign', 'port_scan', 'exfil', 'DoS']
X = df[FEATURES]
y = df['label']
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y  # stratified 80/20 split
)
model = DecisionTreeClassifier(max_depth=4, random_state=42)
model.fit(X_train, y_train)  # exact same model as the previous lab
```

---

## Step 4: Extract and Print Feature Importances

Create a DataFrame with columns 'feature' and 'importance'. Sort by importance descending. Print it. Verify that importances sum to 1.0.

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — Feature importances (sorted)")
print("=" * 60)
# .feature_importances_ = total impurity reduction each feature contributed across all splits
importances = model.feature_importances_
imp_df = pd.DataFrame({'feature': FEATURES, 'importance': importances})
imp_df = imp_df.sort_values('importance', ascending=False)  # most useful feature first
print(imp_df.to_string(index=False))
total = importances.sum()
# Sklearn normalises importances so they always sum to exactly 1.0
print(f"\nSum of importances: {total:.3f} {'✓' if abs(total-1.0)<0.001 else '✗'}")
```

Run your file. You should see:

```text
           feature  importance
   connection_rate    0.372692
 unique_dest_ports    0.314235
        bytes_sent    0.250803
  duration_seconds    0.062270
    bytes_received    0.000000
failed_connections    0.000000

Sum of importances: 1.000 ✓
```

An importance of 0 means this tree never used the feature. It does not mean the feature carries no information. Port scans average 4.0 failed connections against 1.1 for benign traffic, but `unique_dest_ports` separates the scans better, so the tree picks that first.

---

## Step 5: Feature Importance Bar Chart

Create a HORIZONTAL bar chart. Sort features by importance ascending (so most important is at top). Add the importance value as a text label at the end of each bar.

```python
print("\n" + "=" * 60)
print("TASK 2 — Feature importance bar chart")
print("=" * 60)
print("Bar chart created.")
# Ascending sort → barh draws longest bar on TOP (matplotlib quirk)
sorted_df = imp_df.sort_values('importance', ascending=True)  # ascending for horizontal
fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.barh(sorted_df['feature'], sorted_df['importance'], color='steelblue')
# Add the numeric value at the end of each bar so you don't have to eyeball lengths
for bar, val in zip(bars, sorted_df['importance']):
    ax.text(bar.get_width() + 0.005, bar.get_y() + bar.get_height()/2,
            f'{val:.3f}', va='center')
ax.set_xlabel('Feature Importance (Mean Decrease in Impurity)')
ax.set_title('Decision Tree Feature Importance — Network Traffic Classifier')
plt.tight_layout()
plt.show()
```

---

## Step 6: Retrain with Top-3 Features

Identify the top 3 features from imp_df. Retrain the model using only those features. Print and compare accuracy: full model vs top-3 model.

```python
print("\n" + "=" * 60)
print("TASK 3 — Top-3 feature model vs full model")
print("=" * 60)
# Pull the names of the 3 highest-importance features
top3 = imp_df.nlargest(3, 'importance')['feature'].tolist()
print(f"Top-3 features: {top3}")
model_top3 = DecisionTreeClassifier(max_depth=4, random_state=42)
model_top3.fit(X_train[top3], y_train)             # train using only the 3 most useful columns
acc_full = model.score(X_test, y_test)             # full 6-feature model
acc_top3 = model_top3.score(X_test[top3], y_test)  # 3-feature model
print(f"Full model accuracy:  {acc_full:.3f}")
print(f"Top-3 model accuracy: {acc_top3:.3f}")
# Small drop = the other 3 features were redundant; large drop = they mattered
print(f"Accuracy drop:        {acc_full - acc_top3:.3f}")
```

```text
Top-3 features: ['connection_rate', 'unique_dest_ports', 'bytes_sent']
Full model accuracy:  0.858
Top-3 model accuracy: 0.853
Accuracy drop:        0.005
```

The top-3 tree loses 0.005, which is 2 of the 400 test connections. Half of the features do almost all of the work.

---

## Step 7: TASK 4 (BONUS) — Security Interpretation of Importances

Write a comment for each feature explaining whether its importance rank makes intuitive sense from a network security standpoint. Then answer: which feature would you add to a real-time firewall rule first?

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Security interpretation")
print("=" * 60)
print("\n--- Exercise 3 complete. Move to 04_depth_and_overfitting.py ---")
interpretations = {
  "connection_rate":    "Highest importance — DoS is identified by extreme rate.",
  "bytes_sent":         "Separates exfil (very high) from port scans (very low).",
  "unique_dest_ports":  "Port scans hit many ports; benign/exfil hit very few.",
  "duration_seconds":   "Exfil connections last about a minute; DoS/port scans last seconds.",
  "failed_connections": "Port scans produce many failed connections; benign has few.",
  "bytes_received":     "Benign receives more data; attacks mostly send or probe.",
}
for feature, interp in interpretations.items():
  print(f"{feature:22s}: {interp}")
```

---

## Your completed script

At this point your file contains all the working code. Compare it against the matching [solution_feature_importance.py](solution_feature_importance.py) file if anything looks different.

---

## Where next

- **Read the lecture:** [Exercise 3: Feature Importance](lecture.md)
- **Solution script:** [solution_feature_importance.py](solution_feature_importance.py)
- **Next exercise:** [Depth and Overfitting](../4_depth_and_overfitting/lecture.md)
- **Lesson index:** [Lesson 1.4: Decision Trees](../README.md)
