# Train and Read the Tree

You train the tree, print its rules, draw it and follow one connection to its leaf. Work from top to bottom in one file, `02_train_and_read_the_tree.py`.

## Bring back the data

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.tree import DecisionTreeClassifier, export_text, plot_tree
from sklearn.model_selection import train_test_split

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

Add the random labels and hold back 20% of the rows for the test. `stratify=y` keeps the four classes equally common in both parts.

```python
df = make_traffic()
# About 8% of the rows get a random label, as in messy real alert data
flip = np.random.rand(len(df)) < 0.08
df.loc[flip, 'label'] = np.random.randint(0, 4, flip.sum())
FEATURES    = ['connection_rate', 'bytes_sent', 'bytes_received',
               'unique_dest_ports', 'duration_seconds', 'failed_connections']
CLASS_NAMES = ['benign', 'port_scan', 'exfil', 'DoS']
# Separate features (X) from the target label (y)
X = df[FEATURES]
y = df['label']
# Hold out 20% for testing; stratify keeps class proportions equal in both splits
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
```

## Train the tree

```python
print("=" * 60)
print("TASK 1 — Train the decision tree")
print("=" * 60)
# max_depth=4 limits the tree to 4 levels of splits, preventing overfitting
model = DecisionTreeClassifier(max_depth=4, random_state=42)
model.fit(X_train, y_train)
# A large gap between the two would mean the tree memorised its data
train_acc = model.score(X_train, y_train)
test_acc  = model.score(X_test,  y_test)
print(f"Training accuracy: {train_acc:.3f}")
print(f"Test accuracy:     {test_acc:.3f}")
```

Run the file. You should see:

```text
Training accuracy: 0.844
Test accuracy:     0.858
```

The test score is a little higher. That is chance: these 400 rows happen to be slightly easier. If your numbers differ, check two things: the seed at the top of the file, and `random_state=42` in both the split and the tree. Always judge the model by the second number, because the tree has already seen the training rows.

## Print the rules

```python
print("\n" + "=" * 60)
print("TASK 2 — Tree rules (first 40 lines)")
print("=" * 60)
# export_text prints the tree as human-readable if/else rules
rules = export_text(model, feature_names=FEATURES)
lines = rules.split('\n')
for line in lines[:40]:
    print(line)
# The root split is the most informative feature -- the tree chose it first
root_line = [l for l in lines if '<=' in l][0].strip()
print(f"\nRoot split: {root_line}")
```

```text
|--- connection_rate <= 49.37
|   |--- unique_dest_ports <= 8.50
|   |   |--- bytes_sent <= 9834.48
|   |   |   |--- duration_seconds <= 64.76
|   |   |   |   |--- class: 0
|   |   |   |--- duration_seconds >  64.76
|   |   |   |   |--- class: 2
|   |   |--- bytes_sent >  9834.48
...
Root split: |--- connection_rate <= 49.37
```

Class 0 is benign, 1 is port_scan, 2 is exfil and 3 is DoS. Find the path that leads to `class: 1` on the low-rate side and say it as a sentence. Some cuts end in the same class on both sides. They make the groups purer without changing the verdict.

## Draw the tree

```python
print("\n" + "=" * 60)
print("TASK 3 — Tree visualisation")
print("=" * 60)
print("Tree visualisation created.")
# filled=True colours each box by its most common class
plt.figure(figsize=(20, 10))
plot_tree(model,
          feature_names=FEATURES,
          class_names=CLASS_NAMES,
          filled=True,
          rounded=True,
          fontsize=10)
plt.title("Decision Tree: Network Traffic Classifier (max_depth=4)")
plt.tight_layout()
plt.show()
# a) Root splits on connection_rate: DoS has very high rate, others are lower
# b) Left subtree (low rate): separates benign, port_scan, exfil by bytes_sent and ports
```

Read the root and one box below it. How many connections arrive, and which class leads? The figure size is on purpose: with the default size the boxes are too small to read.

## Bonus: follow one connection

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Trace a sample through the tree")
print("=" * 60)
# Pick one test sample and walk it through the tree to see how prediction works
sample = X_test.iloc[[0]]
print("Sample features:")
print(sample.to_string())
pred_class = model.predict(sample)[0]
# predict_proba returns the fraction of training samples in the leaf node per class
pred_proba = model.predict_proba(sample)[0]
print(f"\nPredicted class: {CLASS_NAMES[pred_class]} ({pred_class})")
print("Class probabilities:")
for name, p in zip(CLASS_NAMES, pred_proba):
    print(f"  {name:10s}: {p:.3f}")
```

```text
Predicted class: DoS (3)
Class probabilities:
  benign    : 0.028
  port_scan : 0.021
  exfil     : 0.018
  DoS       : 0.933
```

The script also prints the connection: 87.8 connections per second, 4 ports, 911 bytes, 8.3 seconds. Trace it through your printed rules; you should arrive at a leaf with `class: 3`. The double brackets in `iloc[[0]]` keep the row a table, which scikit-learn expects. The probabilities are the shares of the classes among the training rows in that leaf.
