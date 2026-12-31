# Lab: Why Dense Fails on Images

You train a Dense network on handwritten digits, count its parameters, and then scramble every image to see whether it notices. Plan about 25 minutes.

## Set up the script

Create `01_why_dense_fails_on_images.py` in a folder for this lesson and start with the imports. The seeds make every run repeat the same numbers.

```python
import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'        # must stand before the import below

import numpy as np
import matplotlib.pyplot as plt
import tensorflow as tf
from tensorflow import keras

keras.utils.set_random_seed(42)                  # Python, NumPy and TensorFlow seeds
tf.config.experimental.enable_op_determinism()   # same run, same numbers
```

Load MNIST and keep the first 6,000 training images, so that the lab stays quick without a graphics card. Then scale the pixels to 0 to 1 and lay each image out flat.

```python
(X_train, y_train), (X_test, y_test) = keras.datasets.mnist.load_data()
X_train, y_train = X_train[:6000], y_train[:6000]
X_train = X_train.astype('float32') / 255.0
X_test  = X_test.astype('float32')  / 255.0

X_train_flat = X_train.reshape(-1, 784)   # (6000, 784)
X_test_flat  = X_test.reshape(-1, 784)    # (10000, 784)
```

## Task 1: train the Dense baseline

The network has 128 neurons and ten outputs, one for each digit. You need it twice, so put it into a function.

```python
def dense_model():
    keras.utils.set_random_seed(42)
    model = keras.Sequential([
        keras.layers.Dense(128, activation='relu', input_shape=(784,)),
        keras.layers.Dense(10, activation='softmax')
    ])
    model.compile(optimizer='adam', loss='sparse_categorical_crossentropy',
                  metrics=['accuracy'])
    return model

model_dense = dense_model()
model_dense.fit(X_train_flat, y_train, epochs=3, batch_size=128,
                validation_split=0.1, verbose=1)
_, dense_acc = model_dense.evaluate(X_test_flat, y_test, verbose=0)
print(f"Dense baseline test accuracy (3 epochs): {dense_acc:.4f}")
```

```text
Dense baseline test accuracy (3 epochs): 0.9072
```

`evaluate()` returns two values, the loss and the accuracy. The `_` takes the loss, which you do not need here.

## Task 2: count the parameters

Every neuron has one weight for each input and one bias. Work out both layers and compare with Keras.

```python
model_dense.summary()
layer_1 = 784 * 128 + 128
layer_2 = 128 * 10 + 10
print(f"By hand: {layer_1:,} + {layer_2:,} = {layer_1 + layer_2:,}")
print(f"Keras:   {model_dense.count_params():,}")
```

```text
By hand: 100,480 + 1,290 = 101,770
Keras:   101,770
```

The table of `summary()` ends with 305,312 total parameters. The model is already trained, so Keras also counts the values that the Adam optimiser keeps for itself. Compare with `Trainable params`.

## Task 3: see what the network sees

Draw one image as a grid and as the flat list.

```python
fig, (left, right) = plt.subplots(1, 2, figsize=(14, 4))
left.imshow(X_train[0], cmap='gray')
left.set_title(f'28x28 image (digit: {y_train[0]})')
left.axis('off')
right.bar(range(784), X_train_flat[0], width=1.0, color='steelblue')
right.set_title('Flattened to 784 values (what Dense sees)')
right.set_xlabel('Pixel index (0-783)')
right.set_ylabel('Pixel value')
plt.tight_layout()
plt.show()
```

You can read the 5 on the left. Close the window to let the script go on.

## Task 4: shuffle the pixels (bonus)

Create one random order and apply it to every image, in training and test. What do you expect the accuracy to be?

```python
keras.utils.set_random_seed(42)
perm = np.random.permutation(784)

model_shuffled = dense_model()
model_shuffled.fit(X_train_flat[:, perm], y_train, epochs=3, batch_size=128,
                   validation_split=0.1, verbose=0)
_, shuffled_acc = model_shuffled.evaluate(X_test_flat[:, perm], y_test, verbose=0)
print(f"Dense on normal pixels:   {dense_acc:.4f}")
print(f"Dense on shuffled pixels: {shuffled_acc:.4f}")
```

```text
Dense on normal pixels:   0.9072
Dense on shuffled pixels: 0.9098
```

The difference of 0.003 is noise. With another seed the shuffled model is sometimes the lower one.

> **Warning:** Use the same `perm` for training and test images. With two different orders, a pixel means one thing in training and another in the test, and the accuracy collapses.

## Check your work

The solution under Compare builds both models in full instead of using a function, and words a few messages differently. The numbers are the same. They come from TensorFlow 2.22 on a CPU; another version can change the last digits.
