# The Forward Pass

You make the network ready for training, then build one with three outputs and send a row through it. The code continues `02_build_the_network.py` from the lab of the step Build a Network. Plan about 10 minutes.

## Task 3: compile the model

`compile` tells Keras how to measure the error and how to correct the weights. No data is involved yet, and no weight changes. The next step, The Training Loop, explains both settings.

```python
print("\n" + "=" * 60)
print("TASK 3 — Compile the Model")
print("=" * 60)

model.compile(
    optimizer='adam',
    loss='binary_crossentropy',
    metrics=['accuracy']
)
print("Model compiled successfully.")
print(f"Optimizer: {model.optimizer.__class__.__name__}")
print(f"Loss:      {model.loss}")
```

```text
Model compiled successfully.
Optimizer: Adam
Loss:      binary_crossentropy
```

## Task 4 (bonus): a network for three classes

Suppose you want to tell three kinds of traffic apart. The hidden layers stay, and the output layer gets one neuron for each class with softmax. First the data and the model:

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — 3-Class Architecture")
print("=" * 60)

X_multi, y_multi = make_classification(
    n_samples=2000, n_features=10, n_informative=6,
    n_classes=3, n_clusters_per_class=1, random_state=42
)
print(f"Classes: {np.unique(y_multi)}  (3 classes)")

keras.utils.set_random_seed(42)
model_multi = keras.Sequential([
    keras.layers.Dense(64, activation='relu', input_shape=(10,)),
    keras.layers.Dense(32, activation='relu'),
    keras.layers.Dense(3, activation='softmax')
], name='multiclass_classifier')
model_multi.compile(
    optimizer='adam',
    loss='sparse_categorical_crossentropy',
    metrics=['accuracy']
)
model_multi.summary()
```

The output layer now has 32 × 3 + 3 = 99 parameters, and the total is 2,883. The loss changes with the output: `binary_crossentropy` fits one sigmoid neuron, `sparse_categorical_crossentropy` fits softmax with the labels 0, 1 and 2.

Now run one row forward and add up the three results:

```python
X_sample = np.random.randn(1, 10).astype('float32')
probs = model_multi.predict(X_sample, verbose=0)
print(f"\nSoftmax output: {probs.flatten()}")
print(f"Sum of probabilities: {probs.sum():.4f}  (should be 1.0)")
```

```text
Softmax output: [0.30774462 0.3107522  0.3815031 ]
Sum of probabilities: 1.0000  (should be 1.0)
```

The three shares always sum to 1. They are guesses, because this network has not been trained either.

> **Warning:** `Dense(1, activation='softmax')` is a common slip. The share of a single class is always 1, so the model would call everything an attack. One output neuron needs sigmoid.

## Check your work

Your file is complete. Compare it with `solution_build_the_network.py` in the Compare tab: it has the same tasks and prints the same numbers.

The outputs shown here come from a real run with TensorFlow 2.22 on a processor without a graphics card. Another version or processor can change the last digits.
