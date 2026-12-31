# Lab: Feature Importance

You rank the seven features, test whether the ranking can be trusted, and train a smaller forest on the best four. You need about 20 minutes and the file `pe_files.py` from the lab From Tree to Forest.

## Step 1: Print the ranking (Task 1)

Create `03_feature_importance.py` next to `pe_files.py`. The forest is the same one as in the lab Train a Random Forest. The importances are shares, so they must add up to 1.

```python
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from pe_files import FEATURES, X_train, X_test, y_train, y_test

forest = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
forest.fit(X_train, y_train)
imp = pd.Series(forest.feature_importances_, index=FEATURES)
imp = imp.sort_values(ascending=False)
print(imp.round(4).to_string())
print(f"Sum: {imp.sum():.3f}")
```

```text
code_section_size     0.2510
file_entropy          0.2014
virtual_size_ratio    0.1727
import_entropy        0.1216
num_imports           0.1087
has_packer_sig        0.0957
num_sections          0.0489
Sum: 1.000
```

Three features carry more than 60% of the total. This is one forest and one sample, though. The next step tests whether the order would survive other training files.

## Step 2: Train 20 trees and 20 forests (Task 2)

Each run draws a fresh bootstrap sample, and both models train on it. Do not change only the seed: the tree would see the same files each time and look steadier than it is.

```python
tree_imps, forest_imps = [], []
for seed in range(20):
    idx = np.random.choice(len(X_train), len(X_train), replace=True)
    X_boot, y_boot = X_train.iloc[idx], y_train.iloc[idx]
    t = DecisionTreeClassifier(random_state=seed).fit(X_boot, y_boot)
    tree_imps.append(t.feature_importances_)
    rf = RandomForestClassifier(n_estimators=100, random_state=seed, n_jobs=-1)
    forest_imps.append(rf.fit(X_boot, y_boot).feature_importances_)
```

This trains 2,020 trees in total, so give it some seconds.

## Step 3: Compare the spread

The standard deviation (std) says how far a value typically moves from run to run. Small is good.

```python
tree_std, forest_std = np.std(tree_imps, axis=0), np.std(forest_imps, axis=0)
print(f"{'Feature':<20}{'Tree std':>10}{'Forest std':>12}")
for name, a, b in zip(FEATURES, tree_std, forest_std):
    print(f"{name:<20}{a:>10.4f}{b:>12.4f}")
print(f"{'Mean':<20}{tree_std.mean():>10.4f}{forest_std.mean():>12.4f}")
```

```text
Feature               Tree std  Forest std
file_entropy            0.0233      0.0068
num_sections            0.0048      0.0018
num_imports             0.0086      0.0040
has_packer_sig          0.0092      0.0077
virtual_size_ratio      0.0279      0.0045
code_section_size       0.0111      0.0061
import_entropy          0.0111      0.0029
Mean                    0.0137      0.0048
```

The forest is steadier for every feature, on average 2.8 times. The tree moves most on `virtual_size_ratio` and `file_entropy`. The two carry similar information, so one tree picks one of them by chance.

## Step 4: Draw the chart with error bars (Task 3)

Never show importances without their spread. The thin lines tell the reader which ranks are safe. Where two lines overlap, as for `num_imports` and `has_packer_sig`, the order of the two can change with the next sample.

```python
mean = np.mean(forest_imps, axis=0)
order = np.argsort(mean)
names = [FEATURES[i] for i in order]
plt.figure(figsize=(10, 6))
plt.barh(names, mean[order], xerr=forest_std[order], capsize=3)
plt.xlabel('Mean importance (20 forests, line = std)')
plt.tight_layout()
plt.savefig('lesson2_2_feature_importance.png')
plt.show()
```

## Step 5: Keep only the best four (Task 4, bonus)

```python
top4 = imp.head(4).index.tolist()
small = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
small.fit(X_train[top4], y_train)
print("Top 4:", top4)
print(f"All 7 features: {forest.score(X_test, y_test):.3f}")
print(f"Top 4 features: {small.score(X_test[top4], y_test):.3f}")
```

```text
Top 4: ['code_section_size', 'file_entropy', 'virtual_size_ratio', 'import_entropy']
All 7 features: 0.844
Top 4 features: 0.836
```

The two scores differ by 0.007 before rounding. Four features keep almost all of the accuracy, and the other three still add a little. The solution file uses the same data and seeds, so its numbers match yours.
