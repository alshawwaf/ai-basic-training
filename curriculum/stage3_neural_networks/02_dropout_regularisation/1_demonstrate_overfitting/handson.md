# Demonstrate Overfitting

You train a network that is far too large for its data and measure what goes wrong. The numbers become the baseline for the next three labs. Plan about 20 minutes, most of them for typing.

## Step 1: Write the shared data file

All four labs use the data set you know from the lesson First Neural Network in Keras: 2,000 connections, ten features, about 12% attacks. Create a folder for this lesson and a file `overfit_lab.py` in it. The other labs import this file, so you type it once.

```python
import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'        # must stand before the import below

import tensorflow as tf
from tensorflow import keras
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

tf.config.experimental.enable_op_determinism()   # same run, same numbers

X, y = make_classification(
    n_samples=2000, n_features=10, n_informative=6,
    weights=[0.9, 0.1], flip_y=0.05, random_state=42
)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)
```

`flip_y=0.05` gives 5% of the rows a random label. No rule explains these rows. A network can only get them right by memorising them, and that is what you want to see.

Add one function at the end of the same file. It compiles and trains any model in the same way, so that only the layers differ between two runs.

```python
def train(model, epochs=50, callbacks=None):
    """Compile a model, train it and return the history."""
    model.compile(optimizer='adam', loss='binary_crossentropy',
                  metrics=['accuracy'])
    result = model.fit(X_train, y_train, validation_split=0.2,
                       epochs=epochs, batch_size=32,
                       callbacks=callbacks, verbose=0)
    return result.history
```

## Step 2: Train the large network (Task 1)

Create `01_demonstrate_overfitting.py` in the same folder. Three layers of 256 neurons give the network 134,657 parameters. Set the seed before you build a model, because the start weights are drawn at that moment.

```python
import numpy as np
import matplotlib.pyplot as plt
from overfit_lab import keras, train

keras.utils.set_random_seed(42)
model = keras.Sequential([
    keras.layers.Dense(256, activation='relu', input_shape=(10,)),
    keras.layers.Dense(256, activation='relu'),
    keras.layers.Dense(256, activation='relu'),
    keras.layers.Dense(1, activation='sigmoid')
])
hist = train(model)
print(f"Total parameters: {model.count_params():,}")
print(f"Train accuracy: {hist['accuracy'][-1]:.4f}")
print(f"Val accuracy:   {hist['val_accuracy'][-1]:.4f}")
```

```text
Total parameters: 134,657
Train accuracy: 1.0000
Val accuracy:   0.9281
```

Every training row is right, including the ones with a random label. Keras may print a warning about `input_shape`; you can ignore it.

> **Warning:** Keep the 256 neurons and the 50 epochs. A network with layers of 16 neurons, or a run of five epochs, hardly shows the effect.

## Step 3: Plot both curves (Task 2)

```python
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
for ax, key in zip(axes, ['loss', 'accuracy']):
    ax.plot(hist[key], label='Train')
    ax.plot(hist['val_' + key], label='Validation')
    ax.set_xlabel('Epoch')
    ax.set_title(key.capitalize())
    ax.legend()
plt.tight_layout()
plt.savefig('lesson3_2_ex1_overfitting.png')
plt.show()
```

In the left chart the two lines part almost at once. The training loss falls to nearly zero and the validation loss climbs. In the right chart the validation accuracy moves up and down between 0.87 and 0.94 and gives no clear warning.

## Step 4: Measure the gap (Task 3)

Compute the two gaps at epoch 50 and find the epoch with the lowest validation loss.

```python
acc_gap = hist['accuracy'][-1] - hist['val_accuracy'][-1]
loss_gap = hist['val_loss'][-1] - hist['loss'][-1]
best = int(np.argmin(hist['val_loss']))
print(f"Accuracy gap: {acc_gap:.4f}")
print(f"Loss gap:     {loss_gap:.4f}")
print(f"Lowest val loss: {hist['val_loss'][best]:.4f} at epoch {best + 1}")
```

```text
Accuracy gap: 0.0719
Loss gap:     0.7787
Lowest val loss: 0.2453 at epoch 2
```

The best moment came after 2 of the 50 epochs. The other 48 made the validation loss three times as high.

## Step 5: Add more depth (Task 4, bonus)

Does a deeper network help? Build one with five layers instead of three and compare the gaps.

```python
keras.utils.set_random_seed(42)
deep = keras.Sequential(
    [keras.layers.Dense(256, activation='relu', input_shape=(10,))]
    + [keras.layers.Dense(256, activation='relu') for _ in range(4)]
    + [keras.layers.Dense(1, activation='sigmoid')]
)
h5 = train(deep)
print(f"3 layers: accuracy gap {acc_gap:.4f}, loss gap {loss_gap:.4f}")
print(f"5 layers: accuracy gap {h5['accuracy'][-1] - h5['val_accuracy'][-1]:.4f}, "
      f"loss gap {h5['val_loss'][-1] - h5['loss'][-1]:.4f}")
```

```text
3 layers: accuracy gap 0.0719, loss gap 0.7787
5 layers: accuracy gap 0.0688, loss gap 1.2698
```

The accuracy gaps differ by one validation row, which is noise. The loss gap is much larger, because the deeper network is surer of its wrong answers.

## Compare with the solution

The solution writes out compiling and training for each model, uses the same seed and gets the same numbers. They come from TensorFlow 2.22 on a CPU. Another version or processor can change the last digits.
