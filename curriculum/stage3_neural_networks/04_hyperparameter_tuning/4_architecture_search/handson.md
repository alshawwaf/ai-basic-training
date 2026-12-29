# Lab -- Exercise 4: Architecture Search

> **How to use this page:** Read the [lecture](lecture.md) first. Then follow each step in order and write the code into your script file as you go. By the final step you have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `04_architecture_search.py` in this folder.

---

## Step 2: Add the imports

Add these imports to the top of your file:

```python
import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'   # set before importing tensorflow: fewer differences between PCs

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

---

## Step 3: Set up the dataset and the model builder

`build_model` takes the width and the depth as arguments, so the loop can create any architecture in the grid:

```python
X, y = make_classification(n_samples=2000, n_features=20, n_informative=10,
                            n_redundant=5, n_clusters_per_class=4,
                            random_state=42)
X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=42)
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_val   = scaler.transform(X_val)

EPOCHS = 30

def build_model(units, depth):
    """Build a model with `depth` hidden layers each containing `units` neurons."""
    keras.utils.set_random_seed(42)
    m = keras.Sequential()
    m.add(keras.layers.Input(shape=(20,)))
    for _ in range(depth):
        m.add(keras.layers.Dense(units, activation='relu'))
    m.add(keras.layers.Dense(1, activation='sigmoid'))
    m.compile(
        optimizer=keras.optimizers.Adam(learning_rate=0.001),
        loss='binary_crossentropy',
        metrics=['accuracy'],
    )
    return m
```

---

## Step 4: Define the search space

Three widths and three depths give 9 combinations:

```python
units_options = [32, 64, 128]
depth_options = [1, 2, 3]
print(f"Total combinations: {len(units_options) * len(depth_options)}")
```

---

## Step 5: Run the grid search

Loop over both lists. For each combination, build a fresh model, train it, and record the validation accuracy and the parameter count.

```python
results = []
for depth in depth_options:
    for units in units_options:
        model = build_model(units, depth)
        model.fit(X_train, y_train, epochs=EPOCHS, batch_size=64,
                  validation_data=(X_val, y_val), verbose=0)
        _, val_acc = model.evaluate(X_val, y_val, verbose=0)
        n_params = model.count_params()
        results.append({
            'units': units,
            'depth': depth,
            'val_acc': round(val_acc, 4),
            'params': n_params
        })
        print(f"  units={units:>3}, depth={depth} | "
              f"val_acc={val_acc:.4f} | params={n_params:,}")
```

```text
Total combinations: 9
  units= 32, depth=1 | val_acc=0.8475 | params=705
  units= 64, depth=1 | val_acc=0.8600 | params=1,409
  units=128, depth=1 | val_acc=0.8750 | params=2,817
  units= 32, depth=2 | val_acc=0.8725 | params=1,761
  units= 64, depth=2 | val_acc=0.8825 | params=5,569
  units=128, depth=2 | val_acc=0.8875 | params=19,329
  units= 32, depth=3 | val_acc=0.8500 | params=2,817
  units= 64, depth=3 | val_acc=0.8775 | params=9,729
  units=128, depth=3 | val_acc=0.8900 | params=35,841
```

---

## Step 6: Print the results table

Convert `results` to a DataFrame and sort it by accuracy:

```python
df = pd.DataFrame(results).sort_values('val_acc', ascending=False)
print(df.to_string(index=False))
```

Run your file. You should see:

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

---

## Step 7: Identify the winner (bonus)

After sorting, the best architecture is the first row:

```python
best = df.iloc[0]
print(f"Best architecture: units={int(best['units'])}, depth={int(best['depth'])}, "
      f"val_accuracy={best['val_acc']:.4f}")

print("\n--- Exercise 4 complete. Workshop finished! Open solution_architecture_search.py to compare. ---")
```

```text
Best architecture: units=128, depth=3, val_accuracy=0.8900
```

Read the whole table, not just the first row. The smallest network is last, and widening it from 32 to 128 units helps at every depth, so more capacity helps at first. After that the gains are tiny: 64 units with 2 layers is 0.0075 behind the winner, which is 3 of the 400 validation rows, with 5,569 parameters instead of 35,841. On six more datasets from this generator (`random_state` 0 to 5), 32 units with 1 layer came last on four of them, and the winner kept changing. In practice you would pick the smaller network.

Read the 0.8900 with care too. These 400 rows chose the winner, so its score on them is a little too good. For a fair number, keep a third set of rows out of the search and score only the winner on it, once.

---

## Your completed script

At this point your file contains all the working code. If anything looks different, compare it with [solution_architecture_search.py](solution_architecture_search.py).

The solution uses the same data, models and seed and prints the same numbers. A few message lines are worded differently.

The sample outputs in this lab come from a real run of the lab code with TensorFlow 2.22 on a CPU. The seeds make your own runs repeat exactly, but another TensorFlow version or processor can change the last digits.

**Next step**

- Back to the [lesson index](../README.md)
