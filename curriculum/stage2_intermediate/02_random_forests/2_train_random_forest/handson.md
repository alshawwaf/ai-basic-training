# Lab — Exercise 2: Train a Random Forest

> Follow each step in order. Write the code into your script file as you go. By the final step you will have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `02_train_random_forest.py` in this folder.

---

## Step 2: Add the imports

Add these imports to the top of your file:

```python
import numpy as np
import pandas as pd
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
```

---

## Step 3: Generate the PE file dataset

Add this data-generation block. Do not modify it. It is the same data as in lab 1: 8,000 PE files with overlapping classes and about 15% wrong labels.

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

## Step 4: Task 1: Train the random forest

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — Train RandomForestClassifier")
print("=" * 60)

rf = RandomForestClassifier(n_estimators=100, oob_score=True,
                             random_state=42, n_jobs=-1)
rf.fit(X_train, y_train)
train_acc = rf.score(X_train, y_train)
test_acc = rf.score(X_test, y_test)
oob_acc = rf.oob_score_
print(f"Training accuracy: {train_acc:.3f}")
print(f"Test accuracy:     {test_acc:.3f}")
print(f"OOB score: {oob_acc:.3f}")
```

Run your file. You should see:

```text
TASK 1 — Train RandomForestClassifier

Training accuracy: 1.000
Test accuracy:     0.844
OOB score: 0.837
```

---

## Step 5: Task 2: Single tree vs forest comparison

```python
print("\n" + "=" * 60)
print("TASK 2 — Single tree vs random forest comparison")
print("=" * 60)

dt = DecisionTreeClassifier(max_depth=None, random_state=42)
dt.fit(X_train, y_train)
print(f"{'Model':30s} {'Train':>7} {'Test':>7} {'OOB':>7}")
print("-" * 55)
print(f"{'Single Tree (unlimited)':30s} {dt.score(X_train,y_train):>7.3f} "
      f"{dt.score(X_test,y_test):>7.3f} {'N/A':>7}")
print(f"{'Random Forest (100 trees)':30s} {train_acc:>7.3f} "
      f"{test_acc:>7.3f} {oob_acc:>7.3f}")
```

```text
TASK 2 — Single tree vs random forest comparison

Model                            Train    Test     OOB
-------------------------------------------------------
Single Tree (unlimited)          1.000   0.729     N/A
Random Forest (100 trees)        1.000   0.844   0.837
```

Both models are perfect on the training rows, so training accuracy tells you nothing here. On new files the forest is more than 11 points better, and its OOB score (0.837) came close to the test score without touching the test set.

---

## Step 6: Task 3: Classification report

```python
print("\n" + "=" * 60)
print("TASK 3 — Classification report")
print("=" * 60)

y_pred = rf.predict(X_test)
print(classification_report(y_test, y_pred, target_names=['benign', 'malware']))

# Malware recall is about 0.83: roughly one malware file in six is missed. High recall is critical for security tools
# (missing malware is more costly than a false alarm)
```

```text
TASK 3 — Classification report

              precision    recall  f1-score   support

      benign       0.83      0.86      0.85       796
     malware       0.86      0.83      0.84       804

    accuracy                           0.84      1600
   macro avg       0.84      0.84      0.84      1600
weighted avg       0.84      0.84      0.84      1600
```

The malware recall is 0.83. The wrong labels set a ceiling of about 0.85, and 131 of the 137 missed files are benign files that carry a wrong malware label.

---

## Step 7: Task 4 (BONUS) — Hard-to-classify samples

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Hard-to-classify samples")
print("=" * 60)

probs = rf.predict_proba(X_test)[:, 1]  # P(malware)
results = X_test.copy()
results['actual'] = y_test.values
results['P_malware'] = probs

fp = results[results['actual'] == 0].nlargest(5, 'P_malware')
print("Top 5 false positive candidates (benign, high P_malware):")
print(fp[['file_entropy', 'has_packer_sig', 'P_malware']].to_string(index=False))

fn = results[results['actual'] == 1].nsmallest(5, 'P_malware')
print("\nTop 5 hard-to-detect malware (low P_malware):")
print(fn[['file_entropy', 'has_packer_sig', 'P_malware']].to_string(index=False))

print("\n--- Exercise 2 complete. Move to 03_feature_importance.py ---")
```

---

## Your completed script

At this point your file contains all the working code. Compare it with the solution file [solution_train_random_forest.py](solution_train_random_forest.py) to check your approach and your numbers.

The solution uses the same data block, the same models and the same seeds as this lab, so its scores and its classification report match yours. In Task 4 it prints one line per file and adds `virtual_size_ratio`; files with the same P(malware) can appear in a different order.

The sample outputs printed in this lab come from a real run of the lab code. The test accuracy is 0.729 for the single tree and 0.844 for the forest, with an OOB score of 0.837.

---

## Where next

- **Read the lecture:** [Exercise 2: Train a Random Forest](lecture.md)
- **Solution script:** [solution_train_random_forest.py](solution_train_random_forest.py)
- **Next exercise:** [Feature Importance](../3_feature_importance/lecture.md)
- **Lesson index:** [Lesson 2.2: Random Forests](../README.md)
