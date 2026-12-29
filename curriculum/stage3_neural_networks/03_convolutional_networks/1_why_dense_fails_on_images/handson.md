# Lab -- Exercise 1: Why Dense Fails on Images — Spatial Blindness

> **How to use this page:** Read the [lecture](lecture.md) first. Then follow each step in order and write the code into your script file as you go. By the final step you have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `01_why_dense_fails_on_images.py` in this folder.

---

## Step 2: Add the imports

Add these imports to the top of your file:

```python
import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'   # set before importing tensorflow: fewer differences between PCs

import numpy as np
import matplotlib.pyplot as plt
import tensorflow as tf
from tensorflow import keras

keras.utils.set_random_seed(42)                  # Python, NumPy and TensorFlow seeds
tf.config.experimental.enable_op_determinism()   # same run, same numbers
```

---

## Step 3: Load and flatten MNIST

Load the digits, keep the first 6,000 training images so that the labs run quickly on a CPU, scale the pixels to 0-1 and make a flat 784-value copy for the Dense model:

```python
(X_train, y_train), (X_test, y_test) = keras.datasets.mnist.load_data()
X_train, y_train = X_train[:6000], y_train[:6000]   # first 6,000 images keep the run short
X_train = X_train.astype('float32') / 255.0
X_test  = X_test.astype('float32')  / 255.0

# Dense has no concept of 2D structure, so it sees 784 independent numbers
X_train_flat = X_train.reshape(-1, 784)   # (6000, 784)
X_test_flat  = X_test.reshape(-1, 784)    # (10000, 784)
```

---

## Step 4: Build the Dense baseline

Build a Dense-only model that takes flat 784-pixel input: `Dense(128, relu)` followed by `Dense(10, softmax)`, trained on `X_train_flat`.

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — Dense baseline on flattened MNIST")
print("=" * 60)
keras.utils.set_random_seed(42)
model_dense = keras.Sequential([
    keras.layers.Dense(128, activation='relu', input_shape=(784,)),
    keras.layers.Dense(10,  activation='softmax')
])
model_dense.compile(optimizer='adam',
                    loss='sparse_categorical_crossentropy',
                    metrics=['accuracy'])
model_dense.fit(X_train_flat, y_train, epochs=3, batch_size=128, verbose=1,
                validation_split=0.1)
_, dense_acc = model_dense.evaluate(X_test_flat, y_test, verbose=0)
print(f"\nDense baseline test accuracy (3 epochs): {dense_acc:.4f}")
```

Run your file. You should see:

```text
Dense baseline test accuracy (3 epochs): 0.9072
```

---

## Step 5: Count parameters in Dense baseline

Print the parameter count for the Dense model using model.summary(). Manually calculate: (784 × 128) + 128 + (128 × 10) + 10 = ? This is the "cost" of not sharing weights spatially.

```python
print("\n" + "=" * 60)
print("TASK 2 — Dense model parameter count")
print("=" * 60)
model_dense.summary()
l1 = 784 * 128 + 128
l2 = 128 * 10 + 10
print(f"\nManual calculation: {l1} + {l2} = {l1+l2} parameters")
print(f"model.count_params(): {model_dense.count_params()}")
```

Output:

```text
Manual calculation: 100480 + 1290 = 101770 parameters
model.count_params(): 101770
```

The table above these lines ends with `Total params: 305,312`. The model is already trained, so `summary()` also counts 203,542 values that the Adam optimiser keeps for itself. Compare your sum with `Trainable params: 101,770`.

---

## Step 6: Visualise a flattened image

Take the first training image (`X_train[0]`, shape 28×28). Display it as a 28×28 grid (its natural form). Also display its flattened version as a 1D bar chart.

```python
print("\n" + "=" * 60)
print("TASK 3 — Original 28×28 vs flattened 1D view")
print("=" * 60)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))
ax1.imshow(X_train[0].squeeze(), cmap='gray')
ax1.set_title('Image as 28×28 grid\n(CNN sees this — spatial structure intact)')
ax1.axis('off')
ax2.bar(range(784), X_train_flat[0], width=1, color='steelblue', alpha=0.7)
ax2.set_title('Image as 784 flat pixels\n(Dense sees this — no spatial structure)')
ax2.set_xlabel('Pixel index (0-783)')
ax2.set_ylabel('Pixel value (0-1)')
ax2.set_xlim(0, 784)
plt.tight_layout()
plt.show()
print(f"Flattened shape: {X_train_flat[0].shape}")
print("Dense learns: 'pixel 401 correlates with label 3'")
print("CNN learns: 'a horizontal edge at row 14 correlates with label 3'")
```

---

## Step 7: Shuffle pixels and test Dense accuracy (bonus)

Create a fixed pixel permutation and apply it to all images. (This completely destroys spatial structure — edges are shattered.) Retrain the Dense model on shuffled images.

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Dense model survives pixel shuffle")
print("=" * 60)
keras.utils.set_random_seed(42)
perm = np.random.permutation(784)
X_train_shuffled = X_train_flat[:, perm]
X_test_shuffled  = X_test_flat[:, perm]
keras.utils.set_random_seed(42)
model_shuffled = keras.Sequential([
    keras.layers.Dense(128, activation='relu', input_shape=(784,)),
    keras.layers.Dense(10,  activation='softmax')
])
model_shuffled.compile(optimizer='adam',
                       loss='sparse_categorical_crossentropy',
                       metrics=['accuracy'])
model_shuffled.fit(X_train_shuffled, y_train, epochs=3, batch_size=128,
                   verbose=0, validation_split=0.1)
_, shuffled_acc = model_shuffled.evaluate(X_test_shuffled, y_test, verbose=0)
print(f"Dense on normal pixels:   {dense_acc:.4f}")
print(f"Dense on shuffled pixels: {shuffled_acc:.4f}")
print("The accuracy is similar — Dense does NOT use spatial structure!")
print("A CNN loses its advantage on shuffled pixels: its filters need real neighbours.")

print("\n--- Exercise 1 complete. Move to 02_conv_and_pooling.py ---")
```

```text
Dense on normal pixels:   0.9072
Dense on shuffled pixels: 0.9098
The accuracy is similar — Dense does NOT use spatial structure!
```

The two scores differ by 0.003, which is noise. With another seed the shuffled model is sometimes the lower one.

---

## Your completed script

At this point your file contains all the working code. If anything looks different, compare it with [solution_why_dense_fails_on_images.py](solution_why_dense_fails_on_images.py).

The solution uses the same data, models and seed and prints the same numbers. A few message lines are worded differently.

The sample outputs in this lab come from a real run of the lab code with TensorFlow 2.22 on a CPU. The seeds make your own runs repeat exactly, but another TensorFlow version or processor can change the last digits.

**Next step**

- [Exercise 2: Conv2D and MaxPooling2D](../2_conv_and_pooling/lecture.md)
- Back to the [lesson index](../README.md)
