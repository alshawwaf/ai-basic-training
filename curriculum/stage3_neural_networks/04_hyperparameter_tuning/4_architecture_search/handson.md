# Architecture Search

You train nine networks of different width and depth in one loop, sort the results and decide which one you would use. The loop takes a few minutes, up to seven on a slow PC. Plan about 20 minutes in total.

## Set up the script

Create a file called `04_architecture_search.py`. The data set is the one from the last two steps.

```python
import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'        # must stand before the import below

import numpy as np
import pandas as pd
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

This time the builder takes the width and the depth as arguments. The `Input` layer tells Keras the shape at once, so `count_params()` works before any training.

```python
def build_model(units, depth):
    """`depth` hidden layers with `units` neurons each."""
    keras.utils.set_random_seed(42)
    m = keras.Sequential()
    m.add(keras.layers.Input(shape=(20,)))
    for _ in range(depth):
        m.add(keras.layers.Dense(units, activation='relu'))
    m.add(keras.layers.Dense(1, activation='sigmoid'))
    m.compile(optimizer=keras.optimizers.Adam(learning_rate=0.001),
              loss='binary_crossentropy', metrics=['accuracy'])
    return m
```

## Task 1: define the search space

```python
print("\n" + "=" * 60)
print("TASK 1 — Define the search space")
print("=" * 60)
units_options = [32, 64, 128]
depth_options = [1, 2, 3]
print(f"Units options: {units_options}")
print(f"Depth options: {depth_options}")
print(f"Total combinations: {len(units_options) * len(depth_options)}")
```

## Task 2: run the grid search

Each round builds a new network, trains it and stores one row. Keep `verbose=0`, or nine progress logs will hide the result.

```python
print("\n" + "=" * 60)
print("TASK 2 — Run the grid search")
print("=" * 60)
results = []
for depth in depth_options:
    for units in units_options:
        model = build_model(units, depth)
        model.fit(X_train, y_train, epochs=EPOCHS, batch_size=64,
                  validation_data=(X_val, y_val), verbose=0)
        _, val_acc = model.evaluate(X_val, y_val, verbose=0)
        n_params = model.count_params()
        results.append({'units': units, 'depth': depth,
                        'val_acc': round(val_acc, 4), 'params': n_params})
        print(f"  units={units:>3}, depth={depth} | "
              f"val_acc={val_acc:.4f} | params={n_params:,}")
```

If every row shows the same accuracy, `build_model` ignores its arguments.

## Task 3: sort the results

```python
print("\n" + "=" * 60)
print("TASK 3 — Print results table")
print("=" * 60)
df = pd.DataFrame(results).sort_values('val_acc', ascending=False)
print(df.to_string(index=False))
```

```text
 units  depth  val_acc  params
   128      3   0.8900   35841
   128      2   0.8875   19329
    64      2   0.8825    5569
    64      3   0.8775    9729
   128      1   0.8750    2817
    32      2   0.8725    1761
    64      1   0.8600    1409
    32      3   0.8500    2817
    32      1   0.8475     705
```

## Task 4 (bonus): name the winner

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Identify the winner")
print("=" * 60)
best = df.iloc[0]
print(f"Best architecture: units={int(best['units'])}, "
      f"depth={int(best['depth'])}, val_accuracy={best['val_acc']:.4f}")
print(f"Parameter count:   {int(best['params']):,}")
```

```text
Best architecture: units=128, depth=3, val_accuracy=0.8900
Parameter count:   35,841
```

Now look at the third row. 64 units with two layers are 0.0075 behind, which is 3 of the 400 validation rows, and need 5,569 parameters. For a detector that has to answer quickly, that is the better choice.

Be careful with the 0.8900 itself. These 400 rows chose the winner, so its score on them is a little too good. In a real project, keep a third set of rows out of the search and score only your final choice on it.

**Try it:** change `random_state` in `make_classification` to 0 and run the search again. Does the same network win?

## Check your work

Your file is complete. Compare it with `solution_architecture_search.py` in the Compare tab: it has the same tasks and the same settings, and it prints the same numbers.

The outputs shown here come from a real run with TensorFlow 2.22 on a processor without a graphics card. Another version or processor can change the last digits.
