# First Neural Network in Keras

You built neurons and layers by hand in the foundations scripts. Here Keras does the same work in a few lines: you build a small network, train it on imbalanced attack data, read its loss curves and compare it with logistic regression.

**Pre-reading:** Work through the [foundations scripts](../foundations/1_basic_neuron.py) first. `pip install nnfs` gives you all they need: NumPy, and the example data of scripts 5, 6 and 8.

---

## Concept: From Scratch to Keras

In the `foundations` folder you built a neural network using only numpy — every weight multiplication, every dot product, every layer by hand. You now know what's happening under the hood.

Keras does all of that for you in a few lines. The concepts are identical.

---

## The Keras Equivalent

What you wrote in [4_layers_as_classes.py](../foundations/4_layers_as_classes.py) (from scratch):

```python
class Layer_Dense:
    def __init__(self, n_inputs, n_neurons):
        self.weights = 0.10 * np.random.randn(n_inputs, n_neurons)
        self.biases = np.zeros((1, n_neurons))
    def forward(self, inputs):
        self.output = np.dot(inputs, self.weights) + self.biases
```

In Keras:

```python
from tensorflow import keras
model = keras.Sequential([
    keras.layers.Dense(5, activation='relu', input_shape=(4,)),
    keras.layers.Dense(2, activation='softmax')
])
```

The same two layers, with the ReLU and softmax activations of scripts 5 and 6 added. Keras handles initialisation, the forward pass, and (crucially) the backward pass — backpropagation — automatically.

---

## What the Network Looks Like

An example: a network that reads pictures of digits, 8 × 8 pixels each. The network of this lesson works the same way, with 10 inputs, two hidden layers and one sigmoid output.

```text
Input layer              Hidden layer             Output layer
(64 pixel values)        (learned features)       (10 digit classes)

x1  ─┐                 ┌─ [ neuron ] ─┐         ┌─ [ 0 ] = P(digit=0)
x2  ─┤   every input   ├─ [ neuron ] ─┤  every  ├─ [ 1 ] = P(digit=1)
x3  ─┼─  connects to  ─┼─ [ neuron ] ─┼─ neuron ┼─  ...
...  ┤   every neuron  ├─ [ neuron ] ─┤  to all ├─ [ 8 ] = P(digit=8)
x64 ─┘                 └─ [ neuron ] ─┘ outputs └─ [ 9 ] = P(digit=9)

Each connection has a weight, and training adjusts all of them.
Softmax converts the outputs to probabilities that sum to 1.0.
```

---

## The Three Steps to Train Any Keras Model

```python
# 1. Define architecture
model = keras.Sequential([...])

# 2. Compile (choose loss function and optimiser)
model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])

# 3. Train
model.fit(X_train, y_train, epochs=50, batch_size=32, validation_split=0.1)
```

### Epochs

One full pass through the training data. You usually need many passes (epochs) before the model converges.

### Batch size

Training on all data at once is slow. Instead, process `batch_size` samples, compute the gradient, update weights, and repeat. Common values: 32, 64, 128.

### Optimiser: Adam

Gradient descent with adaptive learning rate — the default choice for most problems. It figures out how big each weight update should be.

### Loss function

- `binary_crossentropy` — binary classification (attack / benign)
- `categorical_crossentropy` — multi-class classification
- `mse` — regression

---

## Watching Training: Loss Curves

```python
history = model.fit(...)
plt.plot(history.history['loss'])
plt.plot(history.history['val_loss'])
```

**Good training:** Both train_loss and val_loss decrease together and converge.

**Overfitting:** val_loss stops falling and starts rising while train_loss keeps decreasing.

| Pattern               | Train loss       | Val loss   | Diagnosis                           |
|:----------------------|:-----------------|:-----------|:------------------------------------|
| Both falling together | Decreasing       | Decreasing | Healthy — model is learning         |
| Diverging             | Still decreasing | Rising     | Overfitting — stop training earlier |

- **loss decreasing** — model is learning
- **val_loss increasing while loss decreases** — overfitting, stop training earlier

---

## What to Notice When You Run It

1. The `model.summary()` output — count the total parameters
2. The training progress — watch loss decrease each epoch
3. The loss curves — does val_loss track train_loss or diverge?
4. Test AUC vs the logistic regression baseline in exercise 4: is the network worth it?

---

## Workshop: Your First Neural Network in Keras

You will bridge the gap between the NumPy foundations you built by hand and a full Keras neural network. Starting from how a `Dense` layer maps directly to matrix multiplication, you will build, compile, and train a neural network on a binary classification problem, evaluate it properly, and compare it to a logistic regression baseline. By the end you will know exactly what each Keras API call is doing and why.

This workshop uses a synthetic binary classification dataset with class imbalance (90/10, with 5% of the rows given a random label, so about 12% are labelled as attacks), chosen to mirror the conditions you encounter in real network security data.

Read each lecture, do its lab, then compare your script with the solution.

| # | Exercise | What it covers | Read | Do | Check |
|:--|:--|:--|:--|:--|:--|
| 1 | **From NumPy to Keras** | Dense layer = matrix multiply + bias + activation | [Lecture](1_from_numpy_to_keras/lecture.md) | [Lab](1_from_numpy_to_keras/handson.md) | [Solution](1_from_numpy_to_keras/solution_from_numpy_to_keras.py) |
| 2 | **Build the Network** | Choose layers, activations, output shape | [Lecture](2_build_the_network/lecture.md) | [Lab](2_build_the_network/handson.md) | [Solution](2_build_the_network/solution_build_the_network.py) |
| 3 | **Compile and Train** | model.fit(), history object, training curves | [Lecture](3_compile_and_train/lecture.md) | [Lab](3_compile_and_train/handson.md) | [Solution](3_compile_and_train/solution_compile_and_train.py) |
| 4 | **Evaluate and Improve** | model.evaluate(), classification report, LR baseline | [Lecture](4_evaluate_and_improve/lecture.md) | [Lab](4_evaluate_and_improve/handson.md) | [Solution](4_evaluate_and_improve/solution_evaluate_and_improve.py) |

### Run a solution

Start it in the main folder of the project, the one that holds `curriculum`:

```bash
python curriculum/stage3_neural_networks/01_first_neural_network/1_from_numpy_to_keras/solution_from_numpy_to_keras.py
```

### Tips

- If TensorFlow is not installed: `pip install tensorflow`
- The first import of TensorFlow/Keras takes 5-10 seconds — this is normal
- Keras prints verbose GPU/CPU info at startup — you can safely ignore it
- Keras prints a warning about `input_shape` on the first layer. The code still works, so you can ignore it
- Every script sets its seeds, so two runs on your PC print the same numbers. Another TensorFlow version or processor can change the last digits

---

## Where next

- **Next lesson:** [Lesson 3.2: Deeper Networks, Dropout & Batch Normalisation](../02_dropout_regularisation/README.md)
- **Stage index:** [Stage 3: Neural networks](../README.md)
