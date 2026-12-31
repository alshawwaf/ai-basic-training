# Lab: Conv2D and MaxPooling

You build one convolution and one pooling layer, predict their shapes and parameters, and check your arithmetic against Keras. Nothing is trained here. Plan about 20 minutes.

## Set up the script

Create `02_conv_and_pooling.py` with the imports from the first lab, and load the digits. Task 3 needs one of the test images.

```python
import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'        # must stand before the import below

import matplotlib.pyplot as plt
import tensorflow as tf
from tensorflow import keras

keras.utils.set_random_seed(42)
tf.config.experimental.enable_op_determinism()

(_, _), (X_test, y_test) = keras.datasets.mnist.load_data()
X_test = X_test.astype('float32') / 255.0
```

## Task 1: trace the shapes

Before you run this, write down the two output shapes. A 3 × 3 filter removes 2 from height and width, and pooling halves them.

```python
model = keras.Sequential([
    keras.layers.Conv2D(32, (3, 3), activation='relu', input_shape=(28, 28, 1)),
    keras.layers.MaxPooling2D((2, 2))
])
model.summary()
```

Keras prints a table. These are its values:

```text
conv2d (Conv2D)                (None, 26, 26, 32)     320
max_pooling2d (MaxPooling2D)   (None, 13, 13, 32)       0
Total params: 320
```

`None` stands for the number of images, which is open until you pass some in. The `1` in `input_shape` is the number of channels: one for grey, three for colour.

## Task 2: count the weights

Compare 32 filters with a Dense layer of 32 neurons on the same image.

```python
conv_params  = 3 * 3 * 1 * 32 + 32    # height x width x channels x filters + biases
dense_params = 784 * 32 + 32          # inputs x neurons + biases
print(f"Conv2D(32,(3,3)) parameters: {conv_params}")
print(f"Dense(32) parameters:        {dense_params}")
print(f"Dense uses {dense_params / conv_params:.0f}x more parameters")
print(f"Conv2D model count_params(): {model.count_params()}")
```

```text
Conv2D(32,(3,3)) parameters: 320
Dense(32) parameters:        25120
Dense uses 78x more parameters
Conv2D model count_params(): 320
```

> **Note:** 32 filters are not 32 parameters. Each filter has its nine weights and one bias, so it counts for 10. The exact ratio is 78.5; the script prints it without the decimal.

## Task 3: look at what a filter looks at

Show the first test image and print a small part of its pixels.

```python
sample = X_test[0]
plt.imshow(sample, cmap='gray')
plt.title(f'MNIST digit: {y_test[0]}')
plt.colorbar()
plt.show()

print(f"Digit label: {y_test[0]}")
print(sample[10:13, 10:16].round(2))
```

```text
Digit label: 7
[[0.   0.07 0.26 0.05 0.26 0.26]
 [0.   0.   0.   0.   0.   0.  ]
 [0.   0.   0.   0.   0.   0.  ]]
```

This is the lower side of the bar of the 7: grey pixels above, black ones below. A filter with positive weights in its top row and negative ones in its bottom row gives a positive result here. After training, some of the 32 filters look much like that.

## Task 4: try a larger filter (bonus)

Predict the output size and the parameters of a 5 × 5 filter, then check.

```python
model_5x5 = keras.Sequential([
    keras.layers.Conv2D(32, (5, 5), activation='relu', input_shape=(28, 28, 1)),
    keras.layers.MaxPooling2D((2, 2))
])
model_5x5.summary()

for k in (3, 5):
    size, params = 28 - k + 1, k * k * 1 * 32 + 32
    print(f"{k}x{k} kernel: output={size}x{size}, params={params}")
```

```text
3x3 kernel: output=26x26, params=320
5x5 kernel: output=24x24, params=832
```

The larger filter sees more at once, needs 2.6 times the parameters and leaves a smaller map.

## Check your work

The solution under Compare also prints a shape trace and a few lines of explanation. All its numbers match yours.
