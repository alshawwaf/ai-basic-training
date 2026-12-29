# Lab -- Exercise 4: Early Stopping — Automatic Training Termination at the Best Point

> **How to use this page:** Read the [lecture](lecture.md) first. Then follow each step in order and write the code into your script file as you go. By the final step you have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `04_early_stopping.py` in this folder.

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
def build_model():
    """Returns a fresh compiled model (call this before each experiment)."""
    keras.utils.set_random_seed(42)
    m = keras.Sequential([
        keras.layers.Dense(256, activation='relu', input_shape=(10,)),
        keras.layers.Dropout(0.3),
        keras.layers.Dense(256, activation='relu'),
        keras.layers.Dropout(0.3),
        keras.layers.Dense(256, activation='relu'),
        keras.layers.Dropout(0.3),
        keras.layers.Dense(1,   activation='sigmoid')
    ])
    m.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
    return m
```

---

## Step 4: Add EarlyStopping callback

Create an EarlyStopping callback with: monitor='val_loss', patience=5, restore_best_weights=True. Pass it to model.fit() via the callbacks argument.

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — Train with EarlyStopping(patience=5)")
print("=" * 60)
early_stop = keras.callbacks.EarlyStopping(
    monitor='val_loss',
    patience=5,
    restore_best_weights=True,
    verbose=1
)
model = build_model()
history = model.fit(
    X_train, y_train,
    validation_split=0.2,
    epochs=200,
    batch_size=32,
    callbacks=[early_stop],
    verbose=0
)
actual_epochs = len(history.history['loss'])
print(f"Stopped at epoch: {actual_epochs} out of 200")
print(f"Final val_loss: {history.history['val_loss'][-1]:.4f}")
print(f"Final val_acc: {history.history['val_accuracy'][-1]:.4f}")
best = int(np.argmin(history.history['val_loss']))   # the epoch that was restored
print(f"Restored epoch: {best + 1}")
print(f"Restored val_loss: {history.history['val_loss'][best]:.4f}")
print(f"Restored val_acc: {history.history['val_accuracy'][best]:.4f}")
```

Run your file. You should see:

```text
Epoch 10: early stopping
Restoring model weights from the end of the best epoch: 5.
Stopped at epoch: 10 out of 200
Final val_loss: 0.2526
Final val_acc: 0.9281
Restored epoch: 5
Restored val_loss: 0.2481
Restored val_acc: 0.9344
```

`Final` is the last epoch that ran. `Restored` is the best epoch, and those are the weights the model keeps.

---

## Step 5: Plot loss curves showing early stop point

Plot train_loss and val_loss. Add a vertical dashed line at the epoch where training stopped. Add a marker at the minimum val_loss point.

```python
print("\n" + "=" * 60)
print("TASK 2 — Plot with early stop marker")
print("=" * 60)
best_epoch = int(np.argmin(history.history['val_loss']))
plt.figure(figsize=(10, 5))
plt.plot(history.history['loss'], label='Train loss', color='blue')
plt.plot(history.history['val_loss'], label='Val loss', color='red')
plt.axvline(actual_epochs - 1, color='green', linestyle='--',
            label=f'Early stop (epoch {actual_epochs})')
plt.scatter([best_epoch], [history.history['val_loss'][best_epoch]],
            color='gold', s=100, zorder=5, label=f'Best val_loss (epoch {best_epoch+1})')
plt.xlabel('Epoch')
plt.ylabel('Loss')
plt.title('Early Stopping — Training Halted Automatically')
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()
```

---

## Step 6: Print how many epochs actually ran

Without EarlyStopping this would have run 200 epochs. Print: epochs_scheduled, epochs_ran, epochs_saved, and time_saved_estimate. Assume each epoch takes ~0.3 seconds.

```python
print("\n" + "=" * 60)
print("TASK 3 — Training efficiency report")
print("=" * 60)
epochs_ran = len(history.history['loss'])
epochs_saved = 200 - epochs_ran
time_saved = epochs_saved * 0.3
print(f"Scheduled epochs: 200")
print(f"Epochs ran: {epochs_ran}")
print(f"Epochs saved: {epochs_saved}")
print(f"Estimated time saved: {time_saved:.1f} seconds")
print(f"(On a large dataset this could save hours of training)")
```

```text
Scheduled epochs: 200
Epochs ran: 10
Epochs saved: 190
Estimated time saved: 57.0 seconds
(On a large dataset this could save hours of training)
```

---

## Step 7: Compare patience=1, patience=5, patience=20 (bonus)

Train three models with different patience values. Record the epochs run, the best epoch, and the validation loss and accuracy at that best epoch, because those are the weights you keep. patience=1 stops very aggressively (may stop too early).

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Compare patience values")
print("=" * 60)
print(f"{'Patience':>10} | {'Epochs ran':>10} | {'Best epoch':>10} | {'Val loss':>8} | {'Val accuracy':>12}")
print("-" * 62)
for p in [1, 5, 20]:
    m = build_model()
    es = keras.callbacks.EarlyStopping(monitor='val_loss', patience=p,
                                       restore_best_weights=True)
    h = m.fit(X_train, y_train, validation_split=0.2, epochs=200,
              batch_size=32, callbacks=[es], verbose=0)
    ep = len(h.history['loss'])
    b = int(np.argmin(h.history['val_loss']))   # the epoch that was restored
    loss = h.history['val_loss'][b]
    acc = h.history['val_accuracy'][b]
    print(f"{p:>10} | {ep:>10} | {b + 1:>10} | {loss:>8.4f} | {acc:>12.4f}")
```

Output:

```text
  Patience | Epochs ran | Best epoch | Val loss | Val accuracy
--------------------------------------------------------------
         1 |          6 |          5 |   0.2481 |       0.9344
         5 |         10 |          5 |   0.2481 |       0.9344
        20 |         32 |         12 |   0.2443 |       0.9375
```

Here patience 1 and patience 5 keep the same model: epoch 5 was the best so far for both. Patience 20 waits long enough to find a slightly better epoch 12, and pays for it with 32 epochs instead of 10. On other datasets from this generator patience 5 found a better epoch than patience 1 in most cases. Because the best weights are restored, a long patience costs time, not quality.

---

## Your completed script

At this point your file contains all the working code. If anything looks different, compare it with [solution_early_stopping.py](solution_early_stopping.py).

The solution uses the same data, models and seed and prints the same numbers. A few message lines are worded differently.

The sample outputs in this lab come from a real run of the lab code with TensorFlow 2.22 on a CPU. The seeds make your own runs repeat exactly, but another TensorFlow version or processor can change the last digits.

**Next step**

- Back to the [lesson index](../README.md)
