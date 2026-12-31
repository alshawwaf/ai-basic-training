# What is a Neuron?

You build a network of nine neurons in Keras and check by hand how many numbers it can learn. This is the first half of the script; the lab of the next step, Activation Functions, adds the second half. Plan about 10 minutes.

## Set up the project

Activate your virtual environment and install the libraries for this stage. You need this only once:

```bash
pip install tensorflow nnfs numpy pandas scikit-learn matplotlib
```

Create a file called `01_from_numpy_to_keras.py` and start it with the imports. The seed lines make every run on your PC print the same numbers.

```python
import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'        # must stand before the import below

import numpy as np
import tensorflow as tf
from tensorflow import keras

keras.utils.set_random_seed(42)                  # Python, NumPy and TensorFlow seeds
tf.config.experimental.enable_op_determinism()   # same run, same numbers
```

The first import of TensorFlow takes several seconds and prints a few lines about your processor. You can ignore them.

> **Tip:** Would you like to see the arithmetic without Keras first? The folder `curriculum/stage3_neural_networks/foundations` has eight short NumPy scripts, from one neuron to a full forward pass.

## Task 1: build the model

The first layer has 8 neurons that each read 4 inputs. The second has one neuron that reads the 8 results. `summary()` prints the layers with their sizes.

```python
print("\n" + "=" * 60)
print("TASK 1 — Build the Model")
print("=" * 60)

keras.utils.set_random_seed(42)
model = keras.Sequential([
    keras.layers.Dense(8, activation='relu', input_shape=(4,)),
    keras.layers.Dense(1, activation='sigmoid')
])
model.summary()
```

Run the file with `python 01_from_numpy_to_keras.py`. The table ends with these figures:

```text
│ dense (Dense)                   │ (None, 8)              │            40 │
│ dense_1 (Dense)                 │ (None, 1)              │             9 │
 Total params: 49 (196.00 B)
```

`None` stands for the number of rows, which is open until data arrives. Keras also prints a warning about `input_shape`; the code still works. Without `input_shape` Keras cannot create the weights, and the summary shows no parameter counts.

## Task 2: count the parameters yourself

Each neuron has one weight for each input and one bias. So a layer has `inputs × neurons + neurons` parameters.

```python
print("\n" + "=" * 60)
print("TASK 2 — Manual Parameter Count")
print("=" * 60)

layer1_params = (4 * 8) + 8   # 32 weights + 8 biases
layer2_params = (8 * 1) + 1   # 8 weights + 1 bias
print(f"Layer 1 (Dense 8):  (4 x 8) + 8 = {layer1_params}")
print(f"Layer 2 (Dense 1):  (8 x 1) + 1 = {layer2_params}")

total_manual = layer1_params + layer2_params
total_keras = model.count_params()
print(f"Total (manual): {total_manual}")
print(f"Total (Keras):  {total_keras}")
print(f"Match: {total_manual == total_keras}")
```

```text
Layer 1 (Dense 8):  (4 x 8) + 8 = 40
Layer 2 (Dense 1):  (8 x 1) + 1 = 9
Total (manual): 49
Total (Keras):  49
Match: True
```

`Dense(8)` has 8 neurons but 40 parameters. The count depends on the inputs as much as on the neurons.

## Check your work

Your script now covers Tasks 1 and 2 of `solution_from_numpy_to_keras.py`, which you find in the Compare tab. Keep the file: you add Tasks 3 and 4 in the next step.

**Try it:** change the first layer to 16 neurons and predict the new total before you run it. (The answer is 97.)
