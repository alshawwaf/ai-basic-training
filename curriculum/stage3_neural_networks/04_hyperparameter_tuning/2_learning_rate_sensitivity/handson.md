# Lab -- Exercise 2: Learning Rate Sensitivity

> **How to use this page:** Read the [lecture](lecture.md) first. Then follow each step in order and write the code into your script file as you go. By the final step you have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `02_learning_rate_sensitivity.py` in this folder.

---

## Step 2: Add the imports

Add these imports to the top of your file:

```python
import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'   # set before importing tensorflow: fewer differences between PCs

import numpy as np
import tensorflow as tf
from tensorflow import keras
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

keras.utils.set_random_seed(42)                  # Python, NumPy and TensorFlow seeds
tf.config.experimental.enable_op_determinism()   # same run, same numbers
```

---

## Step 3: Set up the dataset and the model builder

This code creates the data and a function that builds the same network with any learning rate. Add it after the imports. `n_clusters_per_class=4` spreads each class over four separate groups, so the network really has to learn the shape of the data:

```python
X, y = make_classification(n_samples=2000, n_features=20, n_informative=10,
                            n_redundant=5, n_clusters_per_class=4,
                            random_state=42)
X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=42)
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_val   = scaler.transform(X_val)

EPOCHS = 30

def build_model(learning_rate):
    """Build and compile the same architecture with a given learning rate."""
    keras.utils.set_random_seed(42)
    m = keras.Sequential([
        keras.layers.Dense(64, activation='relu', input_shape=(20,)),
        keras.layers.Dense(32, activation='relu'),
        keras.layers.Dense(1,  activation='sigmoid'),
    ])
    m.compile(
        optimizer=keras.optimizers.Adam(learning_rate=learning_rate),
        loss='binary_crossentropy',
        metrics=['accuracy'],
    )
    return m
```

---

## Step 4: Baseline: lr = 0.001

Build a model with `build_model(0.001)`. Train it for 30 epochs on the training data with the validation set, and store the History object in `history1`.

```python
model1 = build_model(0.001)
history1 = model1.fit(X_train, y_train, epochs=EPOCHS,
                      validation_data=(X_val, y_val), verbose=0)
val_acc1 = history1.history['val_accuracy'][-1]
print(f"lr=0.001000 | final val_accuracy: {val_acc1:.4f}")
print(f"Loss trajectory: smooth decline from "
      f"{history1.history['loss'][0]:.2f} to {history1.history['loss'][-1]:.2f}")
```

Run your file. You should see:

```text
lr=0.001000 | final val_accuracy: 0.8975
Loss trajectory: smooth decline from 0.62 to 0.12
```

---

## Step 5: Too large: lr = 0.1

Repeat with `build_model(0.1)` and store the history in `history2`. Does the loss curve oscillate or spike?

```python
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

The loss goes up almost as often as it goes down, and it ends higher than it started. On six other datasets from this generator (`random_state` 0 to 5) the final accuracy ranged from 0.50 to 0.70, so a learning rate this high is also unpredictable.

---

## Step 6: Too small: lr = 0.00001

Repeat with `build_model(0.00001)` and store the history in `history3`. Has the loss moved much?

```python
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

That is only a little better than guessing, and the loss has barely moved.

---

## Step 7: Compare loss trajectories (bonus)

Print the loss at epochs 1, 5, 10, 20 and 30 for all three runs side by side. Each history stores the per-epoch loss in `history.history['loss']` as a Python list.

```python
histories = {0.001: history1, 0.1: history2, 0.00001: history3}
checkpoints = [0, 4, 9, 19, 29]   # epochs 1, 5, 10, 20, 30 (0-indexed)

print(f"\n{'Epoch':>7}", end="")
for lr in histories:
    print(f" | lr={lr:<10}", end="")
print()
print("-" * 50)

for ep in checkpoints:
    print(f"{ep+1:>7}", end="")
    for lr, h in histories.items():
        loss = h.history['loss'][ep]
        print(f" | {loss:<13.4f}", end="")
    print()

print("\n--- Exercise 2 complete. Move to 03_batch_size_effects.py ---")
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

---

## Your completed script

At this point your file contains all the working code. If anything looks different, compare it with [solution_learning_rate_sensitivity.py](solution_learning_rate_sensitivity.py).

The solution uses the same data, models and seed and prints the same numbers. A few message lines are worded differently.

The sample outputs in this lab come from a real run of the lab code with TensorFlow 2.22 on a CPU. The seeds make your own runs repeat exactly, but another TensorFlow version or processor can change the last digits.

**Next step**

- [Exercise 3: Batch Size Effects](../3_batch_size_effects/lecture.md)
- Back to the [lesson index](../README.md)
