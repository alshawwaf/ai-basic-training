# Build a Network

You create the data set for the rest of this lesson and build the network that will learn it. The lab of the next step, The Forward Pass, continues this file. Plan about 15 minutes.

## Create the data set

Create a file called `02_build_the_network.py`. Start with the imports:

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

The data is synthetic: 2,000 rows with ten features, 10% of them attacks. `flip_y=0.05` gives 5% of the rows a random label, because real labels contain mistakes too. About 12% end up marked as attacks.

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
print(f"Input features: {X_train_s.shape[1]}")
```

```text
Training samples: 1600 | Test samples: 400
Input features: 10
```

The scaler learns its mean and spread from the training rows only. `fit_transform` on the test rows would leak information from the final exam. The scaled tables get names of their own, ending in `_s`. From here on you feed the network only these.

`stratify=y` keeps the share of attacks equal in both parts. Without it, the 400 test rows could hold clearly more or fewer attacks by chance.

## Task 1: build the binary classifier

Two hidden layers with ReLU, one output neuron with sigmoid. The input size comes from the data (`X_train_s.shape[1]`), so the code still fits if you add a feature later:

```python
print("\n" + "=" * 60)
print("TASK 1 — Build the Binary Classifier")
print("=" * 60)

keras.utils.set_random_seed(42)
model = keras.Sequential([
    keras.layers.Dense(64, activation='relu', input_shape=(X_train_s.shape[1],)),
    keras.layers.Dense(32, activation='relu'),
    keras.layers.Dense(1, activation='sigmoid')
], name='binary_classifier')
model.summary()
```

The summary lists 704, 2,080 and 33 parameters, and a total of 2,817.

## Task 2: break down the parameter count

Check these figures with the formula `inputs × neurons + neurons`. The inputs of a layer are the neurons of the layer before it.

```python
print("\n" + "=" * 60)
print("TASK 2 — Parameter Count Breakdown")
print("=" * 60)

l1 = (10 * 64) + 64
l2 = (64 * 32) + 32
l3 = (32 * 1) + 1
print(f"Dense(64): (10 x 64) + 64 = {l1}")
print(f"Dense(32): (64 x 32) + 32 = {l2}")
print(f"Dense(1):  (32 x 1)  + 1  = {l3}")

total_manual = l1 + l2 + l3
total_keras = model.count_params()
print(f"Total (manual): {total_manual}")
print(f"Total (Keras):  {total_keras}")
print(f"Match: {total_manual == total_keras}")
```

```text
Dense(64): (10 x 64) + 64 = 704
Dense(32): (64 x 32) + 32 = 2080
Dense(1):  (32 x 1)  + 1  = 33
Total (manual): 2817
Total (Keras):  2817
Match: True
```

## Check your work

Your file now covers the data set and Tasks 1 and 2 of `solution_build_the_network.py` in the Compare tab. Tasks 3 and 4 follow in the next step.

**Try it:** the total is dominated by the middle layer. Swap 64 and 32 and predict whether the count goes up or down. (It falls to 2,529.)
