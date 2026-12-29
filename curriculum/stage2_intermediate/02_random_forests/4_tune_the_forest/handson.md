# Lab -- Exercise 4: Tune the Forest

> Follow each step in order. Write the code into your script file as you go. By the final step you will have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `04_tune_the_forest.py` in this folder.

---

## Step 2: Add the imports

Add these imports to the top of your file:

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import time
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
```

---

## Step 3: Set up the dataset

This code creates the data for this exercise, the same as in lab 1. Add it after the imports:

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

## Step 4: n_estimators Learning Curve

For n_estimators in [1, 5, 10, 25, 50, 100, 200, 500]: - Train a RandomForestClassifier (random_state=42, n_jobs=-1) - Record test accuracy and training time

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — n_estimators learning curve")
print("=" * 60)
n_list = [1, 5, 10, 25, 50, 100, 200, 500]
accs, times = [], []
print(f"{'n_estimators':>13} | {'Test Acc':>9} | {'Time (s)':>9}")
print("-" * 38)
for n_est in n_list:
    t0 = time.time()
    rf = RandomForestClassifier(n_estimators=n_est, random_state=42, n_jobs=-1)
    rf.fit(X_train, y_train)
    elapsed = time.time() - t0
    acc = rf.score(X_test, y_test)
    accs.append(acc)
    times.append(elapsed)
    print(f"{n_est:>13} | {acc:>9.3f} | {elapsed:>9.2f}")
```

Run your file. You should see:

```text
 n_estimators |  Test Acc |  Time (s)
--------------------------------------
            1 |     0.733 |      0.05
            5 |     0.792 |      0.07
           10 |     0.817 |      0.09
           25 |     0.838 |      0.17
           50 |     0.842 |      0.27
          100 |     0.844 |      0.51
          200 |     0.844 |      0.91
          500 |     0.845 |      2.22
```

Your times will differ with your machine and its load. The accuracies will not.

---

## Step 5: Find the Elbow

From the results in Task 1, identify the smallest n_estimators whose accuracy is less than 0.005 (0.5%) below the best one. Print this as the "recommended minimum". Comparing with the best score is safer than stopping at the first small step, because one flat step can be chance.

```python
print("\n" + "=" * 60)
print("TASK 2 — Find the elbow of the learning curve")
print("=" * 60)
best = max(accs)
for n_est, acc in zip(n_list, accs):
    if best - acc < 0.005:
        print(f"Elbow at n_estimators={n_est}: {acc:.3f} is within 0.5% of the best ({best:.3f})")
        print(f"Recommended minimum n_estimators: {n_est}")
        break

plt.figure(figsize=(9, 5))
plt.plot(n_list, accs, 'b-o', markersize=5)
plt.xlabel('n_estimators')
plt.ylabel('Test Accuracy')
plt.title('Random Forest Learning Curve (n_estimators)')
plt.grid(True, alpha=0.3)
plt.xscale('log')
plt.show()
```

```text
Elbow at n_estimators=50: 0.842 is within 0.5% of the best (0.845)
Recommended minimum n_estimators: 50
```

50 trees is the minimum for this data. 100, the scikit-learn default, sits just past the elbow and gives a score that depends less on the seed. More trees cost time but do not overfit, so reading this one setting from the test set does little harm. The next setting needs a fairer judge.

---

## Step 6: max_features Comparison

For n_estimators=100, train forests with max_features in: [1, 2, 3, 4, 5, 'sqrt', 'log2', None]. `None` offers all 7 features at every split, which is plain bagging. For each setting, print the average accuracy of one tree alone, the OOB score and the test accuracy. Identify which is best by OOB score, so that the test set is not used for tuning.

