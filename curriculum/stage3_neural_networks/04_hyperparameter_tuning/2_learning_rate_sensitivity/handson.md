# Learning Rate Sensitivity

You train one network three times and change only the learning rate. Then you compare the loss curves, because the final scores alone do not tell you what went wrong. Plan about 15 minutes.

## Set up the script

Create a file called `02_learning_rate_sensitivity.py`:

```python
import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'        # must stand before the import below

import numpy as np
import tensorflow as tf
from tensorflow import keras
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

keras.utils.set_random_seed(42)                  # Python, NumPy and TensorFlow seeds
tf.config.experimental.enable_op_determinism()   # same run, same numbers
```

This data set has 20 features and about as many attacks as benign rows, so 0.50 is the score of a coin. Each class is spread over four separate groups (`n_clusters_per_class=4`), which makes the task hard enough to show a difference.

```python
X, y = make_classification(n_samples=2000, n_features=20, n_informative=10,
                           n_redundant=5, n_clusters_per_class=4,
                           random_state=42)
X_train, X_val, y_train, y_val = train_test_split(
    X, y, test_size=0.2, random_state=42)
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_val = scaler.transform(X_val)
EPOCHS = 30
```

```python
def build_model(learning_rate):
    """The same network, with the same start weights, in every run."""
    keras.utils.set_random_seed(42)
    m = keras.Sequential([
        keras.layers.Dense(64, activation='relu', input_shape=(20,)),
        keras.layers.Dense(32, activation='relu'),
        keras.layers.Dense(1, activation='sigmoid'),
    ])
    m.compile(optimizer=keras.optimizers.Adam(learning_rate=learning_rate),
              loss='binary_crossentropy', metrics=['accuracy'])
    return m
```

> **Warning:** Build a new model for every run. A second `fit` on the same model continues where the first one stopped, and your comparison is worthless.

## Task 1: the default, 0.001

`fit` returns the loss of every epoch. Keep it, the last task needs it.

```python
print("\n" + "=" * 60)
print("TASK 1 — Baseline: lr = 0.001")
print("=" * 60)
model1 = build_model(0.001)
history1 = model1.fit(X_train, y_train, epochs=EPOCHS,
                      validation_data=(X_val, y_val), verbose=0)
val_acc1 = history1.history['val_accuracy'][-1]
print(f"lr=0.001000 | final val_accuracy: {val_acc1:.4f}")
print(f"Loss trajectory: smooth decline from "
      f"{history1.history['loss'][0]:.2f} to {history1.history['loss'][-1]:.2f}")
```

```text
lr=0.001000 | final val_accuracy: 0.8975
Loss trajectory: smooth decline from 0.62 to 0.12
```

## Task 2: a hundred times larger, 0.1

This time also count how often the loss goes up from one epoch to the next.

```python
print("\n" + "=" * 60)
print("TASK 2 — Too large: lr = 0.1")
print("=" * 60)
model2 = build_model(0.1)
history2 = model2.fit(X_train, y_train, epochs=EPOCHS,
                      validation_data=(X_val, y_val), verbose=0)
val_acc2 = history2.history['val_accuracy'][-1]
print(f"lr=0.100000 | final val_accuracy: {val_acc2:.4f}")
ups2 = (np.diff(history2.history['loss']) > 0).sum()
print(f"Loss trajectory: went up in {ups2} of 29 epoch-to-epoch steps, "
      f"ended at {history2.history['loss'][-1]:.2f}")
```

```text
lr=0.100000 | final val_accuracy: 0.6275
Loss trajectory: went up in 13 of 29 epoch-to-epoch steps, ended at 0.61
```

The loss rises almost as often as it falls. The final score is also a matter of luck: on six other data sets from this generator it lies between 0.50 and 0.70.

## Task 3: a hundred times smaller, 0.00001

```python
print("\n" + "=" * 60)
print("TASK 3 — Too small: lr = 0.00001")
print("=" * 60)
model3 = build_model(0.00001)
history3 = model3.fit(X_train, y_train, epochs=EPOCHS,
                      validation_data=(X_val, y_val), verbose=0)
val_acc3 = history3.history['val_accuracy'][-1]
print(f"lr=0.000010 | final val_accuracy: {val_acc3:.4f}")
print(f"Loss trajectory: almost flat, from "
      f"{history3.history['loss'][0]:.2f} to {history3.history['loss'][-1]:.2f}")
```

```text
lr=0.000010 | final val_accuracy: 0.6225
Loss trajectory: almost flat, from 0.71 to 0.64
```

The score is nearly the same as in Task 2, for the opposite reason.

## Task 4 (bonus): the three curves as a table

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Compare loss trajectories")
print("=" * 60)
histories = {0.001: history1, 0.1: history2, 0.00001: history3}

print(f"\n{'Epoch':>7}", end="")
for lr in histories:
    print(f" | lr={lr:<10}", end="")
print("\n" + "-" * 50)

for ep in [0, 4, 9, 19, 29]:     # the lists start at 0, the epochs at 1
    print(f"{ep+1:>7}", end="")
    for h in histories.values():
        print(f" | {h.history['loss'][ep]:<13.4f}", end="")
    print()
```

```text
  Epoch | lr=0.001      | lr=0.1        | lr=1e-05
--------------------------------------------------
      1 | 0.6191        | 0.5551        | 0.7115
      5 | 0.3741        | 0.4861        | 0.6997
     10 | 0.2701        | 0.4659        | 0.6864
     20 | 0.1747        | 0.4855        | 0.6627
     30 | 0.1190        | 0.6102        | 0.6421
```

**Try it:** train with 0.01 and print the validation loss as well. It is lowest in epoch 4 and rises afterwards, while the training loss keeps falling.

## Check your work

Your file is complete. Compare it with `solution_learning_rate_sensitivity.py` in the Compare tab: it has the same tasks and the same settings, and it prints the same numbers.

The outputs shown here come from a real run with TensorFlow 2.22 on a processor without a graphics card. Another version or processor can change the last digits.
