# Early Stopping

You let Keras decide when training ends, mark that moment in a chart and test how patient it should be. Plan about 15 minutes.

## Step 1: Build the network

Create `04_early_stopping.py` next to `overfit_lab.py` from the lab Demonstrate Overfitting. The network is the one from the lab Add Dropout, with a rate of 0.3.

```python
import time
import numpy as np
import matplotlib.pyplot as plt
from overfit_lab import keras, train

def build():
    keras.utils.set_random_seed(42)
    return keras.Sequential([
        keras.layers.Dense(256, activation='relu', input_shape=(10,)),
        keras.layers.Dropout(0.3),
        keras.layers.Dense(256, activation='relu'),
        keras.layers.Dropout(0.3),
        keras.layers.Dense(256, activation='relu'),
        keras.layers.Dropout(0.3),
        keras.layers.Dense(1, activation='sigmoid')
    ])
```

## Step 2: Train with the callback (Task 1)

The 200 epochs are now an upper limit. The callback watches the validation loss and ends the run after 5 epochs in a row without a new best value.

```python
stop = keras.callbacks.EarlyStopping(
    monitor='val_loss',
    patience=5,
    restore_best_weights=True,
    verbose=1
)
start = time.time()
hist = train(build(), epochs=200, callbacks=[stop])
seconds = time.time() - start

ran = len(hist['loss'])
best = int(np.argmin(hist['val_loss']))
print(f"Stopped at epoch:  {ran} of 200, val_loss {hist['val_loss'][-1]:.4f}")
print(f"Restored epoch:    {best + 1}, val_loss {hist['val_loss'][best]:.4f}")
print(f"Restored val_acc:  {hist['val_accuracy'][best]:.4f}")
```

```text
Epoch 10: early stopping
Restoring model weights from the end of the best epoch: 5.
Stopped at epoch:  10 of 200, val_loss 0.2526
Restored epoch:    5, val_loss 0.2481
Restored val_acc:  0.9344
```

The run ended at epoch 10, and the model carries the weights of epoch 5. Those are two different numbers; report both.

> **Warning:** Monitor `val_loss`, not `loss`. The training loss of a large network keeps falling while it overfits, so a callback that watches it would stop far too late.

## Step 3: Mark the moment (Task 2)

Draw the best epoch as a dot and the stop as a dashed line. Python counts from 0, so epoch 5 stands at position 4.

```python
fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(hist['loss'], label='Train loss')
ax.plot(hist['val_loss'], label='Validation loss')
ax.plot(best, hist['val_loss'][best], 'o', color='gold', markersize=10,
        label=f'Best (epoch {best + 1})')
ax.axvline(ran - 1, color='grey', linestyle='--',
           label=f'Stopped (epoch {ran})')
ax.set_xlabel('Epoch')
ax.set_ylabel('Loss')
ax.legend()
plt.savefig('lesson3_2_ex4_early_stopping.png')
plt.show()
```

## Step 4: Report what you saved (Task 3)

```python
saved = 200 - ran
print(f"Epochs saved: {saved}")
print(f"Estimated time saved: {saved * seconds / ran:.0f} s")
```

The run skipped 190 epochs. The time depends on your computer. Here it is under a few minutes; for a model that needs an hour per epoch the same setting saves days.

## Step 5: Compare patience values (Task 4, bonus)

```python
print(f"{'Patience':>8} | {'Ran':>4} | {'Best':>4} | {'Val loss':>8} | {'Val acc':>7}")
for p in [1, 5, 20]:
    es = keras.callbacks.EarlyStopping(monitor='val_loss', patience=p,
                                       restore_best_weights=True)
    h = train(build(), epochs=200, callbacks=[es])
    b = int(np.argmin(h['val_loss']))
    print(f"{p:>8} | {len(h['loss']):>4} | {b + 1:>4} | "
          f"{h['val_loss'][b]:>8.4f} | {h['val_accuracy'][b]:>7.4f}")
```

```text
Patience |  Ran | Best | Val loss | Val acc
       1 |    6 |    5 |   0.2481 |  0.9344
       5 |   10 |    5 |   0.2481 |  0.9344
      20 |   32 |   12 |   0.2443 |  0.9375
```

Patience 1 and 5 keep the same model. Patience 20 finds a slightly better epoch 12 and pays with 32 epochs instead of 10. Because the best weights come back, a long patience costs time and not quality.

## Compare with the solution

The solution writes out compiling and training each time and prints the time per epoch as well. The layers, the seed and the numbers are the same. They come from TensorFlow 2.22 on a CPU; another version or processor can change the last digits.
