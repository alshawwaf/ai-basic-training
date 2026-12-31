# Deeper Networks & Dropout

A large network learns the training data by heart if you let it. This lesson builds such a network on purpose and then tames it with three methods: dropout, batch normalisation and early stopping.

All steps use the data set of the lesson First Neural Network in Keras: 2,000 connections with ten features and about 12% attacks. 5% of the rows carry a random label, so a network that is too large has noise to memorise.

## The steps and their texts

| Step | What it answers | Read | Lab |
|:--|:--|:--|:--|
| Demonstrate Overfitting | What does too much capacity do? | [Lecture](1_demonstrate_overfitting/lecture.md) | [Lab 1](1_demonstrate_overfitting/handson.md) |
| Add Dropout | How do you stop neurons from memorising? | [Lecture](2_add_dropout/lecture.md) | [Lab 2](2_add_dropout/handson.md) |
| Batch Normalisation | How do you train faster and steadier? | [Lecture](3_batch_normalisation/lecture.md) | [Lab 3](3_batch_normalisation/handson.md) |
| Early Stopping | When does training end? | [Lecture](4_early_stopping/lecture.md) | [Lab 4](4_early_stopping/handson.md) |

## What the labs measure

All networks have three hidden layers of 256 neurons. The labs compare them by the validation loss, because 320 validation rows are too few for small differences in accuracy.

| Network | Final validation loss | Lowest validation loss |
|:--|--:|--:|
| Plain, 50 epochs | 0.779 | 0.245 at epoch 2 |
| Dropout(0.3), 50 epochs | 0.353 | 0.244 at epoch 12 |
| BatchNorm, 50 epochs | 0.565 | 0.268 at epoch 6 |
| BatchNorm and Dropout(0.3), 50 epochs | 0.375 | 0.244 at epoch 9 |
| Dropout(0.3) with early stopping, patience 5 | keeps 0.248 | 0.248 at epoch 5 |

## An extra for rare attacks: class weights

Security data often holds 1% attacks or fewer. Class weights make every rare row count more in training. With `balanced`, each class is weighted by the inverse of its share:

```python
import numpy as np
from sklearn.utils import class_weight

w = class_weight.compute_class_weight(
    'balanced', classes=np.array([0, 1]), y=y_train)
model.fit(X_train, y_train, class_weight={0: w[0], 1: w[1]})
```

The model does not get better at telling the classes apart. It moves along the same trade as with a lower threshold. This is the network of lab 4 on the 400 test rows, at a threshold of 0.5:

| Training | Attacks found | False alarms | AUC |
|:--|:--|--:|--:|
| Without class weights | 31 of 48 | 8 | 0.912 |
| With class weights | 40 of 48 | 34 | 0.917 |

## Run the labs and solutions

The labs share the file `overfit_lab.py`, which you write in the first lab. The solution of each lab stands on its own. From the main folder of the project, run:

```bash
cd curriculum/stage3_neural_networks/02_dropout_regularisation
python 1_demonstrate_overfitting/solution_demonstrate_overfitting.py
```

The second lab trains five networks and the third trains four, which can take a few minutes on a CPU. The seeds are fixed, so your runs repeat exactly. Another TensorFlow version or processor can change the last digits.

> **Takeaway:** Dropout and early stopping work against overfitting. Batch normalisation makes training faster and steadier. Judge all three by the validation loss.
