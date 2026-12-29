# Deeper Networks & Dropout

Deeper networks learn richer patterns, but they also memorise. This lesson shows overfitting on purpose, then reduces it with three tools: dropout, batch normalisation and early stopping.

---

## Concept: Going deeper

Adding more layers lets the network learn more complex, hierarchical patterns:

- **Layer 1** might learn low-level features (e.g. high packet rate)
- **Layer 2** might learn combinations (high rate + specific port = scan)
- **Layer 3** might learn context (that combination with long duration = scan campaign)

But deeper networks have two new problems: **overfitting** and **unstable training**.

---

## Dropout

During training, randomly "drop" (zero out) a fraction of neurons in a layer. This forces the network to not rely on any single neuron — similar to ensemble learning.

```python
keras.layers.Dropout(0.3) # randomly zero 30% of neurons each training step
```

```text
Without Dropout:             With Dropout (rate=0.3):
                             X = dropped this step

  [N1]--[N2]--[N3]            [N1]-- X --[N3]
   |  \  | \  /  |             |  \       /  |
  [N4]--[N5]--[N6]            [N4]--[N5]-- X
   |  \  | \  /  |             |  \  |       |
  [N7]--[N8]--[N9]             X --[N8]--[N9]

  All neurons active.         Different neurons dropped
  Model can become lazy.      each step -> redundancy learned.
```

- Applied **only during training** — not during inference
- Typical values: 0.2–0.5
- Reduces overfitting significantly

**Analogy:** Like training a sports team where random players sit out each practice — everyone has to learn every position.

---

## Batch normalisation

Normalises the activations within each mini-batch during training. This:

- Speeds up training (can use higher learning rates)
- Reduces sensitivity to weight initialisation
- Acts as a mild regulariser

```python
keras.layers.BatchNormalization()
```

The original design places it **between** a Dense layer and its activation. The lab uses the simpler order, after the activation, and the difference is small for most problems.

```python
keras.layers.Dense(64),
keras.layers.BatchNormalization(),
keras.layers.Activation('relu'),
```

---

## Early stopping

Instead of choosing the number of epochs manually, let Keras stop training when validation loss stops improving:

```python
early_stop = keras.callbacks.EarlyStopping(
    monitor='val_loss',
    patience=10, # stop if no improvement for 10 epochs
    restore_best_weights=True
)
model.fit(..., callbacks=[early_stop])
```

This is the most practical way to prevent overfitting without manual tuning.

---

## Class imbalance in neural networks

Security data is heavily imbalanced, often with 1% attacks or fewer. Class weights make every rare row count more during training:

```python
import numpy as np
from sklearn.utils import class_weight

weights = class_weight.compute_class_weight('balanced', classes=np.array([0, 1]), y=y_train)
model.fit(..., class_weight={0: weights[0], 1: weights[1]})
```

With `balanced`, each class is weighted by the inverse of its frequency, so missing a rare attack costs the model much more than a false alarm.

Weights do not make the model better at telling the classes apart. They move it along the same trade-off as a lower threshold. This is the network of exercise 4, scored on the 400 test rows with a threshold of 0.5:

| Training | Attacks found | False alarms | AUC |
|:--|:--|:--|:--|
| Without class weights | 31 of 48 | 8 | 0.912 |
| With class weights | 40 of 48 | 34 | 0.917 |

Your own numbers can differ a little. Seven more datasets from the same generator gave the same picture: more attacks found and more false alarms every time, and an AUC between 0.014 lower and 0.012 higher. To try it, add `class_weight` to the `fit` call of exercise 4 and score the model on `X_test`.

---

## What to notice when you run it

1. Compare the loss curves to Lesson 3.1 — does dropout help?
2. The early stopping callback — how many epochs did it actually train?
3. The lowest `val_loss` of the big network vs the small one from 3.1: does the extra size pay off?

---

## Workshop

You will deliberately overfit a large neural network to see the problem clearly, then apply three techniques one by one: dropout, batch normalisation and early stopping. Each exercise isolates one technique so you can measure its effect directly. By the end you will have a regularised model that stops training automatically at the right moment.

The labs use a synthetic binary classification dataset with 10 features and a 90/10 class imbalance, the same one as in Lesson 3.1. 5% of its rows get a random label, so a big network has noise to memorise. Import and setup code is provided in each lab, so do not modify it.

### Exercises

| # | Lecture                                                         | Lab                                         | Solution                                                                | What you do                                                     |
|:--|:----------------------------------------------------------------|:--------------------------------------------|:------------------------------------------------------------------------|:----------------------------------------------------------------|
| 1 | [Demonstrate overfitting](1_demonstrate_overfitting/lecture.md) | [Lab](1_demonstrate_overfitting/handson.md) | [Script](1_demonstrate_overfitting/solution_demonstrate_overfitting.py) | Build a large unregularised network and plot the diverging loss |
| 2 | [Add dropout](2_add_dropout/lecture.md)                         | [Lab](2_add_dropout/handson.md)             | [Script](2_add_dropout/solution_add_dropout.py)                         | Add `Dropout(0.3)` and compare validation loss with exercise 1  |
| 3 | [Batch normalisation](3_batch_normalisation/lecture.md)         | [Lab](3_batch_normalisation/handson.md)     | [Script](3_batch_normalisation/solution_batch_normalisation.py)         | Get smoother curves, then combine with dropout                  |
| 4 | [Early stopping](4_early_stopping/lecture.md)                   | [Lab](4_early_stopping/handson.md)          | [Script](4_early_stopping/solution_early_stopping.py)                   | Use the callback, patience and `restore_best_weights`           |

For each exercise, read the lecture, work through the lab, then compare your file with the solution script.

### Run an exercise

Start it in the main folder of the project, the one that holds `curriculum`:

```bash
python curriculum/stage3_neural_networks/02_dropout_regularisation/1_demonstrate_overfitting/solution_demonstrate_overfitting.py
```

### Tips

- Training 50 epochs on the large network takes about 20 seconds or more on a CPU. Exercise 2 trains five models and exercise 3 trains four, so be patient.
- Compare the models by `val_loss`. The validation set has 320 rows, so small differences in accuracy are noise.
- The seeds are fixed, so your runs repeat exactly. Another TensorFlow version or processor can change the last digits.

**Next lesson**

- [Lesson 3.3: Convolutional networks](../03_convolutional_networks/README.md), a different architecture for grid data such as images
- Back to [Stage 3](../README.md)
