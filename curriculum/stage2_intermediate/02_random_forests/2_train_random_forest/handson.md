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

Add this data-generation block. Do not modify it.

```python
np.random.seed(42)
n = 3000

def make_pe_features(n_samples, malware=False):
    if malware:
        return {
            'file_entropy':       np.random.normal(7.2, 0.5, n_samples).clip(4, 8),
            'num_sections':       np.random.poisson(6, n_samples).clip(2, 20),
            'num_imports':        np.random.poisson(15, n_samples).clip(0, 60),
            'num_exports':        np.random.poisson(2, n_samples).clip(0, 20),
            'has_debug_info':     np.random.binomial(1, 0.05, n_samples),
            'virtual_size_ratio': np.random.normal(3.5, 1, n_samples).clip(1, 10),
            'uses_network_dlls':  np.random.binomial(1, 0.75, n_samples),
            'uses_crypto_dlls':   np.random.binomial(1, 0.60, n_samples),
            'file_size_kb':       np.random.lognormal(7, 1.5, n_samples).clip(10, 20000),
            'code_section_size':  np.random.lognormal(9, 1, n_samples).clip(100, 500000),
            'suspicious_strings': np.random.poisson(8, n_samples).clip(0, 40),
            'has_valid_signature':np.random.binomial(1, 0.08, n_samples),
            'packer_detected':    np.random.binomial(1, 0.65, n_samples),
        }
    else:
        return {
            'file_entropy':       np.random.normal(5.5, 0.8, n_samples).clip(2, 7.5),
            'num_sections':       np.random.poisson(4, n_samples).clip(1, 8),
            'num_imports':        np.random.poisson(80, n_samples).clip(10, 250),
            'num_exports':        np.random.poisson(30, n_samples).clip(0, 150),
            'has_debug_info':     np.random.binomial(1, 0.60, n_samples),
            'virtual_size_ratio': np.random.normal(1.2, 0.3, n_samples).clip(0.8, 3),
            'uses_network_dlls':  np.random.binomial(1, 0.30, n_samples),
            'uses_crypto_dlls':   np.random.binomial(1, 0.20, n_samples),
            'file_size_kb':       np.random.lognormal(9, 1.2, n_samples).clip(50, 200000),
            'code_section_size':  np.random.lognormal(11, 1, n_samples).clip(1000, 10000000),
            'suspicious_strings': np.random.poisson(1, n_samples).clip(0, 5),
            'has_valid_signature':np.random.binomial(1, 0.80, n_samples),
            'packer_detected':    np.random.binomial(1, 0.05, n_samples),
        }

malware_df = pd.DataFrame(make_pe_features(n // 2, malware=True))
malware_df['label'] = 1
benign_df  = pd.DataFrame(make_pe_features(n // 2, malware=False))
benign_df['label']  = 0

df = pd.concat([malware_df, benign_df], ignore_index=True).sample(frac=1, random_state=42)

FEATURES = [c for c in df.columns if c != 'label']
X = df[FEATURES].astype(float)
y = df['label']

# Add per-feature Gaussian noise so classes overlap (otherwise everything scores 1.000).
rng = np.random.default_rng(13)
X = X + rng.normal(0, X.std(axis=0).values * 1.4, X.shape)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
```

---

## Step 4: Task 1 — Train the random forest

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — Train RandomForestClassifier")
print("=" * 60)

rf = RandomForestClassifier(n_estimators=100, oob_score=True,
                             random_state=42, n_jobs=-1)
rf.fit(X_train, y_train)
train_acc = rf.score(X_train, y_train)
test_acc  = rf.score(X_test,  y_test)
oob_acc   = rf.oob_score_
print(f"Training accuracy: {train_acc:.3f}")
print(f"Test accuracy:     {test_acc:.3f}")
print(f"OOB score:         {oob_acc:.3f}")
```

Run your file. You should see:

```
TASK 1 — Train RandomForestClassifier
============================================================
Training accuracy: 1.000
Test accuracy:     0.940
OOB score:         0.930
```

---

## Step 5: Task 2 — Single tree vs forest comparison

Add this to your file:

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

Run your file. You should see:

```
TASK 2 — Single tree vs random forest comparison
============================================================
Model                            Train    Test     OOB
-------------------------------------------------------
Single Tree (unlimited)          1.000   0.867     N/A
Random Forest (100 trees)        1.000   0.940   0.930
```

---

## Step 6: Task 3 — Classification report

Add this to your file:

```python
print("\n" + "=" * 60)
print("TASK 3 — Classification report")
print("=" * 60)

y_pred = rf.predict(X_test)
print(classification_report(y_test, y_pred, target_names=['benign', 'malware']))
# Malware recall 0.94 — high recall is critical for security tools
# (missing malware is more costly than a false alarm)
```

Run your file. You should see:

```
TASK 3 — Classification report
============================================================
              precision    recall  f1-score   support

      benign       0.94      0.94      0.94       300
     malware       0.94      0.94      0.94       300

    accuracy                           0.94       600
   macro avg       0.94      0.94      0.94       600
weighted avg       0.94      0.94      0.94       600
```

---

## Step 7: Task 4 (BONUS) — Hard-to-classify samples

Add this to your file:

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Hard-to-classify samples")
print("=" * 60)

probs = rf.predict_proba(X_test)[:, 1]   # P(malware)
results = X_test.copy()
results['actual'] = y_test.values
results['P_malware'] = probs

fp = results[results['actual'] == 0].nlargest(5, 'P_malware')
print("Top 5 false positive candidates (benign, high P_malware):")
print(fp[['file_entropy', 'packer_detected', 'P_malware']].to_string(index=False))

fn = results[results['actual'] == 1].nsmallest(5, 'P_malware')
print("\nTop 5 hard-to-detect malware (low P_malware):")
print(fn[['file_entropy', 'packer_detected', 'P_malware']].to_string(index=False))

print("\n--- Exercise 2 complete. Move to 03_feature_importance.py ---")
```

Do not be surprised by values such as `-0.25` for `packer_detected`: the noise from Step 3 also moves the features that were 0 or 1.

---

## Your completed script

At this point your file contains all the working code. Compare it against the matching solution file (`solution_train_random_forest.py`) if anything looks different.
