# Lab: Train a Random Forest

You train a forest of 100 trees, compare it with one tree, and look for the files it finds hardest. You need about 15 minutes and the file `pe_files.py` from the lab From Tree to Forest.

## Step 1: Train the forest (Task 1)

Create `02_train_random_forest.py` next to `pe_files.py`. If Python reports `No module named 'pe_files'`, the two files are in different folders.

```python
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report
from sklearn.tree import DecisionTreeClassifier
from pe_files import X_train, X_test, y_train, y_test

forest = RandomForestClassifier(n_estimators=100, oob_score=True,
                                random_state=42, n_jobs=-1)
forest.fit(X_train, y_train)
print(f"Training accuracy: {forest.score(X_train, y_train):.3f}")
print(f"Test accuracy:     {forest.score(X_test, y_test):.3f}")
print(f"OOB score:         {forest.oob_score_:.3f}")
```

```text
Training accuracy: 1.000
Test accuracy:     0.844
OOB score:         0.837
```

`n_jobs=-1` trains on all processor cores. Without `random_state` your numbers would change with every run.

## Step 2: Put one tree next to it (Task 2)

```python
tree = DecisionTreeClassifier(max_depth=None, random_state=42)
tree.fit(X_train, y_train)

print(f"{'Model':<27}{'Train':>7}{'Test':>7}{'OOB':>7}")
print(f"{'Single tree (no limit)':<27}{tree.score(X_train, y_train):>7.3f}"
      f"{tree.score(X_test, y_test):>7.3f}{'N/A':>7}")
print(f"{'Random forest (100 trees)':<27}{forest.score(X_train, y_train):>7.3f}"
      f"{forest.score(X_test, y_test):>7.3f}{forest.oob_score_:>7.3f}")
```

```text
Model                        Train   Test    OOB
Single tree (no limit)       1.000  0.729    N/A
Random forest (100 trees)    1.000  0.844  0.837
```

Both models are perfect on the training files, so that column tells you nothing. The forest leads by more than eleven points on new files. Its OOB score came close to the test score without using one test file. The single tree has no OOB score, because it learned from every training file.

## Step 3: Read the report (Task 3)

For a security tool, look at the recall of the malware class first: the share of the malware that is caught.

```python
y_pred = forest.predict(X_test)
print(classification_report(y_test, y_pred, target_names=['Benign', 'Malware']))
```

```text
              precision    recall  f1-score   support

      Benign       0.83      0.86      0.85       796
     Malware       0.86      0.83      0.84       804

    accuracy                           0.84      1600
   macro avg       0.84      0.84      0.84      1600
weighted avg       0.84      0.84      0.84      1600
```

A recall of 0.83 means 137 missed files. It looks worse than it is: 131 of them are benign files that carry a wrong malware verdict. The generated data lets us check that. Real data does not.

## Step 4: Find the files with a suspicious verdict (Task 4, bonus)

`predict_proba` returns the average vote of the trees. A benign file with a high P(malware), or the reverse, deserves a second look.

```python
results = X_test[['file_entropy', 'has_packer_sig', 'virtual_size_ratio']].copy()
results['verdict'] = y_test
results['p_malware'] = forest.predict_proba(X_test)[:, 1]

benign = results[results['verdict'] == 0]
malware = results[results['verdict'] == 1]
print("Benign files that look like malware:")
print(benign.nlargest(5, 'p_malware').round(2).to_string(index=False))
print("\nMalware files that look benign:")
print(malware.nsmallest(5, 'p_malware').round(2).to_string(index=False))
```

The first list reaches a P(malware) of 0.97, the second starts at 0.02. All ten files carry a wrong verdict in this data. So a list of the strongest disagreements is a good place to start when you clean a training set.

The solution file prints the same scores, with one line per file in this last task. Files with equal P(malware) can appear in another order.
