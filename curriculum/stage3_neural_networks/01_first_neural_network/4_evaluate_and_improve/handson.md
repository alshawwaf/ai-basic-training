# Neural Net vs Baseline

You test the trained network on 400 rows it has never seen and compare it with logistic regression. Plan about 20 minutes.

## Set up the script

Create a file called `04_evaluate_and_improve.py`. Copy the imports, the data set and the network with its `compile` line from `03_compile_and_train.py`. Then add these two imports at the top:

```python
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.linear_model import LogisticRegression
```

Below `compile`, train for 20 epochs without output:

```python
history = model.fit(
    X_train_s, y_train, epochs=20, batch_size=32,
    validation_split=0.2, verbose=0
)
print(f"Attack rate: {y.mean()*100:.1f}%")
print(f"Trained for {len(history.history['loss'])} epochs.")
```

## Task 1: evaluate on the test set

`evaluate` runs a forward pass on labelled rows and returns loss and accuracy. No weight changes. Take the test rows: the training rows would flatter the model.

```python
print("\n" + "=" * 60)
print("TASK 1 — model.evaluate() on the Test Set")
print("=" * 60)

test_loss, test_acc = model.evaluate(X_test_s, y_test, verbose=0)
print(f"Test loss:     {test_loss:.4f}")
print(f"Test accuracy: {test_acc:.4f}")
```

```text
Test loss:     0.1727
Test accuracy: 0.9400
```

## Task 2: print the classification report

`predict` returns the shape `(400, 1)`. `flatten()` turns it into a plain list, so that it fits the labels.

```python
print("\n" + "=" * 60)
print("TASK 2 — Classification Report")
print("=" * 60)

y_proba = model.predict(X_test_s, verbose=0).flatten()
y_pred = (y_proba > 0.5).astype(int)
print(classification_report(y_test, y_pred, target_names=['benign', 'attack']))

nn_auc = roc_auc_score(y_test, y_proba)
print(f"Neural Network ROC AUC: {nn_auc:.4f}")
```

```text
              precision    recall  f1-score   support
      benign       0.96      0.97      0.97       352
      attack       0.79      0.69      0.73        48
Neural Network ROC AUC: 0.9099
```

Read the line `attack`. The network finds 69% of the attacks, and 79% of its alerts are right. The overall accuracy of 0.94 hides both figures, because 352 of the 400 rows are benign.

**Try it:** lower the threshold from 0.5 to 0.3. The network then finds 37 attacks instead of 33 and raises 15 false alarms instead of 9. The AUC stays the same, because it does not depend on the threshold. Set the value back to 0.5 afterwards.

## Task 3: compare with logistic regression

Train the baseline on the same scaled rows, so that both models start from the same information. Both hand their probabilities, not their labels, to `roc_auc_score`.

```python
print("\n" + "=" * 60)
print("TASK 3 — AUC Comparison with Logistic Regression")
print("=" * 60)

lr_model = LogisticRegression(max_iter=1000, random_state=42)
lr_model.fit(X_train_s, y_train)
lr_proba = lr_model.predict_proba(X_test_s)[:, 1]
lr_auc = roc_auc_score(y_test, lr_proba)

print(f"Logistic Regression AUC: {lr_auc:.4f}")
print(f"Neural Network AUC:      {nn_auc:.4f}")
print(f"Difference:              {nn_auc - lr_auc:+.4f}")
```

```text
Logistic Regression AUC: 0.8308
Neural Network AUC:      0.9099
Difference:              +0.0791
```

Below a difference of 0.01, take the simpler model. Here the network earns its place.

## Task 4 (bonus): add a third hidden layer

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Deeper Network")
print("=" * 60)

keras.utils.set_random_seed(42)
model_deep = keras.Sequential([
    keras.layers.Dense(64, activation='relu', input_shape=(X_train_s.shape[1],)),
    keras.layers.Dense(64, activation='relu'),
    keras.layers.Dense(32, activation='relu'),
    keras.layers.Dense(1, activation='sigmoid')
])
model_deep.compile(optimizer='adam', loss='binary_crossentropy',
                   metrics=['accuracy'])
model_deep.fit(X_train_s, y_train, epochs=20, batch_size=32,
               validation_split=0.2, verbose=0)

y_proba_deep = model_deep.predict(X_test_s, verbose=0).flatten()
deep_auc = roc_auc_score(y_test, y_proba_deep)
print(f"2-layer NN AUC: {nn_auc:.4f}")
print(f"3-layer NN AUC: {deep_auc:.4f}")
print(f"Difference:     {deep_auc - nn_auc:+.4f}")
```

```text
2-layer NN AUC: 0.9099
3-layer NN AUC: 0.9148
Difference:     +0.0049
```

A gain of 0.005 is noise. On six other data sets of the same kind the third layer changed the AUC by between -0.012 and +0.010.

## Check your work

Compare your file with `solution_evaluate_and_improve.py` in the Compare tab. It prints the same numbers and also draws the loss curves and the gap between them. The outputs come from a run with TensorFlow 2.22 on a processor; another version can change the last digits.
