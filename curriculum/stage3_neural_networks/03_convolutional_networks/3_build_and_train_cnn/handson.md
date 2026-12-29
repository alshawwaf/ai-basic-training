# Lab -- Exercise 3: Build and Train a Full CNN on MNIST

> **How to use this page:** Read the [lecture](lecture.md) first. Then follow each step in order and write the code into your script file as you go. By the final step you have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `03_build_and_train_cnn.py` in this folder.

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

## Step 3: Load MNIST for the CNN

A CNN needs an explicit channel dimension, so the images change from (28, 28) to (28, 28, 1). The lab uses the same 6,000 training images as Exercise 1, and the Dense accuracy from that exercise is stored for comparison.

```python
(X_train, y_train), (X_test, y_test) = keras.datasets.mnist.load_data()
X_train, y_train = X_train[:6000], y_train[:6000]   # first 6,000 images keep the run short
X_train = X_train.astype('float32') / 255.0
X_test  = X_test.astype('float32')  / 255.0

# CNN needs explicit channel dimension: (28, 28) -> (28, 28, 1)
X_train = X_train[..., np.newaxis]
X_test  = X_test[..., np.newaxis]

DENSE_BASELINE_ACC = 0.907
```

---

## Step 4: Build and compile the full CNN

Build the architecture from the lecture. Compile it with the Adam optimiser and `sparse_categorical_crossentropy`, because the labels are integers.

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — Build and compile the CNN")
print("=" * 60)
keras.utils.set_random_seed(42)
model = keras.Sequential([
    keras.layers.Conv2D(32, (3,3), activation='relu', input_shape=(28,28,1)),
    keras.layers.MaxPooling2D((2,2)),
    keras.layers.Conv2D(64, (3,3), activation='relu'),
    keras.layers.MaxPooling2D((2,2)),
    keras.layers.Flatten(),
    keras.layers.Dense(128, activation='relu'),
    keras.layers.Dense(10,  activation='softmax')
])
model.compile(optimizer='adam',
              loss='sparse_categorical_crossentropy',
              metrics=['accuracy'])
model.summary()
```

The output of `model.summary()`:

```text
Model: "sequential"
┌─────────────────────────────────┬────────────────────────┬───────────────┐
│ Layer (type)                    │ Output Shape           │       Param # │
├─────────────────────────────────┼────────────────────────┼───────────────┤
│ conv2d (Conv2D)                 │ (None, 26, 26, 32)     │           320 │
├─────────────────────────────────┼────────────────────────┼───────────────┤
│ max_pooling2d (MaxPooling2D)    │ (None, 13, 13, 32)     │             0 │
├─────────────────────────────────┼────────────────────────┼───────────────┤
│ conv2d_1 (Conv2D)               │ (None, 11, 11, 64)     │        18,496 │
├─────────────────────────────────┼────────────────────────┼───────────────┤
│ max_pooling2d_1 (MaxPooling2D)  │ (None, 5, 5, 64)       │             0 │
├─────────────────────────────────┼────────────────────────┼───────────────┤
│ flatten (Flatten)               │ (None, 1600)           │             0 │
├─────────────────────────────────┼────────────────────────┼───────────────┤
│ dense (Dense)                   │ (None, 128)            │       204,928 │
├─────────────────────────────────┼────────────────────────┼───────────────┤
│ dense_1 (Dense)                 │ (None, 10)             │         1,290 │
└─────────────────────────────────┴────────────────────────┴───────────────┘
 Total params: 225,034 (879.04 KB)
 Trainable params: 225,034 (879.04 KB)
 Non-trainable params: 0 (0.00 B)
```

---

## Step 5: Train for 5 epochs and compare to Dense baseline

Train with: epochs=5, batch_size=128, validation_split=0.1. After training, evaluate on `X_test` and print the comparison with the Dense baseline:

```python
print("\n" + "=" * 60)
print("TASK 2 — Train and compare to Dense baseline")
print("=" * 60)
history = model.fit(X_train, y_train, epochs=5, batch_size=128,
                    validation_split=0.1, verbose=1)
