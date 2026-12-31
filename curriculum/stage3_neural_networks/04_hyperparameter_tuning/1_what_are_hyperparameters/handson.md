# What Are Hyperparameters?

You print a layer's weights before and after training, list every setting of the network, and see how much a result moves when nothing changes. Plan about 20 minutes.

## Set up the script

Create a file called `01_what_are_hyperparameters.py`. The data set is the one from the lesson First Neural Network in Keras: 2,000 rows, ten features, few attacks.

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

## Task 1: watch the weights move

Build a small network and keep a copy of its first weight table. `get_weights()` returns NumPy arrays; index 0 holds the weights, index 1 the biases.

```python
print("\n" + "=" * 60)
print("TASK 1 — Weights before and after training")
print("=" * 60)
keras.utils.set_random_seed(42)
model = keras.Sequential([
    keras.layers.Dense(8, activation='relu', input_shape=(10,)),
    keras.layers.Dense(1, activation='sigmoid')
])
model.compile(optimizer='adam', loss='binary_crossentropy',
              metrics=['accuracy'])

weights_before = model.layers[0].get_weights()[0].copy()   # shape (10, 8)
print("Layer 1 weights BEFORE training (first row):")
print(weights_before[0].round(4))
```

Train for ten epochs and compare:

```python
model.fit(X_train, y_train, epochs=10, batch_size=32, verbose=0)

weights_after = model.layers[0].get_weights()[0]
print("\nLayer 1 weights AFTER training (first row):")
print(weights_after[0].round(4))
print(f"\nWeights changed: {not np.allclose(weights_before, weights_after)}")
change = np.abs(weights_after - weights_before).mean()
print(f"Mean absolute change: {change:.4f}")
```

```text
Layer 1 weights BEFORE training (first row):
[ 0.4136  0.1878 -0.1631  0.5196 -0.4872  0.1759  0.5433 -0.3835]

Layer 1 weights AFTER training (first row):
[ 0.548   0.6148  0.0189  0.3627 -0.4231  0.1629  0.3759 -0.7637]

Weights changed: True
Mean absolute change: 0.1889
```

A larger change does not mean a better network. A learning rate that is far too high moves the weights a lot and still learns little, as the next step shows.

## Task 2: list every setting

This is the record you would store next to a model. Fill it with the values of the network from Task 1, including the defaults that Adam used without telling you.

```python
hyperparams = {
    'Architecture': {
        'n_hidden_layers': 1, 'units_layer_1': 8,
        'activation_hidden': 'relu',
        'output_units': 1, 'activation_output': 'sigmoid',
    },
    'Regularisation': {
        'dropout_rate': 0.0, 'l1_penalty': 0.0, 'l2_penalty': 0.0,
    },
    'Optimiser': {
        'optimizer': 'adam', 'learning_rate': 0.001,
        'beta_1': 0.9, 'beta_2': 0.999,
    },
    'Training': {
        'epochs': 10, 'batch_size': 32, 'validation_split': 0.0,
    }
}
```

```python
print("\n" + "=" * 60)
print("TASK 2 — Complete hyperparameter inventory")
print("=" * 60)
print(f"{'Category':>16} | {'Hyperparameter':>20} | {'Value'}")
print("-" * 52)
for category, params in hyperparams.items():
    for name, val in params.items():
        print(f"{category:>16} | {name:>20} | {val}")
    print("-" * 52)
```

You should see 15 rows in four groups.

## Task 3: two sets of settings, two results

Model A is small and learns at 0.001. Model B has two larger layers and learns at 0.01. Both train for 20 epochs, so one function can do the work:

```python
print("\n" + "=" * 60)
print("TASK 3 — Different hyperparameters, different results")
print("=" * 60)
def train_and_score(layers, learning_rate):
    keras.utils.set_random_seed(42)
    m = keras.Sequential([keras.layers.Input(shape=(10,))])
    for units in layers:
        m.add(keras.layers.Dense(units, activation='relu'))
    m.add(keras.layers.Dense(1, activation='sigmoid'))
    m.compile(optimizer=keras.optimizers.Adam(learning_rate=learning_rate),
              loss='binary_crossentropy', metrics=['accuracy'])
    m.fit(X_train, y_train, epochs=20, batch_size=32, verbose=0)
    return m.evaluate(X_test, y_test, verbose=0)[1]

acc_a = train_and_score([8], 0.001)
acc_b = train_and_score([64, 32], 0.01)
print(f"Model A (Dense(8),  lr=0.001): test accuracy = {acc_a:.4f}")
print(f"Model B (Dense(64,32), lr=0.01): test accuracy = {acc_b:.4f}")
print(f"Difference:                       {abs(acc_b - acc_a):.4f}")
```

```text
Model A (Dense(8),  lr=0.001): test accuracy = 0.9150
Model B (Dense(64,32), lr=0.01): test accuracy = 0.9425
Difference:                       0.0275
```

To judge these numbers you need a baseline. 88% of the test rows are benign, so a model that always says "benign" scores 0.88.

## Task 4 (bonus): how much is luck?

Train one network twice without setting the seed again, then twice with the same seed.

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Reproducibility with random seeds")
print("=" * 60)
def make_model_and_train():
    m = keras.Sequential([
        keras.layers.Dense(32, activation='relu', input_shape=(10,)),
        keras.layers.Dense(1, activation='sigmoid')
    ])
    m.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
    m.fit(X_train, y_train, epochs=10, batch_size=32, verbose=0)
    return m.evaluate(X_test, y_test, verbose=0)[1]
```

```python
acc1 = make_model_and_train()
acc2 = make_model_and_train()
print(f"Without seed: {acc1:.4f}, {acc2:.4f} — same? {abs(acc1 - acc2) < 0.001}")

keras.utils.set_random_seed(99)
acc3 = make_model_and_train()
keras.utils.set_random_seed(99)
acc4 = make_model_and_train()
print(f"With seed:    {acc3:.4f}, {acc4:.4f} — same? {abs(acc3 - acc4) < 0.001}")
```

```text
Without seed: 0.9375, 0.9275 — same? False
With seed:    0.9400, 0.9400 — same? True
```

The first pair differs by 0.01 with nothing changed. Treat any gain of that size as noise until you have repeated it. Both numbers still return when you start the whole script again, because it sets a seed at the top.

## Check your work

Your file is complete. Compare it with `solution_what_are_hyperparameters.py` in the Compare tab: it has the same tasks and the same settings, and it prints the same numbers. The solution writes both models of Task 3 out in full.

The outputs shown here come from a real run with TensorFlow 2.22 on a processor without a graphics card. Another version or processor can change the last digits.
