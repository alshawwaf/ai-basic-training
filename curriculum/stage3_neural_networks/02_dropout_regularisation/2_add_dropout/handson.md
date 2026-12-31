# Add Dropout

You add dropout to the network from the first lab, compare three rates and prove that dropout is off when the model predicts. Plan about 20 minutes. The script trains five networks, which can take a few minutes on a CPU.

## Step 1: Train the baseline

Create `02_add_dropout.py` next to the file `overfit_lab.py` from the lab Demonstrate Overfitting. A small function builds the network, because you need it five times. With `rate=0` it leaves dropout out.

```python
import numpy as np
import matplotlib.pyplot as plt
from overfit_lab import keras, train, X_test

def build(rate=0.0):
    keras.utils.set_random_seed(42)
    model = keras.Sequential()
    for i in range(3):
        shape = {'input_shape': (10,)} if i == 0 else {}
        model.add(keras.layers.Dense(256, activation='relu', **shape))
        if rate > 0:
            model.add(keras.layers.Dropout(rate))
    model.add(keras.layers.Dense(1, activation='sigmoid'))
    return model

base = train(build())
print(f"No dropout: val_loss={base['val_loss'][-1]:.4f}, "
      f"val_acc={base['val_accuracy'][-1]:.4f}")
```

```text
No dropout: val_loss=0.7792, val_acc=0.9281
```

## Step 2: Add Dropout(0.3) (Task 1)

`build(0.3)` puts a dropout layer after each of the three hidden layers. In full, the model now reads `Dense, Dropout, Dense, Dropout, Dense, Dropout, Dense(1)`.

```python
model = build(0.3)
drop = train(model)
print(f"Dropout(0.3): val_loss={drop['val_loss'][-1]:.4f}, "
      f"val_acc={drop['val_accuracy'][-1]:.4f}")
print(f"Val loss improvement: {base['val_loss'][-1] - drop['val_loss'][-1]:.4f}")
```

```text
Dropout(0.3): val_loss=0.3526, val_acc=0.9281
Val loss improvement: 0.4266
```

The validation loss is less than half as high. The accuracy did not move at all, so judge this lab by the loss.

> **Warning:** Never put dropout after the output layer. It would set some of the predictions themselves to zero, and the model would learn from a wrong loss.

## Step 3: Plot the comparison (Task 2)

```python
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
for ax, key in zip(axes, ['val_loss', 'val_accuracy']):
    ax.plot(base[key], label='No dropout')
    ax.plot(drop[key], label='Dropout(0.3)')
    ax.set_xlabel('Epoch')
    ax.set_title(key)
    ax.legend()
plt.tight_layout()
plt.savefig('lesson3_2_ex2_dropout.png')
plt.show()
```

The curve with dropout still drifts upward, only much more slowly. Dropout delays overfitting. It does not end it.

## Step 4: Compare three rates (Task 3)

```python
print(f"{'Rate':>6} | {'Val accuracy':>12} | {'Val loss':>8}")
for rate in [0.1, 0.3, 0.5]:
    h = train(build(rate))
    print(f"{rate:>6.1f} | {h['val_accuracy'][-1]:>12.4f} | "
          f"{h['val_loss'][-1]:>8.4f}")
```

```text
  Rate | Val accuracy | Val loss
   0.1 |       0.9281 |   0.5228
   0.3 |       0.9281 |   0.3526
   0.5 |       0.9344 |   0.2567
```

The strongest rate wins here, because the network is far too large and can afford to lose half its neurons. On a small network the same rate can go too far. You recognise that when the training accuracy is poor as well.

## Step 5: Check the prediction (Task 4, bonus)

If dropout were active in `predict`, five calls with the same rows would give five different answers.

```python
rows = X_test[:5]
calls = [model.predict(rows, verbose=0).flatten() for _ in range(5)]
print(calls[0].round(4))
print("All identical:", all(np.allclose(calls[0], c) for c in calls[1:]))
```

The last line prints `All identical: True`. Keras switches dropout on in `fit` and off in `predict` and `evaluate`, so you never have to do it yourself.

## Compare with the solution

The solution writes every model out layer by layer instead of using `build`. The layers, the seed and the numbers are the same. They come from TensorFlow 2.22 on a CPU; another version or processor can change the last digits.
