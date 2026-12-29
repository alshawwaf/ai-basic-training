# Lab -- Exercise 3: Batch Normalisation — Stabilise Training, Allow Higher Learning Rates

> **How to use this page:** Read the [lecture](lecture.md) first. Then follow each step in order and write the code into your script file as you go. By the final step you have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `03_batch_normalisation.py` in this folder.

---

## Step 2: Add the imports

Add these imports to the top of your file:

```python
import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'   # set before importing tensorflow: fewer differences between PCs

import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import tensorflow as tf
from tensorflow import keras

keras.utils.set_random_seed(42)                  # Python, NumPy and TensorFlow seeds
tf.config.experimental.enable_op_determinism()   # same run, same numbers
```

---

## Step 3: Set up the dataset

This code creates the data for this exercise. Add it after the imports:

```python
X, y = make_classification(n_samples=2000, n_features=10, n_informative=6,
                            weights=[0.9, 0.1], flip_y=0.05, random_state=42)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)
print("Dataset ready.")
```

---

## Step 4: Add BatchNormalization after each Dense layer

The architecture is three blocks of `Dense(256, relu)` followed by `BatchNormalization()`, then a sigmoid output.

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — Train with BatchNormalization")
print("=" * 60)
keras.utils.set_random_seed(42)
model_bn = keras.Sequential([
    keras.layers.Dense(256, activation='relu', input_shape=(10,)),
    keras.layers.BatchNormalization(),
    keras.layers.Dense(256, activation='relu'),
    keras.layers.BatchNormalization(),
    keras.layers.Dense(256, activation='relu'),
    keras.layers.BatchNormalization(),
    keras.layers.Dense(1,   activation='sigmoid')
])
model_bn.compile(optimizer='adam', loss='binary_crossentropy',
                 metrics=['accuracy'])
history_bn = model_bn.fit(X_train, y_train, validation_split=0.2,
                           epochs=50, batch_size=32, verbose=0)
print(f"Final val_loss: {history_bn.history['val_loss'][-1]:.4f}")
print(f"Final val_acc: {history_bn.history['val_accuracy'][-1]:.4f}")
```

```text
Final val_loss: 0.5649
Final val_acc: 0.9406
```

---

## Step 5: Compare training stability (smoother loss curve)

Build a baseline WITHOUT BatchNorm (same architecture, just no BN layers). Plot both training loss curves side by side. The BN version should fall faster and have a smoother curve. The code also counts the epochs in which the training loss went up.

```python
print("\n" + "=" * 60)
print("TASK 2 — Compare training stability")
print("=" * 60)
keras.utils.set_random_seed(42)
model_no_bn = keras.Sequential([
    keras.layers.Dense(256, activation='relu', input_shape=(10,)),
    keras.layers.Dense(256, activation='relu'),
    keras.layers.Dense(256, activation='relu'),
    keras.layers.Dense(1,   activation='sigmoid')
])
model_no_bn.compile(optimizer='adam', loss='binary_crossentropy',
                    metrics=['accuracy'])
history_no_bn = model_no_bn.fit(X_train, y_train, validation_split=0.2,
                                 epochs=50, batch_size=32, verbose=0)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
ax1.plot(history_no_bn.history['loss'], label='Train', color='blue')
ax1.plot(history_no_bn.history['val_loss'], label='Val', color='red')
ax1.set_title('No BatchNorm')
ax1.set_xlabel('Epoch'), ax1.set_ylabel('Loss')
ax1.legend(), ax1.grid(True, alpha=0.3)
ax2.plot(history_bn.history['loss'], label='Train', color='blue')
ax2.plot(history_bn.history['val_loss'], label='Val', color='red')
ax2.set_title('With BatchNorm')
ax2.set_xlabel('Epoch'), ax2.set_ylabel('Loss')
ax2.legend(), ax2.grid(True, alpha=0.3)
plt.suptitle('Training Stability: No BatchNorm vs BatchNorm')
plt.tight_layout()
plt.show()
print("\nTraining loss, epoch by epoch:")
for name, h in [('No BatchNorm', history_no_bn), ('With BatchNorm', history_bn)]:
    loss = np.array(h.history['loss'])
    print(f"{name:>14}: epoch 1 = {loss[0]:.4f}, epoch 3 = {loss[2]:.4f}, "
          f"rose in {(np.diff(loss) > 0).sum()} epochs | "
          f"final val_loss = {h.history['val_loss'][-1]:.4f}")
```

```text
Training loss, epoch by epoch:
  No BatchNorm: epoch 1 = 0.3511, epoch 3 = 0.1679, rose in 12 epochs | final val_loss = 0.7792
