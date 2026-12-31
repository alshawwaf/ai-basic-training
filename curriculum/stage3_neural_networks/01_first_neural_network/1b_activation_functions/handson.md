# Activation Functions

You send three rows through the untrained network and see what sigmoid does to the output. Then you compare the size of three networks. The code continues `01_from_numpy_to_keras.py` from the lab of the step What is a Neuron?. Plan about 10 minutes.

## Task 3: run a prediction

The last layer uses sigmoid, so every output must lie between 0 and 1, even though the weights are still random. Add this to the end of your file:

```python
print("\n" + "=" * 60)
print("TASK 3 — Run a Prediction (Forward Pass)")
print("=" * 60)

np.random.seed(0)
X_dummy = np.random.randn(3, 4).astype('float32')   # 3 rows, 4 features each
output = model.predict(X_dummy, verbose=0)

in_range = bool(np.all((output >= 0) & (output <= 1)))
print(f"Input shape:   {X_dummy.shape}")
print(f"Output shape:  {output.shape}")
print(f"Output values: {output.flatten().round(4)}")
print(f"All values between 0 and 1: {in_range}")
```

```text
Input shape:   (3, 4)
Output shape:  (3, 1)
Output values: [0.8397 0.6272 0.6728]
All values between 0 and 1: True
```

The values look like probabilities, but they mean nothing yet: nobody has trained this network. What you have proved is that the layers fit together. The three rows went in as one table, and each came out with one number.

> **Warning:** `predict` expects a table, even for a single row. A row with the shape `(4,)` must become `(1, 4)`, for example with `row.reshape(1, 4)`.

**Try it:** set the activation of the last layer to `'relu'` and run the file again. The values are no longer held below 1, so you cannot read them as probabilities. Set it back to `'sigmoid'` afterwards.

## Task 4 (bonus): compare three architectures

The function of the last layer follows from its size: one neuron gets sigmoid, every other layer gets ReLU. The loop builds three networks for ten inputs and prints how many parameters each one has.

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Architecture Comparison")
print("=" * 60)

architectures = {
    'Tiny  [10 → 4 → 1]': [4, 1],
    'Small [10 → 64 → 32 → 1]': [64, 32, 1],
    'Large [10 → 256 → 128 → 64 → 1]': [256, 128, 64, 1],
}

for name, units_list in architectures.items():
    layers = []
    for i, u in enumerate(units_list):
        act = 'sigmoid' if u == 1 else 'relu'
        if i == 0:
            layers.append(keras.layers.Dense(u, activation=act,
                                             input_shape=(10,)))
        else:
            layers.append(keras.layers.Dense(u, activation=act))
    m = keras.Sequential(layers)
    print(f"  {name:45s} → {m.count_params():>7,} params")
```

```text
  Tiny  [10 → 4 → 1]                            →      49 params
  Small [10 → 64 → 32 → 1]                      →   2,817 params
  Large [10 → 256 → 128 → 64 → 1]               →  44,033 params
```

From the small to the large network the first layer grows four times, and the parameter count grows about sixteen times. The next step, Build a Network, shows where they come from.

## Check your work

Your file is complete. Compare it with `solution_from_numpy_to_keras.py` in the Compare tab: it has the same tasks and prints the same numbers.

The outputs shown here come from a real run with TensorFlow 2.22 on a processor without a graphics card. Another version or processor can change the last digits.
