# Lab: Bias and Variance

You train three trees, one too simple, one balanced, one too complex, and look at their mistakes from three sides. Add each block to the same file and run the file after each step.

## Step 1: Create the data

Create a file `02_bias_variance.py` with the imports:

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split, learning_curve
from sklearn.metrics import classification_report
from sklearn.decomposition import PCA
```

The connections are synthetic. Benign traffic and attacks overlap, so no single feature separates them:

```python
np.random.seed(42)
n_per = 1000
benign = pd.DataFrame({
    'connection_rate': np.random.normal(20, 8, n_per).clip(1, 60),
    'bytes_sent': np.random.normal(8000, 3000, n_per).clip(100, 30000),
    'bytes_received': np.random.normal(8000, 2500, n_per).clip(100, 20000),
    'unique_dest_ports': np.random.poisson(4, n_per).clip(1, 20),
    'duration_seconds': np.random.normal(30, 10, n_per).clip(1, 120),
    'failed_connections': np.random.poisson(1, n_per),
    'label': 0})
attack = pd.DataFrame({
    'connection_rate': np.random.normal(35, 12, n_per).clip(1, 120),
    'bytes_sent': np.random.normal(14000, 5000, n_per).clip(100, 60000),
    'bytes_received': np.random.normal(5000, 2500, n_per).clip(0, 20000),
    'unique_dest_ports': np.random.normal(10, 4, n_per).clip(1, 40).astype(int),
    'duration_seconds': np.random.normal(18, 10, n_per).clip(0.1, 120),
    'failed_connections': np.random.poisson(2.5, n_per),
    'label': 1})
```

The next block mixes the rows, flips about 10% of the labels and makes the three-way split you know.

```python
df = pd.concat([benign, attack], ignore_index=True)
df = df.sample(frac=1, random_state=42)
flip = np.random.rand(len(df)) < 0.10
df.loc[flip, 'label'] = 1 - df.loc[flip, 'label']

FEATURES = ['connection_rate', 'bytes_sent', 'bytes_received',
            'unique_dest_ports', 'duration_seconds', 'failed_connections']
X = df[FEATURES]
y = df['label']

X_temp, X_test, y_temp, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)
X_train, X_val, y_train, y_val = train_test_split(
    X_temp, y_temp, test_size=0.25, random_state=42, stratify=y_temp)
```

## Step 2: Train the three trees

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

Before you read on, guess which two trees share the same validation score:

```text
Depth     Regime |   Train |     Val |    Gap
--------------------------------------------------
    1   UNDERFIT |   0.767 |   0.787 | -0.020
    5   GOOD FIT |   0.882 |   0.863 |  0.019
   50    OVERFIT |   1.000 |   0.787 |  0.213
```

## Step 3: Look at the mistakes

```python
print("\n" + "=" * 60)
print("TASK 2 — Classification reports")
print("=" * 60)

for depth, label in configs:
    y_pred = models[depth].predict(X_val)
    print(f"\n--- depth={depth} ({label}) ---")
    print(classification_report(y_val, y_pred,
                                target_names=['benign', 'attack']))
```

Read the recall column. For attacks it is 0.68, 0.85 and 0.81. For benign traffic it is 0.90, 0.88 and 0.77, so the overfit tree raises the most false alarms: 47 on 200 benign connections. The depth-1 tree misses 64 of 200 attacks. Both have an accuracy of 0.79, which hides this difference.

## Step 4: Draw the borders

A map needs two axes, so PCA squeezes the six features into two values. The data is not scaled here. The two byte columns have the largest numbers and dominate the map.

```python
print("\n" + "=" * 60)
print("TASK 3 — Decision boundaries in PCA space")
print("=" * 60)

pca = PCA(n_components=2, random_state=42)
X_train_2d = pca.fit_transform(X_train)
X_val_2d   = pca.transform(X_val)
X_2d       = np.vstack([X_train_2d, X_val_2d])   # sets the size of the map
xx, yy = np.meshgrid(np.linspace(X_2d[:, 0].min(), X_2d[:, 0].max(), 400),
                     np.linspace(X_2d[:, 1].min(), X_2d[:, 1].max(), 400))
```

Now train a new tree on the two values and colour the map with its verdicts:

```python
fig, axes = plt.subplots(1, 3, figsize=(15, 5))
for ax, (depth, label) in zip(axes, configs):
    m2 = DecisionTreeClassifier(max_depth=depth, random_state=42)
    m2.fit(X_train_2d, y_train)
    Z = m2.predict(np.c_[xx.ravel(), yy.ravel()]).reshape(xx.shape)
    ax.contourf(xx, yy, Z, alpha=0.3, cmap='RdBu_r')
    ax.scatter(X_val_2d[:, 0], X_val_2d[:, 1], c=y_val, alpha=0.6,
               s=8, cmap='RdBu_r')
    acc = m2.score(X_val_2d, y_val)
    ax.set_title(f'depth={depth} ({label})\nVal acc={acc:.3f}')
    ax.locator_params(axis='x', nbins=5)
    ax.set_xlabel('PC1')
axes[0].set_ylabel('PC2')
plt.suptitle('Decision Boundaries: Underfit / Good / Overfit '
             '(blue = benign, red = attack)')
plt.tight_layout()
plt.savefig('lesson2_4_ex2_boundaries.png')
plt.show()
print("Decision boundary plot saved.")
```

The scores are 0.720, 0.733 and 0.667. They are lower than in step 2 because these trees see two values instead of six. In the right-hand map, look for small boxes that hold one or two points. Each of them is a memorised row, and many of those rows carry a wrong label.

## Step 5: Bonus, learning curves

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Learning curves")
print("=" * 60)

fig, axes = plt.subplots(1, 3, figsize=(15, 5), sharey=True)
for ax, (depth, label) in zip(axes, configs):
    m = DecisionTreeClassifier(max_depth=depth, random_state=42)
    sizes, tr_scores, val_scores = learning_curve(
        m, X_train, y_train, cv=5,
        train_sizes=np.linspace(0.1, 1.0, 10), scoring='accuracy')
    mean, std = tr_scores.mean(1), tr_scores.std(1)
    ax.plot(sizes, mean, 'b-', label='Train')
    ax.plot(sizes, val_scores.mean(1), 'r--', label='Val')
    ax.fill_between(sizes, mean - std, mean + std, alpha=0.1, color='b')
    ax.set_title(f'depth={depth} ({label})')
    ax.set_xlabel('Training set size')
    ax.legend(fontsize=8)
axes[0].set_ylabel('Accuracy')
plt.suptitle('Learning Curves')
plt.tight_layout()
plt.savefig('lesson2_4_ex2_learning_curves.png')
plt.show()
print("Learning curves plot saved.")
```

At depth 1 the two lines meet near 0.77. At depth 50 they stay about 0.25 apart. So more rows of the same kind would not help the simple tree at all, and the complex one only a little.

## Check your work

Compare your script with the solution. It computes the same numbers and charts, and it prints two extra lines that explain the lower scores of the map.
