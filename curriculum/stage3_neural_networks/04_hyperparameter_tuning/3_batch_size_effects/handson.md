# Batch Size Effects

You train one network with three batch sizes and measure accuracy and time. Then you find out whether the large batches are worse or only unfinished. Plan about 15 minutes.

## Set up the script

Create a file called `03_batch_size_effects.py`. Data and network are the same as in the step Learning Rate Sensitivity. This time the learning rate stays at 0.001.

```python
import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'        # must stand before the import below

import time
import numpy as np
import tensorflow as tf
from tensorflow import keras
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

keras.utils.set_random_seed(42)                  # Python, NumPy and TensorFlow seeds
tf.config.experimental.enable_op_determinism()   # same run, same numbers
```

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
def build_model():
    """The same network, with the same start weights, in every run."""
    keras.utils.set_random_seed(42)
    m = keras.Sequential([
        keras.layers.Dense(64, activation='relu', input_shape=(20,)),
        keras.layers.Dense(32, activation='relu'),
        keras.layers.Dense(1, activation='sigmoid'),
    ])
    m.compile(optimizer=keras.optimizers.Adam(learning_rate=0.001),
              loss='binary_crossentropy', metrics=['accuracy'])
    return m
```

```python
results = {}   # batch size -> (accuracy, seconds)
```

## Task 1: 32 rows per batch

1,600 rows in batches of 32 give 50 updates per epoch, so 1,500 in 30 epochs.

```python
print("\n" + "=" * 60)
print("TASK 1 — Small batch: batch_size=32")
print("=" * 60)
model1 = build_model()
t0 = time.time()
h1 = model1.fit(X_train, y_train, epochs=EPOCHS, batch_size=32,
                validation_data=(X_val, y_val), verbose=0)
t1 = time.time() - t0
val_acc1 = h1.history['val_accuracy'][-1]
results[32] = (val_acc1, t1)
print(f"batch_size=  32 | val_accuracy: {val_acc1:.4f} | time: {t1:.1f}s")
```

```text
batch_size=  32 | val_accuracy: 0.8975 | time: 18.4s
```

Your times will differ from the ones shown here.

## Task 2: 512 rows per batch

Each epoch now has three full batches and one with the remaining 64 rows. That is 120 updates in total.

```python
print("\n" + "=" * 60)
print("TASK 2 — Large batch: batch_size=512")
print("=" * 60)
model2 = build_model()
t0 = time.time()
h2 = model2.fit(X_train, y_train, epochs=EPOCHS, batch_size=512,
                validation_data=(X_val, y_val), verbose=0)
t2 = time.time() - t0
val_acc2 = h2.history['val_accuracy'][-1]
results[512] = (val_acc2, t2)
print(f"batch_size= 512 | val_accuracy: {val_acc2:.4f} | time: {t2:.1f}s")
```

```text
batch_size= 512 | val_accuracy: 0.8150 | time: 12.3s
```

## Task 3: all rows in one batch

Use `len(X_train)` and not the number 1,600, so the code still works when the data changes. Every update now uses the exact direction, but there are only 30 updates in total.

```python
print("\n" + "=" * 60)
print("TASK 3 — Full batch: batch_size=len(X_train)")
print("=" * 60)
full_bs = len(X_train)
model3 = build_model()
t0 = time.time()
h3 = model3.fit(X_train, y_train, epochs=EPOCHS, batch_size=full_bs,
                validation_data=(X_val, y_val), verbose=0)
t3 = time.time() - t0
val_acc3 = h3.history['val_accuracy'][-1]
results[full_bs] = (val_acc3, t3)
print(f"batch_size={full_bs:>4} | val_accuracy: {val_acc3:.4f} | time: {t3:.1f}s")
```

```text
batch_size=1600 | val_accuracy: 0.7325 | time: 16.1s
```

The accuracy falls together with the number of updates: 1,500, then 120, then 30.

## Task 4 (bonus): the summary

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Summary comparison")
print("=" * 60)
print(f"\n{'Batch Size':>12} | {'Val Accuracy':>14} | {'Time (s)':>10}")
print("-" * 44)
for bs, (acc, elapsed) in sorted(results.items()):
    print(f"{bs:>12} | {acc:>14.4f} | {elapsed:>10.1f}")
```

```text
  Batch Size |   Val Accuracy |   Time (s)
--------------------------------------------
          32 |         0.8975 |       18.4
         512 |         0.8150 |       12.3
        1600 |         0.7325 |       16.1
```

Do not draw conclusions from the times. On a data set this small, most of each epoch is fixed overhead, and the full batch can even look slower than 512.

**Try it:** give the batch of 512 the same number of updates as the batch of 32. Train a new model with `batch_size=512` for 375 epochs. It reaches about 0.88 instead of 0.82: the large batch was not finished.

## Check your work

Your file is complete. Compare it with `solution_batch_size_effects.py` in the Compare tab: it has the same tasks and the same settings, and it prints the same accuracies.

The outputs shown here come from a real run with TensorFlow 2.22 on a processor without a graphics card. Another version or processor can change the last digits.
