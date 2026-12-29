# Lab -- Exercise 2: Conv2D and MaxPooling2D — Filters, Sliding Windows, Downsampling

> **How to use this page:** Read the [lecture](lecture.md) first. Then follow each step in order and write the code into your script file as you go. By the final step you have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `02_conv_and_pooling.py` in this folder.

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

## Step 3: Load the digits

Step 6 plots a test image, so load MNIST first:

```python
(X_train, y_train), (X_test, y_test) = keras.datasets.mnist.load_data()
X_train = X_train.astype('float32') / 255.0
X_test  = X_test.astype('float32')  / 255.0
```

---

## Step 4: Build Conv2D + MaxPooling2D and trace shape changes

Build a model with just `Conv2D(32, (3,3), relu)` on an input of shape (28, 28, 1), followed by `MaxPooling2D((2,2))`.

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — Conv2D + MaxPooling2D shape trace")
print("=" * 60)
model = keras.Sequential([
    keras.layers.Conv2D(32, (3,3), activation='relu', input_shape=(28,28,1)),
    keras.layers.MaxPooling2D((2,2))
])
model.summary()
print("\nShape trace:")
print(f"  Input:         (None, 28, 28, 1)")
print(f"  After Conv2D:  (None, 26, 26, 32)  <- (28-3+1)=26 per filter, 32 filters")
print(f"  After MaxPool: (None, 13, 13, 32)  <- 26/2=13 after 2×2 pooling")
```

Run your file. You should see:

```text
Model: "sequential"
┌─────────────────────────────────┬────────────────────────┬───────────────┐
│ Layer (type)                    │ Output Shape           │       Param # │
├─────────────────────────────────┼────────────────────────┼───────────────┤
│ conv2d (Conv2D)                 │ (None, 26, 26, 32)     │           320 │
├─────────────────────────────────┼────────────────────────┼───────────────┤
│ max_pooling2d (MaxPooling2D)    │ (None, 13, 13, 32)     │             0 │
└─────────────────────────────────┴────────────────────────┴───────────────┘
 Total params: 320 (1.25 KB)
 Trainable params: 320 (1.25 KB)
 Non-trainable params: 0 (0.00 B)
```

---

## Step 5: Compare parameter count: Conv2D vs Dense equivalent

A `Dense(32)` layer on the flattened 28×28 image would need 784 × 32 + 32 = 25,120 parameters. Work out how many our `Conv2D(32,(3,3))` needs:

```python
print("\n" + "=" * 60)
print("TASK 2 — Conv2D vs Dense parameter count")
print("=" * 60)
conv_params = 3 * 3 * 1 * 32 + 32 # kernel_h × kernel_w × in_channels × filters + biases
dense_params = 784 * 32 + 32 # flat_input × units + biases
print(f"Conv2D(32,(3,3)) parameters: {conv_params}")
print(f"Dense(32) parameters:        {dense_params}")
print(f"Dense uses {dense_params/conv_params:.0f}× more parameters!")
print(f"Conv2D model count_params(): {model.count_params()}")
```

Output:

```text
Conv2D(32,(3,3)) parameters: 320
Dense(32) parameters:        25120
Dense uses 78× more parameters!
Conv2D model count_params(): 320
```

---

## Step 6: Visualise one input image and describe what a filter looks for

Display the first MNIST test image. Print its pixel values for rows 10-12, columns 10-15 to show a region. Explain conceptually what a 3×3 filter "looks for" when it slides over this region.

```python
print("\n" + "=" * 60)
print("TASK 3 — Visualise image and describe filter purpose")
print("=" * 60)
sample = X_test[0].squeeze()
plt.figure(figsize=(6, 6))
plt.imshow(sample, cmap='gray')
plt.title(f'MNIST Digit: {y_test[0]}')
plt.colorbar()
plt.tight_layout()
plt.show()
print(f"Digit label: {y_test[0]}")
print(f"Pixel values at rows 10-12, cols 10-15:")
print(sample[10:13, 10:16].round(2))
print()
print("A 3×3 filter slides over this image looking for local patterns.")
print("One filter might detect vertical edges: [dark | bright]")
print("Another might detect corners: [dark dark | dark bright]")
print("These filters are LEARNED from the training data — not hand-coded.")
```

```text
Digit label: 7
Pixel values at rows 10-12, cols 10-15:
[[0.   0.07 0.26 0.05 0.26 0.26]
 [0.   0.   0.   0.   0.   0.  ]
 [0.   0.   0.   0.   0.   0.  ]]
```

---

## Step 7: Change kernel size from (3,3) to (5,5) (bonus)

Build a new model with Conv2D(32, (5,5)) instead of (3,3). Call model.summary() and compare the parameter count, which should increase, and the output size, which should shrink.

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Compare kernel size (3,3) vs (5,5)")
print("=" * 60)
model_5x5 = keras.Sequential([
    keras.layers.Conv2D(32, (5,5), activation='relu', input_shape=(28,28,1)),
    keras.layers.MaxPooling2D((2,2))
])
model_5x5.summary()
params_3x3 = 3*3*1*32 + 32
params_5x5 = 5*5*1*32 + 32
out_3x3 = 28 - 3 + 1
out_5x5 = 28 - 5 + 1
print(f"\n3×3 kernel: output={out_3x3}×{out_3x3}, params={params_3x3}")
print(f"5×5 kernel: output={out_5x5}×{out_5x5}, params={params_5x5}")
print(f"Larger kernel → fewer output positions, more parameters per filter")
```

Output:

```text
3×3 kernel: output=26×26, params=320
5×5 kernel: output=24×24, params=832
Larger kernel → fewer output positions, more parameters per filter
```

---

## Your completed script

At this point your file contains all the working code. If anything looks different, compare it with [solution_conv_and_pooling.py](solution_conv_and_pooling.py).

The solution uses the same data, models and seed and prints the same numbers. A few message lines are worded differently.

The sample outputs in this lab come from a real run of the lab code with TensorFlow 2.22 on a CPU. The seeds make your own runs repeat exactly, but another TensorFlow version or processor can change the last digits.

**Next step**

- [Exercise 3: Build and Train a CNN](../3_build_and_train_cnn/lecture.md)
- Back to the [lesson index](../README.md)
