# Feature Importance

You read the importance of each feature, draw it as a chart, and train again with the three strongest features. Work from top to bottom in one file, `03_feature_importance.py`.

## Bring back the data and the tree

If you still have the script of the lab Train and Read the Tree, copy its data part and only add the imports.

```python
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split

# Lets a Windows console print the tick in the first task
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

np.random.seed(42)
n_per_class = 500
```

The generator is the one from the lab How Trees Make Decisions, wrapped in a function. It is long, so it comes in two blocks; the second continues the function of the first.

```python
# Synthetic network traffic: each kind has its own profile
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
```

```python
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
```

```python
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
    X, y, test_size=0.2, random_state=42, stratify=y
)
```

Train the same tree as before:

```python
# The importances come from the trained model
model = DecisionTreeClassifier(max_depth=4, random_state=42)
model.fit(X_train, y_train)
```

## Print the importances

```python
print("=" * 60)
print("TASK 1 — Feature importances (sorted)")
print("=" * 60)
# Total Gini reduction of each feature over all its questions
# Higher value means the feature was more useful for separating classes
importances = model.feature_importances_
imp_df = pd.DataFrame({'feature': FEATURES, 'importance': importances})
imp_df = imp_df.sort_values('importance', ascending=False)
print(imp_df.to_string(index=False))
# Importances always sum to 1.0 -- they are normalised proportions
total = importances.sum()
print(f"\nSum of importances: {total:.3f} {'✓' if abs(total-1.0)<0.001 else '✗'}")
```

Run the file. You should see:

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

Zero means that this tree never asked about the feature. It does not mean that the feature holds no information. In the lab How Trees Make Decisions you saw that port scans average 4.0 failed connections and benign traffic 1.1. The tree asks about ports first, and then failed connections add nothing new.

## Draw a bar chart

Sort upwards: a horizontal bar chart draws the last row at the top.

```python
print("\n" + "=" * 60)
print("TASK 2 — Feature importance bar chart")
print("=" * 60)
print("Bar chart created.")
# Ascending order puts the most important feature at the top
sorted_df = imp_df.sort_values('importance', ascending=True)
fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.barh(sorted_df['feature'], sorted_df['importance'], color='steelblue')
# Label each bar with its numeric importance value
for bar, val in zip(bars, sorted_df['importance']):
    ax.text(bar.get_width() + 0.005, bar.get_y() + bar.get_height()/2,
            f'{val:.3f}', va='center')
ax.set_xlabel('Feature Importance (Mean Decrease in Impurity)')
ax.set_title('Decision Tree Feature Importance — Network Traffic Classifier')
plt.tight_layout()
plt.show()
```

## Train again with three features

```python
print("\n" + "=" * 60)
print("TASK 3 — Top-3 feature model vs full model")
print("=" * 60)
# Train a new tree using only the 3 most important features
# This tests whether the remaining features actually add value
top3 = imp_df.nlargest(3, 'importance')['feature'].tolist()
print(f"Top-3 features: {top3}")
model_top3 = DecisionTreeClassifier(max_depth=4, random_state=42)
model_top3.fit(X_train[top3], y_train)
# Compare: a small accuracy drop means the other features are mostly redundant
acc_full = model.score(X_test, y_test)
acc_top3 = model_top3.score(X_test[top3], y_test)
print(f"Full model accuracy:  {acc_full:.3f}")
print(f"Top-3 model accuracy: {acc_top3:.3f}")
print(f"Accuracy drop:        {acc_full - acc_top3:.3f}")
```

```text
Top-3 features: ['connection_rate', 'unique_dest_ports', 'bytes_sent']
Full model accuracy:  0.858
Top-3 model accuracy: 0.853
Accuracy drop:        0.005
```

The drop of 0.005 is 2 of the 400 test connections. Both models are trained on the training rows only. If you fit the second one on test rows by mistake, the comparison is worthless.

To see redundancy at work, change `top3` to every feature except `connection_rate`. The accuracy is then 0.860, even without the strongest feature: others carry much of the same signal. This is why you train again before you drop a field.

## Bonus: check the ranking against your knowledge

Before you run this, write your own sentence for each feature. Does its place in the ranking make sense to you?

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Security interpretation")
print("=" * 60)
# Map each feature to its security meaning -- why did the tree find it useful?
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

Which of the six would you put into a firewall rule first, and what would an attacker change to avoid it?
