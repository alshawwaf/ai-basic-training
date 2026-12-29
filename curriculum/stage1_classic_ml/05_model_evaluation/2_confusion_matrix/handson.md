# Lab -- Exercise 2: Confusion Matrix

> Follow each step in order. Write the code into your script file as you go. By the final step you will have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `02_confusion_matrix.py` in this folder.

---

## Step 2: Add the imports

Add these imports to the top of your file:

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import confusion_matrix
try:
    import seaborn as sns
    HAS_SEABORN = True
except ImportError:
    HAS_SEABORN = False
```

---

## Step 3: Set up the dataset

This code creates the data for this exercise. Attack traffic overlaps with benign traffic, and 20 of the 10,000 labels are wrong, as in real alert data. All five labs of this lesson use the same data. Add the code after the imports:

```python
np.random.seed(42)
n_total, n_attack, n_benign = 10_000, 500, 9_500
benign_data = np.column_stack([
    np.random.normal(10, 3, n_benign),
    np.random.normal(5000, 1500, n_benign),
    np.random.poisson(3, n_benign)
])
attack_data = np.column_stack([
    np.random.normal(18, 6, n_attack),
    np.random.normal(2800, 1200, n_attack),
    np.random.poisson(8, n_attack)
])
X = np.vstack([benign_data, attack_data])
y = np.array([0]*n_benign + [1]*n_attack)
# 20 labels are wrong, as in real alert data: 10 benign events logged as attack, 10 attacks as benign
y[:10] = 1
y[-10:] = 0
idx = np.random.permutation(len(y))
X, y = X[idx], y[idx]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
scaler  = StandardScaler()
X_tr_sc = scaler.fit_transform(X_train)
X_te_sc = scaler.transform(X_test)
model   = LogisticRegression(random_state=42, max_iter=1000)
model.fit(X_tr_sc, y_train)
y_pred  = model.predict(X_te_sc)
```

---

## Step 4: Compute TN, FP, FN, TP Manually

Using boolean operations on y_test and y_pred arrays, compute each cell. Print each value with its security meaning.

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — Manual confusion matrix values")
print("=" * 60)
TP = np.sum((y_pred == 1) & (y_test == 1))
TN = np.sum((y_pred == 0) & (y_test == 0))
FP = np.sum((y_pred == 1) & (y_test == 0))
FN = np.sum((y_pred == 0) & (y_test == 1))
print(f"True Negatives  (TN) = {TN:4d}  — benign correctly ignored")
print(f"False Positives (FP) = {FP:4d}  — benign falsely flagged (alert fatigue)")
print(f"False Negatives (FN) = {FN:4d}  — ATTACKS MISSED! (most dangerous)")
print(f"True Positives  (TP) = {TP:4d}  — attacks correctly caught")
print(f"\nTotal: {TP+TN+FP+FN} (should be {len(y_test)})")
```

Run your file. You should see:

```text
True Negatives  (TN) = 1894  — benign correctly ignored
False Positives (FP) =    6  — benign falsely flagged (alert fatigue)
False Negatives (FN) =   23  — ATTACKS MISSED! (most dangerous)
True Positives  (TP) =   77  — attacks correctly caught

Total: 2000 (should be 2000)
```

---

## Step 5: Verify with sklearn

Use sklearn's confusion_matrix() to get the 2x2 array. Print it as a labelled table. Verify it matches Task 1's values.

```python
print("\n" + "=" * 60)
print("TASK 2 — sklearn confusion matrix")
print("=" * 60)
cm = confusion_matrix(y_test, y_pred)
print("              Predicted Benign  Predicted Attack")
print(f"Actual Benign      {cm[0,0]:6d}            {cm[0,1]:6d}")
print(f"Actual Attack      {cm[1,0]:6d}            {cm[1,1]:6d}")
matches = (cm[0,0]==TN and cm[0,1]==FP and cm[1,0]==FN and cm[1,1]==TP)
print(f"\nMatches manual calculation: {matches} {'✓' if matches else '✗'}")
```

```text
              Predicted Benign  Predicted Attack
Actual Benign        1894                 6
Actual Attack          23                77

Matches manual calculation: True ✓
```

---

## Step 6: Derive All Metrics from TP/TN/FP/FN

Using only TP, TN, FP, FN (the variables from Task 1), compute: accuracy, precision, recall, specificity, F1 Print each with its formula as a comment.

```python
print("\n" + "=" * 60)
print("TASK 3 — Metrics derived from confusion matrix")
print("=" * 60)
accuracy = (TP + TN) / (TP + TN + FP + FN)
precision = TP / (TP + FP)
recall = TP / (TP + FN)
specificity = TN / (TN + FP)
f1 = 2 * precision * recall / (precision + recall)
print(f"Accuracy    = (TP+TN)/(TP+TN+FP+FN) = {accuracy:.3f}")
print(f"Precision   = TP/(TP+FP)             = {precision:.3f}")
print(f"Recall      = TP/(TP+FN)             = {recall:.3f}")
print(f"Specificity = TN/(TN+FP)             = {specificity:.3f}")
print(f"F1          = 2*P*R/(P+R)            = {f1:.3f}")
```

```text
Accuracy    = (TP+TN)/(TP+TN+FP+FN) = 0.986
Precision   = TP/(TP+FP)             = 0.928
Recall      = TP/(TP+FN)             = 0.770
Specificity = TN/(TN+FP)             = 0.997
F1          = 2*P*R/(P+R)            = 0.842
```

> **Errors in both directions:** The model makes 29 mistakes: 6 false alarms and 23 missed attacks. Accuracy (0.986) and specificity (0.997) look excellent because 1,900 of the 2,000 events are benign. Recall (0.770) is the number that shows the missed attacks.

---

## Step 7: TASK 4 (BONUS) — Confusion Matrix Heatmap

Create a seaborn heatmap of the confusion matrix. Annotate each cell with its count AND percentage of total. Label axes: "Predicted" (x) and "Actual" (y).

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Heatmap visualisation")
print("=" * 60)
print("\n--- Exercise 2 complete. Move to 03_precision_recall_f1.py ---")
if HAS_SEABORN:
    labels = [['TN', 'FP'], ['FN', 'TP']]
    pcts   = cm / cm.sum() * 100
    annots = [[f"{cm[i,j]}\n({pcts[i,j]:.1f}%)" for j in range(2)] for i in range(2)]
    plt.figure(figsize=(6, 5))
    sns.heatmap(cm, annot=annots, fmt='', cmap='Blues',
                xticklabels=['Benign', 'Attack'],
                yticklabels=['Benign', 'Attack'])
    plt.xlabel('Predicted')
    plt.ylabel('Actual')
    plt.title('Confusion Matrix — Intrusion Detector')
    plt.tight_layout()
    plt.show()
else:
    print("seaborn not installed — skipping heatmap")
```

---

## Your completed script

At this point your file contains all the working code. Compare it against the matching solution file [solution_confusion_matrix.py](solution_confusion_matrix.py) if anything looks different.

---

## Where next

- **Read the lecture:** [Exercise 2: Confusion Matrix](lecture.md)
- **Solution script:** [solution_confusion_matrix.py](solution_confusion_matrix.py)
- **Next exercise:** [Precision, Recall, and F1](../3_precision_recall_f1/lecture.md)
- **Lesson index:** [Lesson 1.5: Model Evaluation](../README.md)
