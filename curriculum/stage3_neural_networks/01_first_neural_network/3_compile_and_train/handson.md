# The Training Loop

You train the network for 20 epochs and watch the loss fall. The lab of the next step, Overfitting, draws the curves and continues this file. Plan about 15 minutes.

## Set up the script

Create a file called `03_compile_and_train.py`. The first part is the data set you know from the step Build a Network, with one more import for the charts:

```python
import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'        # must stand before the import below

import numpy as np
import matplotlib.pyplot as plt
import tensorflow as tf
from tensorflow import keras
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

keras.utils.set_random_seed(42)                  # Python, NumPy and TensorFlow seeds
tf.config.experimental.enable_op_determinism()   # same run, same numbers
```

```python
X, y = make_classification(
    n_samples=2000, n_features=10, n_informative=6,
    weights=[0.9, 0.1], flip_y=0.05, random_state=42
)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
scaler = StandardScaler()
X_train_s = scaler.fit_transform(X_train)
X_test_s = scaler.transform(X_test)
print(f"Training samples: {len(X_train)} | Test samples: {len(X_test)}")
```

Add the same network and compile it:

```python
keras.utils.set_random_seed(42)
model = keras.Sequential([
    keras.layers.Dense(64, activation='relu', input_shape=(X_train_s.shape[1],)),
    keras.layers.Dense(32, activation='relu'),
    keras.layers.Dense(1, activation='sigmoid')
])
model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
```

## Task 1: train for 20 epochs

`fit` runs the loop. It sets aside 20% of the training rows and measures the network on them after every epoch.

```python
print("\n" + "=" * 60)
print("TASK 1 — Train for 20 Epochs")
print("=" * 60)

history = model.fit(
    X_train_s, y_train,
    epochs=20,
    batch_size=32,
    validation_split=0.2,
    verbose=1
)
```

Keras prints two lines for each epoch. The `40/40` counts the batches: 1,280 rows divided by 32. The last epoch ends with these values (Keras prints them on one line):

```text
Epoch 20/20
40/40 - accuracy: 0.9609 - loss: 0.1285
        val_accuracy: 0.9281 - val_loss: 0.2478
```

> **Warning:** Calling `fit` a second time does not start again. It continues with the weights it has. Build the model anew when you want a fresh run.

## Task 2: read the final accuracy

`history.history` holds one list for each measure, with one value for each epoch. The index `[-1]` is the last one. If you forget `history =` in Task 1, these lists are gone.

```python
print("\n" + "=" * 60)
print("TASK 2 — Extract Final Accuracy")
print("=" * 60)

final_train_acc = history.history['accuracy'][-1]
final_val_acc = history.history['val_accuracy'][-1]
gap = final_train_acc - final_val_acc
print(f"Final train accuracy: {final_train_acc:.4f}")
print(f"Final val accuracy:   {final_val_acc:.4f}")
print(f"Overfit gap:          {gap:.4f}")
```

```text
Final train accuracy: 0.9609
Final val accuracy:   0.9281
Overfit gap:          0.0328
```

As a rule of thumb, a gap below 0.02 is harmless. Here it is 0.033: the network has begun to learn single rows. The solution prints a sentence with the same verdict.

## Check your work

Your file covers Tasks 1 and 2 of `solution_compile_and_train.py` in the Compare tab. Tasks 3 and 4 follow in the next step.

**Try it:** set `batch_size=1280` and train again. With one update per epoch the loss falls far more slowly. Set it back to 32 afterwards.
