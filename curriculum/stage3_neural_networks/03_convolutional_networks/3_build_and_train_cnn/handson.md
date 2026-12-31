# Lab: Build and Train a CNN

You build the full CNN, train it on the same 6,000 images as the Dense network and compare the two. Plan about 30 minutes; the two training runs take one to four minutes in total.

## Set up the script

Create `03_build_and_train_cnn.py`. The imports and the scaling are the ones from the first lab.

```python
import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'        # must stand before the import below

import numpy as np
import matplotlib.pyplot as plt
import tensorflow as tf
from tensorflow import keras

keras.utils.set_random_seed(42)
tf.config.experimental.enable_op_determinism()

(X_train, y_train), (X_test, y_test) = keras.datasets.mnist.load_data()
X_train, y_train = X_train[:6000], y_train[:6000]
X_train = X_train.astype('float32') / 255.0
X_test  = X_test.astype('float32')  / 255.0
```

A CNN wants the number of channels as a last dimension. Add it, and note the score to beat.

```python
X_train = X_train[..., np.newaxis]      # (6000, 28, 28, 1)
X_test  = X_test[..., np.newaxis]       # (10000, 28, 28, 1)
DENSE_BASELINE_ACC = 0.907
```

## Task 1: build the network

Only the first layer gets an `input_shape`. The others take theirs from the layer before.

```python
keras.utils.set_random_seed(42)
model = keras.Sequential([
    keras.layers.Conv2D(32, (3, 3), activation='relu', input_shape=(28, 28, 1)),
    keras.layers.MaxPooling2D((2, 2)),
    keras.layers.Conv2D(64, (3, 3), activation='relu'),
    keras.layers.MaxPooling2D((2, 2)),
    keras.layers.Flatten(),
    keras.layers.Dense(128, activation='relu'),
    keras.layers.Dense(10, activation='softmax')
])
model.compile(optimizer='adam', loss='sparse_categorical_crossentropy',
              metrics=['accuracy'])
model.summary()
```

The loss carries `sparse` in its name because the labels are plain numbers from 0 to 9. Check the shapes and parameters:

```text
conv2d           (None, 26, 26, 32)         320
max_pooling2d    (None, 13, 13, 32)           0
conv2d_1         (None, 11, 11, 64)      18,496
max_pooling2d_1  (None, 5, 5, 64)             0
flatten          (None, 1600)                 0
dense            (None, 128)            204,928
dense_1          (None, 10)               1,290
Total params: 225,034
```

> **Warning:** Without `Flatten` the model still builds, but the last shape is `(None, 5, 5, 10)`. `fit()` then stops with a shape error.

## Task 2: train and compare

```python
history = model.fit(X_train, y_train, epochs=5, batch_size=128,
                    validation_split=0.1, verbose=1)
_, cnn_acc = model.evaluate(X_test, y_test, verbose=0)
print(f"CNN test accuracy (5 epochs):   {cnn_acc:.4f}")
print(f"Dense baseline (3 epochs):      {DENSE_BASELINE_ACC:.4f}")
print(f"CNN improvement:                {cnn_acc - DENSE_BASELINE_ACC:+.4f}")
```

```text
CNN test accuracy (5 epochs):   0.9688
Dense baseline (3 epochs):      0.9070
CNN improvement:                +0.0618
```

The accuracy differs from the baseline by six points, and the errors fall from about 9% to about 3%. The CNN had two more epochs, but they are not the reason. In runs with other seeds it had passed 0.95 after three.

## Task 3: plot the training curves

```python
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
for ax, key in zip(axes, ['loss', 'accuracy']):
    ax.plot(history.history[key], label='Train')
    ax.plot(history.history['val_' + key], label='Val')
    ax.set_title(f'CNN training {key}')
    ax.set_xlabel('Epoch')
    ax.legend()
    ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()
```

The training loss falls from about 1.0 to below 0.1, most of it in the first two epochs. The two lines in each chart should stay close together. A gap that grows would mean overfitting.

## Task 4: add a third convolution (bonus)

The maps are 5 × 5 before `Flatten`, so one more 3 × 3 filter fits and leaves 3 × 3.

```python
keras.utils.set_random_seed(42)
layers = keras.layers
model_deep = keras.Sequential([
    layers.Conv2D(32, (3, 3), activation='relu', input_shape=(28, 28, 1)),
    layers.MaxPooling2D((2, 2)),
    layers.Conv2D(64, (3, 3), activation='relu'),
    layers.MaxPooling2D((2, 2)),
    layers.Conv2D(64, (3, 3), activation='relu'),
    layers.Flatten(),
    layers.Dense(128, activation='relu'),
    layers.Dense(10, activation='softmax')
])
model_deep.compile(optimizer='adam', loss='sparse_categorical_crossentropy',
                   metrics=['accuracy'])
model_deep.fit(X_train, y_train, epochs=5, batch_size=128,
               validation_split=0.1, verbose=0)
_, deep_acc = model_deep.evaluate(X_test, y_test, verbose=0)
print(f"2-conv CNN accuracy: {cnn_acc:.4f}")
print(f"3-conv CNN accuracy: {deep_acc:.4f}")
```

```text
2-conv CNN accuracy: 0.9688
3-conv CNN accuracy: 0.9667
```

More depth does not help on digits this simple. With other seeds the third layer was level or about 0.01 worse.

## Check your work

The solution under Compare uses the same data, models and seeds. Your last digits may differ a little, because another TensorFlow version or processor rounds differently.
