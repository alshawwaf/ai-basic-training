# Batch Normalisation

You add batch normalisation to the large network, compare the curves, and then combine it with dropout. Plan about 20 minutes. The script trains four networks, which can take a few minutes on a CPU.

## Step 1: Add BatchNorm to every hidden layer (Task 1)

Create `03_batch_normalisation.py` next to `overfit_lab.py` from the lab Demonstrate Overfitting. The function `build` takes two settings: which of the three hidden layers get a normalisation layer, and the dropout rate.

```python
import numpy as np
import matplotlib.pyplot as plt
from overfit_lab import keras, train

def build(norm=(0, 1, 2), rate=0.0):
    keras.utils.set_random_seed(42)
    model = keras.Sequential()
    for i in range(3):
        shape = {'input_shape': (10,)} if i == 0 else {}
        model.add(keras.layers.Dense(256, activation='relu', **shape))
        if i in norm:
            model.add(keras.layers.BatchNormalization())
        if rate > 0:
            model.add(keras.layers.Dropout(rate))
    model.add(keras.layers.Dense(1, activation='sigmoid'))
    return model

bn = train(build())
print(f"BatchNorm: val_loss={bn['val_loss'][-1]:.4f}, "
      f"val_acc={bn['val_accuracy'][-1]:.4f}")
```

```text
BatchNorm: val_loss=0.5649, val_acc=0.9406
```

The output layer gets no normalisation. Its sigmoid must stay between 0 and 1, so that you can read it as a probability.

## Step 2: Compare the training (Task 2)

Train the same network without the normalisation layers and draw both runs.

```python
plain = train(build(norm=()))

fig, axes = plt.subplots(1, 2, figsize=(12, 4))
for ax, key in zip(axes, ['loss', 'val_loss']):
    ax.plot(plain[key], label='No BatchNorm')
    ax.plot(bn[key], label='With BatchNorm')
    ax.set_xlabel('Epoch')
    ax.set_title(key)
    ax.legend()
plt.tight_layout()
plt.savefig('lesson3_2_ex3_batchnorm.png')
plt.show()
```

A stable run seldom goes back up. Count the epochs in which the training loss rose:

```python
def report(name, h):
    loss = np.array(h['loss'])
    print(f"{name:>14}: epoch 1 {loss[0]:.4f}, epoch 3 {loss[2]:.4f}, "
          f"rose in {(np.diff(loss) > 0).sum()} epochs, "
          f"val_loss {h['val_loss'][-1]:.4f}")

report('No BatchNorm', plain)
report('With BatchNorm', bn)
```

```text
  No BatchNorm: epoch 1 0.3511, epoch 3 0.1679, rose in 12 epochs, val_loss 0.7792
With BatchNorm: epoch 1 0.5504, epoch 3 0.1360, rose in 4 epochs, val_loss 0.5649
```

BatchNorm starts with a higher loss and is ahead by epoch 3. It still overfits: its final validation loss is about twice its own best value earlier in the run.

## Step 3: Combine it with dropout (Task 3)

Each block is now `Dense, BatchNormalization, Dropout`.

```python
both = train(build(rate=0.3))
print(f"BatchNorm only:    val_loss={bn['val_loss'][-1]:.4f}, "
      f"val_acc={bn['val_accuracy'][-1]:.4f}")
print(f"BatchNorm+Dropout: val_loss={both['val_loss'][-1]:.4f}, "
      f"val_acc={both['val_accuracy'][-1]:.4f}")
```

```text
BatchNorm only:    val_loss=0.5649, val_acc=0.9406
BatchNorm+Dropout: val_loss=0.3747, val_acc=0.9438
```

Dropout does the work against overfitting. In the lab Add Dropout, `Dropout(0.3)` alone ended at 0.3526, so on this data BatchNorm adds nothing on top. Measure a combination before you call it better.

> **Warning:** Keep the order inside the block. Dropout spreads the values out during training and not during prediction. A normalisation layer directly behind it stores statistics that no longer fit when the model predicts.

## Step 4: Leave one layer out (Task 4, bonus)

Remove the normalisation from the middle layer only. Do you expect a noisier run?

```python
asym = train(build(norm=(0, 2)))
report('Full BN', bn)
report('Asymmetric BN', asym)
```

The full version rose in 4 epochs and ended at 0.5649. The version without the middle layer rose in 0 epochs and ended at 0.6630. So the run did not get noisier. In a network with three hidden layers, one missing normalisation layer makes no clear difference.

## Compare with the solution

The solution writes every model out layer by layer instead of using `build`, and it also prints a summary of the first model. The layers, the seed and the numbers are the same. They come from TensorFlow 2.22 on a CPU; another version or processor can change the last digits.
