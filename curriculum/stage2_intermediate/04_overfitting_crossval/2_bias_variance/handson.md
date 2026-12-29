# Lab -- Exercise 2: Bias-Variance Tradeoff

> Follow each step in order. Write the code into your script file as you go. By the final step you will have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `02_bias_variance.py` in this folder.

---

## Step 2: Add the imports

Add these imports to the top of your file:

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split, learning_curve
from sklearn.metrics import classification_report
from sklearn.decomposition import PCA
```

---

## Step 3: Set up the dataset

This code creates the data for this exercise. The benign and attack traffic overlap, and about 10% of the labels are flipped to act as labelling mistakes. A model can only score above roughly 0.90 on this data by memorising those mistakes. Add the code after the imports:

```python
np.random.seed(42)
n_per = 1000
benign = pd.DataFrame({'connection_rate': np.random.normal(20, 8, n_per).clip(1, 60),
    'bytes_sent': np.random.normal(8000, 3000, n_per).clip(100, 30000),
    'bytes_received': np.random.normal(8000, 2500, n_per).clip(100, 20000),
    'unique_dest_ports': np.random.poisson(4, n_per).clip(1, 20),
    'duration_seconds': np.random.normal(30, 10, n_per).clip(1, 120),
    'failed_connections': np.random.poisson(1, n_per), 'label':0})
attack = pd.DataFrame({'connection_rate': np.random.normal(35, 12, n_per).clip(1, 120),
    'bytes_sent': np.random.normal(14000, 5000, n_per).clip(100, 60000),
    'bytes_received': np.random.normal(5000, 2500, n_per).clip(0, 20000),
    'unique_dest_ports': np.random.normal(10, 4, n_per).clip(1, 40).astype(int),
    'duration_seconds': np.random.normal(18, 10, n_per).clip(0.1, 120),
    'failed_connections': np.random.poisson(2.5, n_per), 'label':1})
df = pd.concat([benign, attack], ignore_index=True).sample(frac=1, random_state=42)
# About 10% of the labels are wrong, as in real alert data
flip = np.random.rand(len(df)) < 0.10
df.loc[flip, 'label'] = 1 - df.loc[flip, 'label']
FEATURES = ['connection_rate', 'bytes_sent', 'bytes_received',
            'unique_dest_ports', 'duration_seconds', 'failed_connections']
X = df[FEATURES]; y = df['label']
X_temp, X_test, y_temp, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
X_train, X_val, y_train, y_val = train_test_split(X_temp, y_temp, test_size=0.25, random_state=42, stratify=y_temp)
```

---

## Step 4: Train Three Models: Underfit, Good Fit, Overfit

Train three trees: depth 1 (underfit), depth 5 (good fit) and depth 50 (overfit). Print a table with three rows and the columns depth, regime, training accuracy, validation accuracy and gap.

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — Three regimes: underfit vs good vs overfit")
print("=" * 60)
configs = [(1, "UNDERFIT"), (5, "GOOD FIT"), (50, "OVERFIT")]
models = {}
print(f"{'Depth':>5} {'Regime':>10} | {'Train':>7} | {'Val':>7} | {'Gap':>6}")
print("-" * 50)
for depth, label in configs:
    m = DecisionTreeClassifier(max_depth=depth, random_state=42)
    m.fit(X_train, y_train)
    tr = m.score(X_train, y_train)
    va = m.score(X_val, y_val)
    models[depth] = m
    print(f"{depth:>5} {label:>10} | {tr:>7.3f} | {va:>7.3f} | {tr - va:>6.3f}")
```

Run your file. You should see:

```text
Depth     Regime |   Train |     Val |    Gap
--------------------------------------------------
    1   UNDERFIT |   0.767 |   0.787 | -0.020
    5   GOOD FIT |   0.882 |   0.863 |  0.019
   50    OVERFIT |   1.000 |   0.787 |  0.213
```

---

## Step 5: Classification Reports for All Three

Print classification_report on val set for all three models. Comment on how recall for attack class changes across regimes.

```python
print("\n" + "=" * 60)
print("TASK 2 — Classification reports")
print("=" * 60)
for depth, label in configs:
    y_pred = models[depth].predict(X_val)
    print(f"\n--- depth={depth} ({label}) ---")
    print(classification_report(y_val, y_pred, target_names=['benign', 'attack']))
```

```text
--- depth=1 (UNDERFIT) ---
              precision    recall  f1-score   support

      benign       0.74      0.90      0.81       200
      attack       0.87      0.68      0.76       200
...
--- depth=5 (GOOD FIT) ---
              precision    recall  f1-score   support

      benign       0.85      0.88      0.86       200
      attack       0.87      0.85      0.86       200
...
--- depth=50 (OVERFIT) ---
              precision    recall  f1-score   support

      benign       0.80      0.77      0.78       200
      attack       0.78      0.81      0.79       200
...
```