_, cnn_acc = model.evaluate(X_test, y_test, verbose=0)
print(f"\nCNN test accuracy (5 epochs):   {cnn_acc:.4f}")
print(f"Dense baseline (3 epochs):      {DENSE_BASELINE_ACC:.4f}")
print(f"CNN improvement:                {cnn_acc - DENSE_BASELINE_ACC:+.4f}")
```

Run your file. You should see about this (your last digits may differ a little):

```text
CNN test accuracy (5 epochs):   0.9688
Dense baseline (3 epochs):      0.9070
CNN improvement:                +0.0618
```

The CNN cuts the error from about 9% to about 3%. It trains for 5 epochs and the Dense model for 3, but the extra epochs are not the reason: with other seeds the CNN was already at 0.95 or higher after 3 epochs.

---

## Step 6: Plot training curves

Create a 2-panel plot: loss (left) and accuracy (right). Each panel shows both train and validation curves.

```python
print("\n" + "=" * 60)
print("TASK 3 — Plot training curves")
print("=" * 60)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
ax1.plot(history.history['loss'],     label='Train')
ax1.plot(history.history['val_loss'], label='Val')
ax1.set_title('CNN Training Loss'), ax1.set_xlabel('Epoch')
ax1.set_ylabel('Loss'), ax1.legend(), ax1.grid(True, alpha=0.3)
ax2.plot(history.history['accuracy'],     label='Train')
ax2.plot(history.history['val_accuracy'], label='Val')
ax2.set_title('CNN Training Accuracy'), ax2.set_xlabel('Epoch')
ax2.set_ylabel('Accuracy'), ax2.legend(), ax2.grid(True, alpha=0.3)
plt.suptitle('CNN on MNIST — Training Curves')
plt.tight_layout()
plt.show()
```

---

## Step 7: Add a third Conv layer and compare (bonus)

Build: Conv(32) → Pool → Conv(64) → Pool → Conv(64) → Flatten → Dense(128) → Dense(10). Train for 5 epochs. Compare test accuracy to the 2-conv model. Note: the third conv layer has a very small spatial output, because it takes the 5×5 maps down to 3×3.

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — 3-conv-layer CNN")
print("=" * 60)
keras.utils.set_random_seed(42)
model_deep = keras.Sequential([
    keras.layers.Conv2D(32, (3,3), activation='relu', input_shape=(28,28,1)),
    keras.layers.MaxPooling2D((2,2)),
    keras.layers.Conv2D(64, (3,3), activation='relu'),
    keras.layers.MaxPooling2D((2,2)),
    keras.layers.Conv2D(64, (3,3), activation='relu'),
    keras.layers.Flatten(),
    keras.layers.Dense(128, activation='relu'),
    keras.layers.Dense(10,  activation='softmax')
])
model_deep.compile(optimizer='adam', loss='sparse_categorical_crossentropy',
                   metrics=['accuracy'])
model_deep.fit(X_train, y_train, epochs=5, batch_size=128,
               validation_split=0.1, verbose=0)
_, deep_acc = model_deep.evaluate(X_test, y_test, verbose=0)
print(f"2-conv CNN accuracy: {cnn_acc:.4f}")
print(f"3-conv CNN accuracy: {deep_acc:.4f}")

print("\n--- Exercise 3 complete. Move to 04_malware_visualisation_context.py ---")
```

```text
2-conv CNN accuracy: 0.9688
3-conv CNN accuracy: 0.9667
```

The third convolutional layer brings no gain on digits this simple. With other seeds it was sometimes level and sometimes about 0.01 worse.

---

## Your completed script

At this point your file contains all the working code. If anything looks different, compare it with [solution_build_and_train_cnn.py](solution_build_and_train_cnn.py).

The solution uses the same data, models and seed and prints the same numbers. A few message lines are worded differently.

The sample outputs in this lab come from a real run of the lab code with TensorFlow 2.22 on a CPU. The seeds keep your own runs very close to each other, but your last digits may differ a little from the ones shown here.

**Next step**

- [Exercise 4: Malware Visualisation Context](../4_malware_visualisation_context/lecture.md)
- Back to the [lesson index](../README.md)
