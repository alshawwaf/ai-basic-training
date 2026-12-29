# Lab — Exercise 3: Feature Importance

> Follow each step in order. Write the code into your script file as you go. By the final step you will have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `03_feature_importance.py` in this folder.

---

## Step 2: Add the imports

Add these imports to the top of your file:

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
```

---

## Step 3: Generate the dataset and train the baseline forest

Add this block. It generates the same PE file dataset as in lab 1, splits it, and trains a baseline random forest that later tasks build on.

```python
np.random.seed(42)
n = 8000
# Shared "build style" of each file: it moves entropy, virtual size and code size together
style = np.random.normal(0, 1, n)
s_ben, s_mal = style[:n//2], style[n//2:]
benign = pd.DataFrame({
    'file_entropy': (5.7 + 0.75*s_ben + np.random.normal(0, 0.25, n//2)).clip(3, 8),
    'num_sections': np.random.poisson(4, n//2).clip(2, 15),
    'num_imports': np.random.normal(80, 30, n//2).clip(0, 200).astype(int),
    'has_packer_sig': (np.random.rand(n//2) < 0.05).astype(int),
    'virtual_size_ratio': (1.6 + 0.55*s_ben + np.random.normal(0, 0.2, n//2)).clip(0.5, 8),
    'code_section_size': (50000 + 19000*s_ben + np.random.normal(0, 6000, n//2)).clip(500, 200000).astype(int),
    'import_entropy': np.random.normal(4.2, 0.8, n//2).clip(0.5, 6),
    'label': 0
})
malware = pd.DataFrame({
    'file_entropy': (6.7 + 0.75*s_mal + np.random.normal(0, 0.25, n//2)).clip(3, 8),
    'num_sections': np.random.poisson(5, n//2).clip(2, 15),
    'num_imports': np.random.normal(55, 30, n//2).clip(0, 200).astype(int),
    'has_packer_sig': (np.random.rand(n//2) < 0.68).astype(int),
    'virtual_size_ratio': (2.3 + 0.55*s_mal + np.random.normal(0, 0.2, n//2)).clip(0.5, 8),
    'code_section_size': (35000 + 19000*s_mal + np.random.normal(0, 6000, n//2)).clip(500, 200000).astype(int),
    'import_entropy': np.random.normal(3.6, 0.8, n//2).clip(0.5, 6),
    'label': 1
})
df = pd.concat([benign, malware], ignore_index=True)
# Label noise: about 15% of the files carry the wrong verdict, as can happen in real feeds
wrong = np.random.rand(n) < 0.15
df.loc[wrong, 'label'] = 1 - df.loc[wrong, 'label']
df = df.sample(frac=1, random_state=42)
FEATURES = ['file_entropy', 'num_sections', 'num_imports', 'has_packer_sig',
            'virtual_size_ratio', 'code_section_size', 'import_entropy']
X = df[FEATURES]
y = df['label']
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
rf = RandomForestClassifier(n_estimators=100, oob_score=True, random_state=42, n_jobs=-1)
rf.fit(X_train, y_train)
```

---

## Step 4: Task 1: Print sorted feature importances

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — Random forest feature importances")
print("=" * 60)

imp_df = pd.DataFrame({'feature': FEATURES, 'importance': rf.feature_importances_})
imp_df = imp_df.sort_values('importance', ascending=False)
print(imp_df.to_string(index=False))
print(f"\nSum: {rf.feature_importances_.sum():.3f} "
      f"{'checkmark' if abs(rf.feature_importances_.sum()-1)<0.001 else 'error'}")
```

Run your file. You should see:

```text
TASK 1 — Random forest feature importances

           feature  importance
 code_section_size    0.251036
      file_entropy    0.201403
virtual_size_ratio    0.172685
    import_entropy    0.121638
       num_imports    0.108656
    has_packer_sig    0.095689
      num_sections    0.048892

Sum: 1.000 checkmark
```

---

## Step 5: Task 2: Stability comparison (20 runs each)

Each run draws a fresh bootstrap sample of the training rows, as if you had collected the files again. The tree and the forest train on the same sample, so the comparison is fair. This step trains 20 trees and 20 forests, so give it some seconds.

```python
print("\n" + "=" * 60)
print("TASK 2 — Importance stability (20 runs each)")
print("=" * 60)

tree_imps, forest_imps = [], []
for seed in range(20):
    # Fresh training sample for each run; the tree and the forest get the same one
    idx = np.random.choice(len(X_train), len(X_train), replace=True)
    X_boot, y_boot = X_train.iloc[idx], y_train.iloc[idx]
    t = DecisionTreeClassifier(max_depth=None, random_state=seed)
    t.fit(X_boot, y_boot)
    tree_imps.append(t.feature_importances_)
    rf_i = RandomForestClassifier(n_estimators=100, random_state=seed, n_jobs=-1)
    rf_i.fit(X_boot, y_boot)
    forest_imps.append(rf_i.feature_importances_)
tree_stds = np.std(tree_imps, axis=0)
forest_stds = np.std(forest_imps, axis=0)
print(f"{'Feature':22s} {'Tree Std':>10} {'Forest Std':>12}")
print("-" * 48)
for feat, ts, fs in zip(FEATURES, tree_stds, forest_stds):
    print(f"{feat:22s} {ts:>10.4f} {fs:>12.4f}")
print(f"{'Mean of all features':22s} {tree_stds.mean():>10.4f} {forest_stds.mean():>12.4f}")
```

Run your file. The forest std is smaller for every feature, and on average about three times smaller:

```text
TASK 2 — Importance stability (20 runs each)

Feature                  Tree Std   Forest Std
------------------------------------------------
file_entropy               0.0233       0.0068
num_sections               0.0048       0.0018
num_imports                0.0086       0.0040
has_packer_sig             0.0092       0.0077
virtual_size_ratio         0.0279       0.0045
code_section_size          0.0111       0.0061
import_entropy             0.0111       0.0029
Mean of all features       0.0137       0.0048
```

The single tree is least stable on `virtual_size_ratio` and `file_entropy`. The two carry similar information, so one tree leans on one or the other by chance. A forest averages 100 such choices. `has_packer_sig` gains little: it is one yes/no question, so a single tree already uses it in much the same way every time.

---

## Step 6: Task 3: Bar chart with error bars

```python
print("\n" + "=" * 60)
print("TASK 3 — Feature importance bar chart with error bars")
print("=" * 60)

mean_imps = np.mean(forest_imps, axis=0)
std_imps = np.std(forest_imps, axis=0)
order = np.argsort(mean_imps)
fig, ax = plt.subplots(figsize=(8, 5))
ax.barh([FEATURES[i] for i in order], mean_imps[order],
        xerr=std_imps[order], capsize=4, color='steelblue', alpha=0.8)
ax.set_xlabel('Feature Importance (mean +/- std over 20 runs)')
ax.set_title('Random Forest Feature Importance — PE Malware Classifier')
plt.tight_layout()
plt.show()

print("Bar chart created.")
```

---

## Step 7: Task 4 (BONUS) — Top-4 feature selection

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Top-4 feature selection")
print("=" * 60)

top4 = imp_df.nlargest(4, 'importance')['feature'].tolist()
print(f"Top-4 features: {top4}")
rf_top4 = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
rf_top4.fit(X_train[top4], y_train)
acc_full = rf.score(X_test, y_test)
acc_top4 = rf_top4.score(X_test[top4], y_test)
print(f"Full model (7 features): {acc_full:.3f}")
print(f"Top-4 model (4 features): {acc_top4:.3f}")
print(f"Accuracy drop: {acc_full - acc_top4:.3f}")

print("\n--- Exercise 3 complete. Move to 04_tune_the_forest.py ---")
```

```text
TASK 4 (BONUS) — Top-4 feature selection

Top-4 features: ['code_section_size', 'file_entropy', 'virtual_size_ratio', 'import_entropy']
Full model (7 features): 0.844
Top-4 model (4 features): 0.836
Accuracy drop: 0.007
```

Four features keep almost all of the accuracy. The other three still add a little.

---

## Your completed script

At this point your file contains all the working code. Compare it with the solution file [solution_feature_importance.py](solution_feature_importance.py) to check your approach and your numbers.

The solution uses the same data block, the same models and the same seeds as this lab, so its importances, its stds and its accuracies match yours. It also prints how many times more stable the forest is (2.8x). It also saves the bar chart as `lesson2_2_feature_importance.png` in the folder you run it from.

The sample outputs printed in this lab come from a real run of the lab code. It puts `code_section_size` (0.251), `file_entropy` (0.201), `virtual_size_ratio` (0.173) and `import_entropy` (0.122) on top.

---

## Where next

- **Read the lecture:** [Exercise 3: Feature Importance](lecture.md)
- **Solution script:** [solution_feature_importance.py](solution_feature_importance.py)
- **Next exercise:** [Tune the Forest](../4_tune_the_forest/lecture.md)
- **Lesson index:** [Lesson 2.2: Random Forests](../README.md)