```python
print("\n" + "=" * 60)
print("TASK 3 — max_features comparison")
print("=" * 60)
mf_options = [1, 2, 3, 4, 5, 'sqrt', 'log2', None]
results = []
for mf in mf_options:
    rf = RandomForestClassifier(n_estimators=100, max_features=mf, oob_score=True,
                                 random_state=42, n_jobs=-1)
    rf.fit(X_train, y_train)
    # Average accuracy of the 100 trees taken one at a time
    one_tree = np.mean([t.score(X_test.values, y_test) for t in rf.estimators_])
    results.append((str(mf), one_tree, rf.oob_score_, rf.score(X_test, y_test)))
results.sort(key=lambda x: x[2], reverse=True)  # rank on OOB, not on the test set
print(f"{'max_features':>12} | {'One tree':>9} | {'OOB':>9} | {'Test':>9}")
print("-" * 50)
for mf_str, one_tree, oob, acc in results:
    marker = " ← best" if oob == results[0][2] else ""
    print(f"{mf_str:>12} | {one_tree:>9.3f} | {oob:>9.3f} | {acc:>9.3f}{marker}")
```

```text
max_features |  One tree |       OOB |      Test
--------------------------------------------------
           3 |     0.722 |     0.839 |     0.842 ← best
           4 |     0.724 |     0.838 |     0.842
           2 |     0.721 |     0.837 |     0.844
        sqrt |     0.721 |     0.837 |     0.844
        log2 |     0.721 |     0.837 |     0.844
           5 |     0.723 |     0.837 |     0.841
        None |     0.722 |     0.834 |     0.837
           1 |     0.708 |     0.834 |     0.846
```

Read the first two number columns together:

- With 1 feature per split, one tree alone is weakest (0.708), and the forest has the lowest OOB score.
- With all 7 features (`None`), one tree alone is as good as the others (0.722), but the trees are too alike and the forest drops to the bottom of the table as well.
- With 2 to 5 features the OOB scores are best. `sqrt` and `log2` both mean 2 features here, so those three rows are identical.

The gaps between forests are small, under one percentage point. The test column alone would even put 1 on top, because 1,600 test files are too few to rank such close scores. The OOB score uses all 6,400 training files, so it is the steadier judge.

---

## Step 7: TASK 4 (BONUS) — Accuracy vs Training Time Scatter

Using the Task 1 results, create a scatter plot: x-axis: training time (seconds) y-axis: test accuracy

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Accuracy vs time tradeoff")
print("=" * 60)
print("\n--- Exercise 4 complete. Lesson 2.2 workshop done! ---")
print("--- Next: stage2_intermediate/03_clustering_anomaly/ ---")
fig, ax = plt.subplots(figsize=(8, 5))
ax.scatter(times, accs, s=80, color='steelblue', zorder=5)
for i, n_est in enumerate(n_list):
    ax.annotate(str(n_est), (times[i], accs[i]),
                textcoords='offset points', xytext=(5, 5), fontsize=9)
ax.set_xlabel('Training Time (seconds)')
ax.set_ylabel('Test Accuracy')
ax.set_title('Accuracy vs Training Time — Random Forest')
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()
```

---

## Your completed script

At this point your file contains all the working code. Compare it with the solution file [solution_tune_the_forest.py](solution_tune_the_forest.py) to check your approach and your numbers.

The solution uses the same data block, the same models and the same seeds as this lab, so its accuracies match yours and it also recommends 50 trees as the minimum. Only the training times differ. It also saves the plot as `lesson2_2_tune_forest.png` in the folder you run it from.

The sample outputs printed in this lab come from a real run of the lab code. It scores 0.733 with 1 tree, 0.817 with 10, 0.842 with 50 and 0.844 with 100. The elbow rule recommends at least 50 trees. For `max_features`, 3 has the best OOB score (0.839), and the default `sqrt` is close behind (0.837).

---

## Where next

- **Read the lecture:** [Exercise 4: Tune the Forest](lecture.md)
- **Solution script:** [solution_tune_the_forest.py](solution_tune_the_forest.py)
- **Next lesson:** [Lesson 2.3: k-Means Clustering (Unsupervised Learning)](../../03_clustering_anomaly/README.md)
- **Lesson index:** [Lesson 2.2: Random Forests](../README.md)
