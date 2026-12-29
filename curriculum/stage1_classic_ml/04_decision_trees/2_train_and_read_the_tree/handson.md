# Lab -- Exercise 2: Train and Read the Tree

> Follow each step in order. Write the code into your script file as you go. By the final step you will have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `02_train_and_read_the_tree.py` in this folder.

---

## Step 2: Add the imports

Add these imports to the top of your file:

```python
import numpy as np               # NumPy: array math
import pandas as pd              # pandas: tabular data
import matplotlib.pyplot as plt  # matplotlib: plotting
# DecisionTreeClassifier = the algorithm; export_text = ASCII rules; plot_tree = visual diagram
from sklearn.tree import DecisionTreeClassifier, export_text, plot_tree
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
CLASS_NAMES = ['benign', 'port_scan', 'exfil', 'DoS']  # 4 attack types
X = df[FEATURES]                                       # 6-column feature matrix
y = df['label']                                        # 0..3 class labels
# stratify=y keeps each class at about 25% in both train and test
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
```

---

## Step 4: Train the Classifier

Create a DecisionTreeClassifier with max_depth=4 and random_state=42. Fit on X_train / y_train. Print training accuracy and test accuracy.

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — Train the decision tree")
print("=" * 60)
# max_depth=4 limits the tree to 4 levels — keeps it readable AND prevents overfitting
model = DecisionTreeClassifier(max_depth=4, random_state=42)
model.fit(X_train, y_train)                # learns the splits that maximise information gain
train_acc = model.score(X_train, y_train)  # how well it fits the training data
test_acc  = model.score(X_test,  y_test)   # how well it generalises (the honest number)
print(f"Training accuracy: {train_acc:.3f}")
print(f"Test accuracy:     {test_acc:.3f}")
```

Run your file. You should see:

```text
Training accuracy: 0.844
Test accuracy:     0.858
```

Test accuracy is slightly higher than training accuracy. That is chance: this test set of 400 rows happened to be a little easier than the training set.

---

## Step 5: Export the Tree as Text Rules

Use export_text(model, feature_names=FEATURES) to get the rule string. Print the first 40 lines. Then identify and print the root node's split feature and threshold.

```python
print("\n" + "=" * 60)
print("TASK 2 — Tree rules (first 40 lines)")
print("=" * 60)
# export_text turns the trained tree into human-readable if/else rules
rules = export_text(model, feature_names=FEATURES)
lines = rules.split('\n')
for line in lines[:40]:  # first 40 lines = enough to see the top of the tree
    print(line)

# The root is the first line that contains '<='
root_line = [l for l in lines if '<=' in l][0].strip()
print(f"\nRoot split: {root_line}")  # the most important question the tree asks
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
|   |   |   |--- bytes_sent <= 11667.31
|   |   |   |   |--- class: 2
|   |   |   |--- bytes_sent >  11667.31
|   |   |   |   |--- class: 2
|   |--- unique_dest_ports >  8.50
|   |   |--- duration_seconds <= 38.02
|   |   |   |--- unique_dest_ports <= 9.50
|   |   |   |   |--- class: 1
|   |   |   |--- unique_dest_ports >  9.50
|   |   |   |   |--- class: 1
|   |   |--- duration_seconds >  38.02
|   |   |   |--- class: 0
|--- connection_rate >  49.37
|   |--- unique_dest_ports <= 10.00
|   |   |--- duration_seconds <= 18.79
|   |   |   |--- connection_rate <= 113.87
|   |   |   |   |--- class: 3
|   |   |   |--- connection_rate >  113.87
|   |   |   |   |--- class: 3
|   |   |--- duration_seconds >  18.79
|   |   |   |--- duration_seconds <= 20.96
|   |   |   |   |--- class: 1
|   |   |   |--- duration_seconds >  20.96
|   |   |   |   |--- class: 3
|   |--- unique_dest_ports >  10.00
|   |   |--- class: 1

Root split: |--- connection_rate <= 49.37
```

In the printed rules, class 0 is benign, 1 is port_scan, 2 is exfil and 3 is DoS. Some splits lead to the same class on both sides: they make the leaves purer without changing the verdict.

---

## Step 6: Visualise the Tree

Use plot_tree() to create a figure. Set: feature_names=FEATURES, class_names=CLASS_NAMES, filled=True, fontsize=10 Figure size: (20, 10).

```python
print("\n" + "=" * 60)
print("TASK 3 — Tree visualisation")
print("=" * 60)
print("Tree visualisation created.")
plt.figure(figsize=(20, 10))  # large canvas — trees get wide fast
plot_tree(model,
          feature_names=FEATURES,   # show real column names instead of "X[3]"
          class_names=CLASS_NAMES,  # show "DoS" instead of "3"
          filled=True,              # colour boxes by predicted class
          rounded=True,             # rounded corners — easier to read
          fontsize=10)
plt.title("Decision Tree: Network Traffic Classifier (max_depth=4)")
plt.tight_layout()
plt.show()

# a) Root splits on connection_rate: DoS has very high rate, others are lower
# b) Left subtree (low rate): separates benign, port_scan, exfil by bytes_sent and ports
```

---

## Step 7: TASK 4 (BONUS) — Trace a Sample Through the Tree

Pick the first test sample (X_test.iloc[0]). Print its feature values. Predict its class and the probabilities for all 4 classes.

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Trace a sample through the tree")
print("=" * 60)
# .iloc[[0]] (double brackets) keeps the result as a 1-row DataFrame, which sklearn expects
sample = X_test.iloc[[0]]
print("Sample features:")
print(sample.to_string())
pred_class = model.predict(sample)[0]        # single class label
pred_proba = model.predict_proba(sample)[0]  # vector of class probabilities
print(f"\nPredicted class: {CLASS_NAMES[pred_class]} ({pred_class})")
print("Class probabilities:")
for name, p in zip(CLASS_NAMES, pred_proba):
    print(f"  {name:10s}: {p:.3f}")
```

```text
Sample features:
      connection_rate  bytes_sent  bytes_received  unique_dest_ports  duration_seconds  failed_connections
1841        87.843704  911.315356       975.01206                  4          8.293614                   7

Predicted class: DoS (3)
Class probabilities:
  benign    : 0.028
  port_scan : 0.021
  exfil     : 0.018
  DoS       : 0.933
```

The probabilities are the shares of each class among the training rows in that leaf. This leaf is 93% DoS, not 100%, because of overlap and wrong labels.

---

## Your completed script

At this point your file contains all the working code. Compare it against the matching [solution_train_and_read_the_tree.py](solution_train_and_read_the_tree.py) file if anything looks different.

---

## Where next

- **Read the lecture:** [Exercise 2: Train and Read the Tree](lecture.md)
- **Solution script:** [solution_train_and_read_the_tree.py](solution_train_and_read_the_tree.py)
- **Next exercise:** [Feature Importance](../3_feature_importance/lecture.md)
- **Lesson index:** [Lesson 1.4: Decision Trees](../README.md)
