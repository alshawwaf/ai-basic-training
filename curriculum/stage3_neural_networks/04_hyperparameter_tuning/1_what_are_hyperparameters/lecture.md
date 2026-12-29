# What Are Hyperparameters?

> **How to use this page:** Read this page first, then open the [lab](handson.md). The finished script is [solution_what_are_hyperparameters.py](solution_what_are_hyperparameters.py).

---

## What you will learn

- The distinction between model parameters (weights that change during training) and hyperparameters (settings that you control)
- How to inspect actual weight values before and after training
- What a complete hyperparameter inventory looks like for a Keras model
- Why setting random seeds is important for reproducible experiments

---

## Concept: Parameters vs hyperparameters

**Parameters** (also called weights or model weights):

- Stored inside the model in `layer.weights`
- Start as small random numbers
- Updated every batch by the optimizer (gradient descent)
- You do NOT set these — training adjusts them automatically

**Hyperparameters**:

- Set by YOU before any training happens
- Cannot be learned by gradient descent — they define the training process
- Wrong choices → slow convergence, failure to train, or overfitting

```text
You set (hyperparameters):
  Dense(64)            64 units
  activation='relu'    relu activation
  lr = 0.001           learning rate
  epochs = 20          how long to train
  batch_size = 32      how many samples per gradient update

Training learns (parameters), with 10 input features:
  Layer 1 weights: shape (10, 64) = 640 values
  Layer 1 biases:  shape (64,)    = 64 values
  Layer 2 weights: ...
```

**Two clearly separated buckets**

| Owned by                       | Examples                                              | When set                 | How they change                               |
|:-------------------------------|:------------------------------------------------------|:-------------------------|:----------------------------------------------|
| **You** (hyperparameters)      | `units=64`, `lr=0.001`, `batch_size=32`, `epochs=20`  | **before** `model.fit()` | only when you re-run training with new values |
| **Training loop** (parameters) | `W1`: 640 values, `b1`: 64 values, `W2`: 64 values, … | **inside** `model.fit()` | updated by gradient descent on every batch    |

You wire up the training process; the training process fills in the weights. Hyperparameter tuning means *systematically* trying different "you decide" combinations and measuring which one produces the best learned weights.

<div class="lecture-visual">
  <img src="/static/lecture_assets/hp_params_vs_hyperparams.png" alt="Two boxes side by side. Left, orange: 'YOU set (hyperparameters), before model.fit()', with units=64, learning_rate=0.001, batch_size=32, epochs=20, activation='relu' and dropout_rate=0.3. Right, cyan: 'TRAINING learns (parameters), inside model.fit()', with W1 (20, 64) 1280 weights, b1 64 biases, W2 (64, 32) 2048 weights, b2 32 biases, W3 (32, 1) 32 weights and b3 1 bias.">
  <div class="vis-caption">The two buckets in one picture. You set everything on the left. Gradient descent fills in everything on the right. This network has 20 inputs and two hidden layers, like the one in Exercises 2 and 3, so its numbers are larger than in the example above.</div>
</div>

<div class="lecture-visual">
  <img src="/static/lecture_assets/hp_weights_before_after.png" alt="Three heatmaps of the same 20 × 64 weight matrix in red and blue. Left, 'Layer 1 weights — BEFORE training': pale, small random values. Middle, 'AFTER 20 epochs': many cells are clearly stronger red or blue. Right, 'Δ = AFTER − BEFORE': the change of each weight.">
  <div class="vis-caption">Real weights of the first layer of the Exercise 2 network, before and after 20 epochs of training. The left grid is the random start, the middle grid is the result, and the right grid is the change that training made.</div>
</div>

---

## Concept: Complete hyperparameter inventory

| Category       | Hyperparameter      | Typical range    |
|:---------------|:--------------------|:-----------------|
| Architecture   | n_hidden_layers     | 1-5              |
| Architecture   | units per layer     | 8-512            |
| Architecture   | activation (hidden) | relu, elu, tanh  |
| Architecture   | activation (output) | sigmoid, softmax |
| Regularisation | dropout_rate        | 0.1-0.5          |
| Regularisation | L2 weight decay     | 0-0.01           |
| Optimizer      | learning_rate       | 0.0001-0.1       |
| Training       | batch_size          | 16-2048          |
| Training       | epochs              | 10-500           |

Hyperparameter tuning = choosing the best combination from this space.

<div class="lecture-visual">
  <img src="/static/lecture_assets/hp_inventory.png" alt="Three boxes side by side. Architecture: n_hidden_layers 1 to 5, units_per_layer 8 to 512, hidden activation relu, elu or tanh, output activation sigmoid or softmax. Regularisation: dropout_rate 0.1 to 0.5, L2 weight decay 0 to 0.01, early stopping patience 3 to 10, data augmentation yes or no. Optimiser and Training: optimizer Adam, SGD or RMSProp, learning_rate 1e-4 to 1e-1, batch_size 16 to 2048, epochs 10 to 500.">
  <div class="vis-caption">The inventory in three groups. Architecture decides what the model looks like, regularisation decides how it resists overfitting, and optimiser and training settings decide how it learns.</div>
</div>

> **Want to go deeper?** [Hyperparameter optimisation (Wikipedia)](https://en.wikipedia.org/wiki/Hyperparameter_optimization)

---

## What each task asks you to do

### Task 1: Weights before and after training

Build a tiny model. Print `model.layers[0].get_weights()[0]` — the first layer's weight matrix — before and after training. Confirm the values changed. A bigger change does not mean a better model: in Exercise 2, a learning rate of 0.1 moves the first layer's weights about 30 times as far as 0.001 and gives a much worse result.

### Task 2: Hyperparameter inventory

Print a formatted table categorising all hyperparameters for your model. This gives you a complete mental map of what you're in control of.

### Task 3: Two different hyperparameter choices

Train Model A (tiny, low lr) and Model B (larger, higher lr). Compare final test accuracy. Same data, different hyperparameters → different results.

### Task 4: Reproducibility (bonus)

Train the same model twice without a seed: results differ slightly (0.9375 and 0.9275 in the lab). Then train twice with a seed — identical. Random seeds are essential for honest hyperparameter comparison experiments.

---

## Common mistakes

- **Confusing "parameters" with "hyperparameters" in documentation**: Keras docs often use "params" to mean the learned weights. Hyperparameters are always specified by the user in the function call.
- **Using `.weights` without calling `.get_weights()`**: `layer.weights` returns Keras `Variable` objects, not numpy arrays. Use `layer.get_weights()[0]` to get a numpy array you can print and manipulate.

**Next step**

- Do the [lab](handson.md)
- Back to the [lesson index](../README.md)
