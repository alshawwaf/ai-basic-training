# Lab: From Tree to Forest

You build the malware data, watch one tree memorise it, and then let ten trees vote. You need about 20 minutes. Write all scripts of this lesson into one folder.

## Step 1: Describe the files

Create `pe_files.py`. All four labs load their data from this file. The function makes one class of files with seven features. The `style` value moves entropy, virtual size and code size together, so these three partly repeat each other.

```python
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

def make_files(style, entropy, sections, imports, packer, ratio, code, imp_ent, label):
    n = len(style)
    normal = np.random.normal
    return pd.DataFrame({
        'file_entropy': (entropy + 0.75*style + normal(0, 0.25, n)).clip(3, 8),
        'num_sections': np.random.poisson(sections, n).clip(2, 15),
        'num_imports': normal(imports, 30, n).clip(0, 200).astype(int),
        'has_packer_sig': (np.random.rand(n) < packer).astype(int),
        'virtual_size_ratio': (ratio + 0.55*style + normal(0, 0.2, n)).clip(0.5, 8),
        'code_section_size': (code + 19000*style + normal(0, 6000, n))
                             .clip(500, 200000).astype(int),
        'import_entropy': normal(imp_ent, 0.8, n).clip(0.5, 6),
        'label': label
    })
```

## Step 2: Make 8,000 files and spoil 15% of the verdicts

Add this below the function. The wrong verdicts reach the training and the test files. So even a perfect detector would score only about 0.85.

```python
np.random.seed(42)
n = 8000
style = np.random.normal(0, 1, n)
benign = make_files(style[:n//2], 5.7, 4, 80, 0.05, 1.6, 50000, 4.2, label=0)
malware = make_files(style[n//2:], 6.7, 5, 55, 0.68, 2.3, 35000, 3.6, label=1)
df = pd.concat([benign, malware], ignore_index=True)

wrong = np.random.rand(n) < 0.15
df.loc[wrong, 'label'] = 1 - df.loc[wrong, 'label']
df = df.sample(frac=1, random_state=42)

FEATURES = ['file_entropy', 'num_sections', 'num_imports', 'has_packer_sig',
            'virtual_size_ratio', 'code_section_size', 'import_entropy']
X, y = df[FEATURES], df['label']
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)
```

Keep the order of the lines. Another order draws other random numbers, and your results will differ from the ones below.

## Step 3: Train one unlimited tree (Task 1)

Create `01_from_tree_to_forest.py` next to it.

```python
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from pe_files import X_train, X_test, y_train, y_test

tree = DecisionTreeClassifier(max_depth=None, random_state=42)
tree.fit(X_train, y_train)
train_acc, test_acc = tree.score(X_train, y_train), tree.score(X_test, y_test)
print(f"Training accuracy: {train_acc:.3f}")
print(f"Test accuracy:     {test_acc:.3f}")
print(f"Overfit gap:       {train_acc - test_acc:.3f}")
```

```text
Training accuracy: 1.000
Test accuracy:     0.729
Overfit gap:       0.271
```

The tree is wrong on more than one in four new files.

## Step 4: Let ten trees vote (Task 2)

Each tree gets its own bootstrap sample. `replace=True` matters: without it, every tree gets the same files and the vote gains almost nothing.

```python
n_train = len(X_train)
votes = np.zeros(len(X_test))
for i in range(10):
    idx = np.random.choice(n_train, n_train, replace=True)
    t = DecisionTreeClassifier(random_state=i)
    t.fit(X_train.iloc[idx], y_train.iloc[idx])
    votes += t.predict(X_test)

verdict = (votes > 5).astype(int)
bagging_acc = np.mean(verdict == y_test)
print(f"Ten trees that vote: {bagging_acc:.3f}")
print(f"Gain from bagging:   {bagging_acc - test_acc:+.3f}")
```

```text
Ten trees that vote: 0.817
Gain from bagging:   +0.088
```

Each tree memorised other mistakes, so the vote cancels many of them.

## Step 5: Measure how steady each model is (Task 3)

Every round draws a fresh sample, and the tree and the forest both train on it. This takes some seconds.

```python
tree_accs, forest_accs = [], []
for seed in range(20):
    idx = np.random.choice(n_train, n_train, replace=True)
    X_boot, y_boot = X_train.iloc[idx], y_train.iloc[idx]
    t = DecisionTreeClassifier(random_state=seed).fit(X_boot, y_boot)
    tree_accs.append(t.score(X_test, y_test))
    rf = RandomForestClassifier(n_estimators=100, random_state=seed, n_jobs=-1)
    forest_accs.append(rf.fit(X_boot, y_boot).score(X_test, y_test))

for name, a in [("20 single trees", tree_accs), ("20 forests", forest_accs)]:
    print(f"{name:16s} mean={np.mean(a):.3f}, std={np.std(a):.3f}")
```

```text
20 single trees  mean=0.723, std=0.012
20 forests       mean=0.841, std=0.003
```

The forests score higher and move about four times less.

## Step 6: Get a test score for free (Task 4, bonus)

With `oob_score=True`, each file is judged by the trees that never saw it. Compare this score with the test accuracy, never with the training accuracy.

```python
rf = RandomForestClassifier(n_estimators=200, oob_score=True,
                            random_state=42, n_jobs=-1).fit(X_train, y_train)
print(f"OOB score:  {rf.oob_score_:.3f}")
print(f"Test score: {rf.score(X_test, y_test):.3f}")
```

```text
OOB score:  0.840
Test score: 0.844
```

The solution file uses the same data, models and seeds, so its accuracies match yours. It also prints how much wider the single trees spread: 4.4 times.
