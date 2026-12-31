# Lab: Tune the Forest

You find the smallest forest that is good enough, and then the best number of features per cut. You need about 20 minutes and the file `pe_files.py` from the lab From Tree to Forest.

## Step 1: Train eight forests (Task 1)

Create `04_tune_the_forest.py` next to `pe_files.py`. The loop trains the same forest in eight sizes and notes the accuracy and the training time of each.

```python
import time
import matplotlib.pyplot as plt
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from pe_files import X_train, X_test, y_train, y_test

counts = [1, 5, 10, 25, 50, 100, 200, 500]
accs, times = [], []
print(f"{'Trees':>6}{'Test':>8}{'Seconds':>9}")
for n in counts:
    start = time.time()
    rf = RandomForestClassifier(n_estimators=n, random_state=42, n_jobs=-1)
    rf.fit(X_train, y_train)
    times.append(time.time() - start)
    accs.append(rf.score(X_test, y_test))
    print(f"{n:>6}{accs[-1]:>8.3f}{times[-1]:>9.2f}")
```

```text
 Trees    Test  Seconds
     1   0.733     0.05
     5   0.792     0.07
    10   0.817     0.09
    25   0.838     0.17
    50   0.842     0.27
   100   0.844     0.51
   200   0.844     0.91
   500   0.845     2.22
```

Your times will differ. The accuracies will not. Use the same `n_jobs` for all runs, or the times cannot be compared.

## Step 2: Find the elbow (Task 2)

The rule: take the smallest forest that is less than 0.005 below the best score. Comparing with the best is safer than stopping at the first small step, because one flat step can be chance.

```python
best = max(accs)
elbow = next(i for i, a in enumerate(accs) if best - a < 0.005)
print(f"Recommended minimum: {counts[elbow]} trees ({accs[elbow]:.3f})")
print(f"Still to gain: {best - accs[elbow]:.4f}")
```

```text
Recommended minimum: 50 trees (0.842)
Still to gain: 0.0031
```

This choice used the test set. For the number of trees that does little harm, because more trees do not overfit. The next setting needs a fairer judge.

## Step 3: Compare max_features (Task 3)

`None` offers all seven features at every cut, which is plain bagging. The list is sorted by OOB score, so the test set does not choose the winner.

```python
results = []
for mf in [1, 2, 3, 4, 5, 'sqrt', 'log2', None]:
    rf = RandomForestClassifier(n_estimators=100, max_features=mf, oob_score=True,
                                random_state=42, n_jobs=-1)
    rf.fit(X_train, y_train)
    one = np.mean([t.score(X_test.values, y_test) for t in rf.estimators_])
    results.append((str(mf), one, rf.oob_score_, rf.score(X_test, y_test)))

results.sort(key=lambda r: r[2], reverse=True)
print(f"{'max_features':>12}{'One tree':>10}{'OOB':>8}{'Test':>8}")
for mf, one, oob, test in results:
    print(f"{mf:>12}{one:>10.3f}{oob:>8.3f}{test:>8.3f}")
```

```text
max_features  One tree     OOB    Test
           3     0.722   0.839   0.842
           4     0.724   0.838   0.842
           2     0.721   0.837   0.844
        sqrt     0.721   0.837   0.844
        log2     0.721   0.837   0.844
           5     0.723   0.837   0.841
        None     0.722   0.834   0.837
           1     0.708   0.834   0.846
```

`sqrt` and `log2` both mean 2 features here, so three rows are the same. By test accuracy, 1 feature would win. That is luck: 1,600 test files are too few to rank such close scores. The OOB score uses all 6,400 training files.

Now compare the first two number columns. With 1 feature, each tree alone is weak. With all 7, each tree is as good as the others, but the forest falls back, because its trees agree too often.

## Step 4: Plot both views (Task 4, bonus)

```python
fig, (left, right) = plt.subplots(1, 2, figsize=(14, 5))
left.plot(counts, accs, marker='o')
left.axvline(counts[elbow], linestyle='--')
left.set(xlabel='Number of trees', ylabel='Test accuracy')
right.scatter(times, accs)
for n, t, a in zip(counts, times, accs):
    right.annotate(f"n={n}", (t, a), textcoords='offset points', xytext=(8, 5))
right.set(xlabel='Training time (seconds)', ylabel='Test accuracy')
plt.tight_layout()
plt.savefig('lesson2_2_tune_forest.png')
plt.show()
```

In the right chart, look for the first dot at the top left: high accuracy for little time. The solution file uses the same data and seeds, so its accuracies match yours.
