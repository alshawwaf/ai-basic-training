# Lab -- Exercise 3: Batch Size Effects

> **How to use this page:** Read the [lecture](lecture.md) first. Then follow each step in order and write the code into your script file as you go. By the final step you have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `03_batch_size_effects.py` in this folder.

---

## Step 2: Add the imports

Add these imports to the top of your file:

```python
import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'   # set before importing tensorflow: fewer differences between PCs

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

---

## Step 3: Set up the dataset and the model builder

The data and the network stay the same in every run, so only the batch size changes. Add this after the imports:

```python
X, y = make_classification(n_samples=2000, n_features=20, n_informative=10,
                            n_redundant=5, n_clusters_per_class=4,
                            random_state=42)
X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=42)
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_val   = scaler.transform(X_val)

EPOCHS = 30
results = {}   # batch size -> (accuracy, seconds)

def build_model():
    """Build and compile a fresh model (same architecture every time)."""
    keras.utils.set_random_seed(42)
    m = keras.Sequential([
        keras.layers.Dense(64, activation='relu', input_shape=(20,)),
        keras.layers.Dense(32, activation='relu'),
        keras.layers.Dense(1,  activation='sigmoid'),
    ])
    m.compile(
        optimizer=keras.optimizers.Adam(learning_rate=0.001),
        loss='binary_crossentropy',
        metrics=['accuracy'],
    )
    return m
```

---

## Step 4: Small batch: batch_size=32

Build a fresh model, record the start time, and train with 32 samples per update. This gives 50 updates per epoch.

```python
model1 = build_model()
t0 = time.time()
h1 = model1.fit(X_train, y_train, epochs=EPOCHS,
                batch_size=32, validation_data=(X_val, y_val), verbose=0)
t1 = time.time() - t0
val_acc1 = h1.history['val_accuracy'][-1]
results[32] = (val_acc1, t1)
print(f"batch_size=  32 | val_accuracy: {val_acc1:.4f} | time: {t1:.1f}s")
```

Run your file. You should see this, with your own times:

```text
batch_size=  32 | val_accuracy: 0.8975 | time: 18.4s
```

---

## Step 5: Large batch: batch_size=512

Repeat with 512 samples per update. Each epoch now has only 3 full batches, plus one partial batch.

```python
model2 = build_model()
t0 = time.time()
h2 = model2.fit(X_train, y_train, epochs=EPOCHS,
                batch_size=512, validation_data=(X_val, y_val), verbose=0)
t2 = time.time() - t0
val_acc2 = h2.history['val_accuracy'][-1]
results[512] = (val_acc2, t2)
print(f"batch_size= 512 | val_accuracy: {val_acc2:.4f} | time: {t2:.1f}s")
```

Output:

```text
batch_size= 512 | val_accuracy: 0.8150 | time: 12.3s
```

---

## Step 6: Full batch: batch_size=len(X_train)

Use the entire training set as a single batch. Does accuracy drop? Is it noticeably faster?

```python
full_bs = len(X_train)
model3 = build_model()
t0 = time.time()
h3 = model3.fit(X_train, y_train, epochs=EPOCHS,
                batch_size=full_bs, validation_data=(X_val, y_val), verbose=0)
t3 = time.time() - t0
val_acc3 = h3.history['val_accuracy'][-1]
results[full_bs] = (val_acc3, t3)
print(f"batch_size={full_bs:>4} | val_accuracy: {val_acc3:.4f} | time: {t3:.1f}s")
```

Output:

```text
batch_size=1600 | val_accuracy: 0.7325 | time: 16.1s
```

The accuracy drops with every larger batch. The reason is the number of updates: in 30 epochs, batch size 32 makes 1,500 updates, 512 makes 120 and the full batch makes only 30. The large-batch models are not finished training yet.

---

## Step 7: Summary comparison (bonus)

Print all three results side by side:

```python
print(f"\n{'Batch Size':>12} | {'Val Accuracy':>14} | {'Time (s)':>10}")
print("-" * 44)
for bs, (acc, elapsed) in sorted(results.items()):
    print(f"{bs:>12} | {acc:>14.4f} | {elapsed:>10.1f}")

print("\n--- Exercise 3 complete. Move to 04_architecture_search.py ---")
```

```text
  Batch Size |   Val Accuracy |   Time (s)
--------------------------------------------
          32 |         0.8975 |       18.4
         512 |         0.8150 |       12.3
        1600 |         0.7325 |       16.1
```

Do not read much into the times. On a dataset this small most of the time is fixed overhead, not computation.

---

## Your completed script

At this point your file contains all the working code. If anything looks different, compare it with [solution_batch_size_effects.py](solution_batch_size_effects.py).

The solution uses the same data, models and seed and prints the same accuracies. A few message lines are worded differently.

The sample outputs in this lab come from a real run of the lab code with TensorFlow 2.22 on a CPU. The times depend on your PC and change on every run. The accuracies repeat exactly on your own PC, but another TensorFlow version or processor can change the last digits.

**Next step**

- [Exercise 4: Architecture Search](../4_architecture_search/lecture.md)
- Back to the [lesson index](../README.md)