With BatchNorm: epoch 1 = 0.5504, epoch 3 = 0.1360, rose in 4 epochs | final val_loss = 0.5649
```

BatchNorm starts higher, but by epoch 3 it is already lower, and its loss rarely goes back up. It is still overfitting: the final validation loss is lower than without BatchNorm, but more than twice its own best value earlier in the run.

---

## Step 6: Combine BatchNorm + dropout in one model

Build the combined architecture: three blocks of `Dense(256, relu)` → `BatchNormalization()` → `Dropout(0.3)`, then a sigmoid output.

```python
print("\n" + "=" * 60)
print("TASK 3 — Combined BatchNorm + Dropout")
print("=" * 60)
keras.utils.set_random_seed(42)
model_combined = keras.Sequential([
    keras.layers.Dense(256, activation='relu', input_shape=(10,)),
    keras.layers.BatchNormalization(),
    keras.layers.Dropout(0.3),
    keras.layers.Dense(256, activation='relu'),
    keras.layers.BatchNormalization(),
    keras.layers.Dropout(0.3),
    keras.layers.Dense(256, activation='relu'),
    keras.layers.BatchNormalization(),
    keras.layers.Dropout(0.3),
    keras.layers.Dense(1,   activation='sigmoid')
])
model_combined.compile(optimizer='adam', loss='binary_crossentropy',
                        metrics=['accuracy'])
history_combined = model_combined.fit(X_train, y_train, validation_split=0.2,
                                       epochs=50, batch_size=32, verbose=0)
print(f"BatchNorm only val_acc: {history_bn.history['val_accuracy'][-1]:.4f}, "
      f"val_loss: {history_bn.history['val_loss'][-1]:.4f}")
print(f"Combined BN+DO val_acc: {history_combined.history['val_accuracy'][-1]:.4f}, "
      f"val_loss: {history_combined.history['val_loss'][-1]:.4f}")
```

```text
BatchNorm only val_acc: 0.9406, val_loss: 0.5649
Combined BN+DO val_acc: 0.9438, val_loss: 0.3747
```

Adding dropout lowers the validation loss a lot. Compare it with exercise 2 as well: Dropout(0.3) without BatchNorm ended at 0.3526, so on this data BatchNorm adds nothing on top of dropout.

---

## Step 7: Remove BatchNorm from the middle layer (bonus)

Build an asymmetric model: BN on layers 1 and 3 but NOT on layer 2. Train it and check whether its training loss is noisier than that of the fully normalised model. Print the number of epochs in which the loss went up.

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Asymmetric BatchNorm placement")
print("=" * 60)
keras.utils.set_random_seed(42)
model_asym = keras.Sequential([
    keras.layers.Dense(256, activation='relu', input_shape=(10,)),
    keras.layers.BatchNormalization(),
    keras.layers.Dense(256, activation='relu'), # no BN here
    keras.layers.Dense(256, activation='relu'),
    keras.layers.BatchNormalization(),
    keras.layers.Dense(1,   activation='sigmoid')
])
model_asym.compile(optimizer='adam', loss='binary_crossentropy',
                   metrics=['accuracy'])
history_asym = model_asym.fit(X_train, y_train, validation_split=0.2,
                               epochs=50, batch_size=32, verbose=0)
for name, h in [('Full BN', history_bn), ('Asymmetric BN', history_asym)]:
    loss = np.array(h.history['loss'])
    print(f"{name:>13}: loss rose in {(np.diff(loss) > 0).sum()} epochs, "
          f"final val_loss = {h.history['val_loss'][-1]:.4f}")
print("(More epochs with a rising loss = noisier, less stable training)")

print("\n--- Exercise 3 complete. Move to 04_early_stopping.py ---")
```

```text
      Full BN: loss rose in 4 epochs, final val_loss = 0.5649
Asymmetric BN: loss rose in 0 epochs, final val_loss = 0.6630
(More epochs with a rising loss = noisier, less stable training)
```

Leaving one BatchNorm layer out did not make training noisier here, although the final validation loss is higher in this run. In a network of only three layers, one missing BatchNorm layer does not break the model. Putting it in every block is still the simple and consistent choice.

---

## Your completed script

At this point your file contains all the working code. If anything looks different, compare it with [solution_batch_normalisation.py](solution_batch_normalisation.py).

The solution uses the same data, models and seed and prints the same numbers. A few message lines are worded differently.

The sample outputs in this lab come from a real run of the lab code with TensorFlow 2.22 on a CPU. The seeds make your own runs repeat exactly, but another TensorFlow version or processor can change the last digits.

**Next step**

- [Exercise 4: Early Stopping](../4_early_stopping/lecture.md)
- Back to the [lesson index](../README.md)
