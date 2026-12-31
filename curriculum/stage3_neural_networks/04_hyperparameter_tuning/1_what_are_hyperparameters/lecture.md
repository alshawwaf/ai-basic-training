# What Are Hyperparameters?

Two colleagues train a detector on the same data with the same script. One gets 91.5% accuracy, the other 94.3%. The difference is in the settings they chose before training started. You know their name from the lesson Cross-Validation & Overfitting: hyperparameters. Choosing them well is called tuning.

## Who sets which number

A network holds two kinds of numbers. The weights and biases are its parameters. They start as small random values, and training corrects them after every batch. You never type them in.

Hyperparameters are the settings around that process: how many layers, how big each correction is, how long to train. Training reads them and never changes them. A better value only arrives when you start a new run.

The picture shows both kinds for one small network. You make a handful of decisions on the left. Training then fills in 3,457 numbers on the right.

<div class="lecture-visual">
  <img src="/static/lecture_assets/hp_params_vs_hyperparams.png" alt="Two boxes side by side. Left: 'YOU set (hyperparameters), before model.fit()', with units=64, learning_rate=0.001, batch_size=32, epochs=20, activation='relu' and dropout_rate=0.3. Right: 'TRAINING learns (parameters), inside model.fit()', with W1 (20, 64) 1280 weights, b1 64 biases, W2 (64, 32) 2048 weights, b2 32 biases, W3 (32, 1) 32 weights and b3 1 bias.">
  <div class="vis-caption">Your settings on the left, the learned numbers on the right. The network has 20 inputs and two hidden layers, like the one in the next two steps.</div>
</div>

You can watch the difference in the lab. It prints the first row of weights before and after ten epochs. The first value moves from 0.4136 to 0.548, and the weights of that layer move by 0.19 on average. The learning rate was 0.001 before the run and is still 0.001 after it.

<div class="lecture-visual">
  <img src="/static/lecture_assets/hp_weights_before_after.png" alt="Three heat maps of the same 20 by 64 weight matrix. Left, before training: faint, small random values. Middle, after 20 epochs: many cells are clearly stronger. Right: the change of each weight.">
  <div class="vis-caption">Real weights of a first layer with 1,280 values: the random start, the result after 20 epochs, and the change that training made.</div>
</div>

## Which settings matter first

A Keras model has dozens of settings, and most of them have good defaults. These are the ones worth your time, in the order in which people usually tune them:

| Setting | What it decides | Usual range |
|:--|:--|:--|
| Learning rate | How far each correction moves the weights | 0.0001 to 0.01 |
| Batch size | How many rows are read before each correction | 32 to 512 |
| Units per layer | How much one layer can represent | 8 to 512 |
| Hidden layers | How many times the data is transformed | 1 to 5 |
| Dropout rate | How strongly memorising is held back | 0.1 to 0.5 |
| Epochs | How long training may run | Set it high, let early stopping decide |

Change one setting at a time. The lab compares a small network with a larger one that also learns ten times faster. The larger one wins by 0.0275, but three things changed at once. You cannot tell which of them helped.

## How big a difference is real?

Weights start at random values, and the rows are shuffled at random. So the same settings can give different results. In the lab, two runs without a fixed seed score 0.9375 and 0.9275. Nothing was changed between them.

This is the noise level of your experiment. A setting that "wins" by 0.01 here has shown nothing yet. Set the seed to make a run repeatable, and repeat a promising setting with several seeds before you believe it.

```python
keras.utils.set_random_seed(42)                  # Python, NumPy and TensorFlow
tf.config.experimental.enable_op_determinism()   # same run, same numbers
```

## Security angle: the settings are evidence

Picture a detector that is retrained every week. On Monday its recall is 78%, last week it was 92%. The first question is the one you know from firewall changes: what changed? Without a record of the settings, the seed and the data version, nobody can answer it or go back.

So treat a training configuration like a rule base. Keep it under version control, review changes, and store it next to every model you release. Protect it too: whoever can edit the configuration can weaken the detector without touching its code.

> **Takeaway:** Training learns the weights; you choose everything around them. Write those choices down, because they are the only way to explain or repeat a result.