Attack recall is 0.68 for the underfit tree, 0.85 for the good fit and 0.81 for the overfit tree. The overfit tree also raises more false alarms: benign recall drops from 0.88 to 0.77.

---

## Step 6: Visualise Decision Boundaries in PCA Space

Reduce X to 2D PCA. Create a 1×3 subplot showing decision regions for depth=1, 5, 50. (Use meshgrid + contourf on 2D PCA space)

The data is not scaled here, so the two axes follow almost only the byte columns, whose numbers are the largest. Scale first when you want PCA to weigh every feature.

```python
print("\n" + "=" * 60)
print("TASK 3 — Decision boundaries in PCA space")
print("=" * 60)
print("Decision boundary plot created.")
pca = PCA(n_components=2, random_state=42)
X_train_2d = pca.fit_transform(X_train)
X_val_2d   = pca.transform(X_val)
X_2d       = np.vstack([X_train_2d, X_val_2d])   # sets the size of the map

fig, axes = plt.subplots(1, 3, figsize=(15, 5))
for ax, (depth, label) in zip(axes, configs):
    m2 = DecisionTreeClassifier(max_depth=depth, random_state=42)
    m2.fit(X_train_2d, y_train)
    # meshgrid for contour
    xx, yy = np.meshgrid(np.linspace(X_2d[:,0].min(), X_2d[:,0].max(), 400),
                         np.linspace(X_2d[:,1].min(), X_2d[:,1].max(), 400))
    Z = m2.predict(np.c_[xx.ravel(), yy.ravel()]).reshape(xx.shape)
    ax.contourf(xx, yy, Z, alpha=0.3, cmap='RdBu_r')
    ax.scatter(X_val_2d[:,0], X_val_2d[:,1], c=y_val, alpha=0.6, s=8, cmap='RdBu_r')
    acc = m2.score(X_val_2d, y_val)
    ax.set_title(f'depth={depth} ({label})\nVal acc={acc:.3f}')
    ax.locator_params(axis='x', nbins=5)
    ax.set_xlabel('PC1')
axes[0].set_ylabel('PC2')
plt.suptitle('Decision Boundaries: Underfit / Good / Overfit (blue = benign, red = attack)')
plt.tight_layout()
plt.show()
```

The background is what the tree predicts, and the points are the validation connections. These trees see only the two PCA values, so they score lower than the trees in Step 4: 0.720, 0.733 and 0.667. The depth-1 tree draws one straight line. The depth-50 tree draws many small boxes around single training points, and that is overfitting.

---

## Step 7: TASK 4 (BONUS) — Learning Curves

Use learning_curve() to plot train vs val score as training size increases. Compare depth=1 vs depth=5 vs depth=50.

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Learning curves")
print("=" * 60)
print("\n--- Exercise 2 complete. Move to 03_kfold_crossval.py ---")
fig, axes = plt.subplots(1, 3, figsize=(15, 5), sharey=True)
for ax, (depth, label) in zip(axes, configs):
    m = DecisionTreeClassifier(max_depth=depth, random_state=42)
    sizes, tr_scores, val_scores = learning_curve(
        m, X_train, y_train, cv=5,
        train_sizes=np.linspace(0.1, 1.0, 10), scoring='accuracy')
    ax.plot(sizes, tr_scores.mean(1), 'b-', label='Train')
    ax.plot(sizes, val_scores.mean(1), 'r--', label='Val')
    ax.fill_between(sizes, tr_scores.mean(1)-tr_scores.std(1),
                    tr_scores.mean(1)+tr_scores.std(1), alpha=0.1, color='b')
    ax.set_title(f'depth={depth} ({label})')
    ax.legend(fontsize=8)
plt.suptitle('Learning Curves')
plt.tight_layout()
plt.show()
```

---

## Your completed script

At this point your file contains all the working code. Compare it against the matching solution file ([solution_bias_variance.py](solution_bias_variance.py)) if anything looks different. The solution uses the same data and prints the same numbers. A few message lines are worded differently, and it also saves its plots as PNG files in the folder you run it from.

The sample outputs printed in this lab come from a real run of the lab code. The underfit and overfit trees both reach only 0.787 on validation, for opposite reasons. The depth-1 tree is also weak on its own training data (0.767), while the depth-50 tree is perfect there (1.000). The depth-5 tree is the best of the three at 0.863.

---

## Where next

- **Read the lecture:** [Exercise 2: Bias-Variance Tradeoff](lecture.md)
- **Solution script:** [solution_bias_variance.py](solution_bias_variance.py)
- **Next exercise:** [K-Fold Cross-Validation](../3_kfold_crossval/lecture.md)
- **Lesson index:** [Lesson 2.4: Cross-Validation & Overfitting](../README.md)
