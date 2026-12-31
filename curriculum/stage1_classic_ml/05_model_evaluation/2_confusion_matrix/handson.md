# Confusion Matrix

You count the four outcomes by hand, check them against scikit-learn, and calculate every score from the four numbers. Work from top to bottom in one file, `02_confusion_matrix.py`.

## Rebuild the data and the model

```python
import numpy as np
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

The events are the same as in the lab The Baseline to Beat. If you have that file, copy its data part.

```python
np.random.seed(42)
n_benign, n_attack = 9_500, 500
# features: connection rate, bytes, number of ports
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
y = np.array([0]*n_benign + [1]*n_attack)   # 0 = benign, 1 = attack
y[:10] = 1     # 10 benign events with the wrong label "attack"
y[-10:] = 0    # 10 attacks with the wrong label "benign"
idx = np.random.permutation(len(y))         # shuffle the rows
X, y = X[idx], y[idx]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
```

```python
scaler  = StandardScaler()
X_tr_sc = scaler.fit_transform(X_train)
X_te_sc = scaler.transform(X_test)
model   = LogisticRegression(random_state=42, max_iter=1000)
model.fit(X_tr_sc, y_train)
y_pred  = model.predict(X_te_sc)
```

The last line gives a finished 0 or 1 for each of the 2,000 test events. You compare it with `y_test`, the truth.

## Count the four outcomes

Each outcome is a pair of conditions: what the model said, and what the event was. `&` keeps the events where both are true, and `np.sum` counts them.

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
print(f"False Negatives (FN) = {FN:4d}  — ATTACKS MISSED (most dangerous)")
print(f"True Positives  (TP) = {TP:4d}  — attacks correctly caught")
print(f"\nTotal: {TP+TN+FP+FN} (should be {len(y_test)})")
```

```text
True Negatives  (TN) = 1894  — benign correctly ignored
False Positives (FP) =    6  — benign falsely flagged (alert fatigue)
False Negatives (FN) =   23  — ATTACKS MISSED (most dangerous)
True Positives  (TP) =   77  — attacks correctly caught

Total: 2000 (should be 2000)
```

The brackets around each comparison are needed. Without them Python evaluates `&` first and stops with an error. The total is a cheap check: if it is not 2,000, a box was counted twice or left out.

## Check with scikit-learn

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

The truth comes first in the call, the prediction second. Swap them, and FP and FN trade places without any warning.

## Calculate the scores yourself

```python
print("\n" + "=" * 60)
print("TASK 3 — Metrics derived from confusion matrix")
print("=" * 60)
accuracy    = (TP + TN) / (TP + TN + FP + FN)
precision   = TP / (TP + FP)
recall      = TP / (TP + FN)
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

Accuracy and specificity look excellent because 1,900 of the 2,000 events are benign. Only recall shows the 23 missed attacks. It is a good habit to calculate the scores by hand once: afterwards you can check any vendor's figures from four counts.

## Bonus: draw the heatmap

Each box shows its count and its share of all events. Only the box of the true negatives is dark, because it holds 95% of the events. Without seaborn the script prints a short note instead.

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Heatmap visualisation")
print("=" * 60)
if HAS_SEABORN:
    pcts   = cm / cm.sum() * 100
    annots = [[f"{cm[i,j]}\n({pcts[i,j]:.1f}%)" for j in range(2)]
              for i in range(2)]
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

## Try it yourself

Calculate the false positive rate, `FP / (FP + TN)`, and the share of false alerts, `FP / (FP + TP)`. The first is 0.3%, the second 7.2%. Write one sentence for each that a customer cannot misread.
