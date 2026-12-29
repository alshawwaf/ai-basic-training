# Lab — Exercise 1: From Tree to Forest

> Follow each step in order. Write the code into your script file as you go. By the final step you will have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `01_from_tree_to_forest.py` in this folder.

---

## Step 2: Add the imports

Add these imports to the top of your file:

```python
import numpy as np
import pandas as pd
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
```

---

## Step 3: Generate the PE file malware dataset

Add this data-generation block. The block creates 8,000 PE files, half benign and half malware, and it is built to be hard:

- The two classes overlap on every feature.
- `file_entropy`, `virtual_size_ratio` and `code_section_size` partly repeat each other, because one shared "build style" moves all three.
- About 15% of the labels are wrong, in the training rows and in the test rows. Even a perfect classifier would score only about 0.85 here.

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
```

---

## Step 4: Task 1: Single unlimited decision tree

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — Single unlimited decision tree")
print("=" * 60)

single_tree = DecisionTreeClassifier(max_depth=None, random_state=42)
single_tree.fit(X_train, y_train)
train_acc = single_tree.score(X_train, y_train)
test_acc = single_tree.score(X_test, y_test)
print(f"Training accuracy: {train_acc:.3f}")
print(f"Test accuracy:     {test_acc:.3f}")
print(f"Overfit gap: {train_acc - test_acc:.3f}")
```

Run your file. You should see:

```text
TASK 1 — Single unlimited decision tree

Training accuracy: 1.000
Test accuracy:     0.729
Overfit gap: 0.271
```

The tree is perfect on the files it has seen and wrong on more than one in four new files. That gap is the overfitting: with no depth limit the tree memorised the overlap and the wrong labels.

---

## Step 5: Task 2: Manual bagging with 10 trees

```python
print("\n" + "=" * 60)
print("TASK 2 — Manual bagging (10 trees, bootstrap sampling)")
print("=" * 60)

n_trees = 10
all_preds = []
n_train = len(X_train)
for i in range(n_trees):
    idx = np.random.choice(n_train, n_train, replace=True)  # bootstrap
    X_boot = X_train.iloc[idx]
    y_boot = y_train.iloc[idx]
    t = DecisionTreeClassifier(max_depth=None, random_state=i)
    t.fit(X_boot, y_boot)
    all_preds.append(t.predict(X_test))

# Majority vote
stacked = np.array(all_preds)  # shape (10, n_test)
y_pred_ensemble = np.array([np.bincount(stacked[:, j]).argmax()
                             for j in range(stacked.shape[1])])
ensemble_acc = np.mean(y_pred_ensemble == y_test.values)
print(f"Single tree test accuracy:    {test_acc:.3f}")
print(f"Manual ensemble (10 trees): {ensemble_acc:.3f}")
```

```text
TASK 2 — Manual bagging (10 trees, bootstrap sampling)

Single tree test accuracy:    0.729
Manual ensemble (10 trees): 0.817
```

Ten overfitted trees that vote beat one overfitted tree by almost 9 points. Each tree memorised different mistakes, so the vote cancels many of them.

---

## Step 6: Task 3: Variance comparison (20 trees vs 20 forests)

Each run draws a fresh bootstrap sample, as if you had collected the training files again. The tree and the forest get the same sample, so the comparison is fair. This step trains 20 trees and 20 forests, so give it some seconds.

```python
print("\n" + "=" * 60)
print("TASK 3 — Single tree vs forest: variance comparison")
print("=" * 60)

tree_accs, forest_accs = [], []
for seed in range(20):
    idx = np.random.choice(n_train, n_train, replace=True)  # fresh training sample
    X_boot, y_boot = X_train.iloc[idx], y_train.iloc[idx]
    t = DecisionTreeClassifier(max_depth=None, random_state=seed)
    t.fit(X_boot, y_boot)
    tree_accs.append(t.score(X_test, y_test))
    rf = RandomForestClassifier(n_estimators=100, random_state=seed, n_jobs=-1)
    rf.fit(X_boot, y_boot)
    forest_accs.append(rf.score(X_test, y_test))
print(f"20 single trees: mean={np.mean(tree_accs):.3f}, std={np.std(tree_accs):.3f}")
print(f"20 random forests: mean={np.mean(forest_accs):.3f}, std={np.std(forest_accs):.3f}")
```

```text
TASK 3 — Single tree vs forest: variance comparison

20 single trees: mean=0.723, std=0.012
20 random forests: mean=0.841, std=0.003
```

The forests are better on average, and their accuracy moves about four times less when the training data changes.

---

## Step 7: Task 4 (BONUS) — OOB score

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — OOB score as free validation estimate")
print("=" * 60)

rf_oob = RandomForestClassifier(n_estimators=200, oob_score=True,
                                 random_state=42, n_jobs=-1)
rf_oob.fit(X_train, y_train)
oob = rf_oob.oob_score_
test = rf_oob.score(X_test, y_test)
print(f"OOB score: {oob:.3f}")
print(f"Test score: {test:.3f}")
print(f"Difference: {abs(oob - test):.3f} <- small = OOB is reliable")

print("\n--- Exercise 1 complete. Move to 02_train_random_forest.py ---")
```

```text
TASK 4 (BONUS) — OOB score as free validation estimate

OOB score: 0.840
Test score: 0.844
Difference: 0.005 <- small = OOB is reliable
```

---

## Your completed script

At this point your file contains all the working code. Compare it with the solution file [solution_from_tree_to_forest.py](solution_from_tree_to_forest.py) to check your approach and your numbers.

The solution uses the same data block, the same models and the same seeds as this lab, so its accuracies match yours. It also prints the gain from bagging (+0.088) and how much wider the single trees spread than the forests (4.4x), and it shows the OOB task with four decimals.

The sample outputs printed in this lab come from a real run of the lab code. The single tree scores 0.729, the ten-tree ensemble 0.817, and the 200-tree forest 0.844 with an OOB score of 0.840.

---

## Where next

- **Read the lecture:** [Exercise 1: From Tree to Forest](lecture.md)
- **Solution script:** [solution_from_tree_to_forest.py](solution_from_tree_to_forest.py)
- **Next exercise:** [Train a Random Forest](../2_train_random_forest/lecture.md)
- **Lesson index:** [Lesson 2.2: Random Forests](../README.md)
