# Compile and Train

> Read this guide fully before opening the lab.

---

## What You Will Learn

- How `model.fit()` controls the training loop (epochs, batch_size, validation_split)
- What the `history` object stores and how to extract values from it
- How to interpret training vs validation accuracy curves
- When to stop training (before overfitting begins)

---

## Concept: The Training Loop

When you call `model.fit()`, Keras runs the following loop for each epoch:

```text
For each epoch:
    Shuffle training data (optional)
    For each mini-batch of batch_size samples:
        1. Forward pass — compute predictions
        2. Compute loss between predictions and true labels
        3. Backward pass — compute gradients via backpropagation
        4. Update all weights: w = w - learning_rate × gradient
    Compute validation metrics (no weight updates during validation)
    Print epoch summary
```

<div class="lecture-visual">
  <img src="/static/lecture_assets/nn_training_loop.png" alt="Two-row diagram of a single training step. Top row labelled 'FORWARD PASS — predict → compute loss': five boxes connected by left-to-right arrows: Batch input (32 × 10), Dense(64) relu, Dense(32) relu, Dense(1) sigmoid, Loss (BCE). A vertical arrow drops from the loss box down to the bottom row. Bottom row labelled 'BACKWARD PASS — propagate gradients → update weights': five boxes connected by right-to-left arrows: ∂L/∂output, Grad W3, Grad W2, Grad W1, Update all W. A box on the right reads 'repeat for every batch: 40 steps = one epoch'.">
  <div class="vis-caption">One mini-batch step inside <code>model.fit()</code>. The forward pass computes a prediction and a loss; the backward pass propagates gradients back through every layer and updates the weights. Repeat for every batch in every epoch.</div>
</div>

One **epoch** = one complete pass through all training data.
One **batch** = `batch_size` samples processed before updating weights.

With 1,600 training samples and `batch_size=32`:

- 1600 / 32 = **50 gradient updates per epoch**
- The lab also sets `validation_split=0.2`, which leaves 1,280 samples for training, so Keras shows 1280 / 32 = **40** steps per epoch

With `batch_size=1600` (one big batch):

- **1 gradient update per epoch** — slow learning

> **Want to go deeper?** [Backpropagation (Wikipedia)](https://en.wikipedia.org/wiki/Backpropagation)

---

## Concept: The History Object

`model.fit()` returns a `History` object. Access metrics as a dictionary:

```python
history = model.fit(...)

history.history.keys()

# dict_keys(['accuracy', 'loss', 'val_accuracy', 'val_loss'])
history.history['accuracy']  # list of 20 values (one per epoch)
history.history['val_accuracy'][-1]  # final validation accuracy
```

The length of each list equals the number of epochs trained.

---

## Concept: Reading Training Curves

A healthy run shows two curves climbing together, `accuracy` (on training data) and `val_accuracy` (on the validation portion), both rising sharply at first and then flattening as the model runs out of new things to learn. These are the numbers of the 100-epoch run in the lab. Your own numbers can differ a little: another TensorFlow version or processor changes the last digits.

<div class="lecture-visual">
  <img src="/static/lecture_assets/nn_training_curves.png" alt="Two side-by-side line charts showing 100 epochs of training history. Left panel 'Loss: train keeps falling, val turns upward': the cyan train loss falls from about 0.45 to about 0.03, the red val loss reaches its lowest point at epoch 8, marked by a green dashed line, and then climbs to about 0.32. Right panel 'Accuracy: train climbs, val stays at about 0.93': cyan train accuracy reaches about 0.99 while red val accuracy stays flat after the first epochs.">
  <div class="vis-caption">Real <code>model.fit()</code> output for the lab dataset. Validation accuracy hardly moves after the first epochs, so the loss tells the story: the lowest validation loss comes at about epoch 8, and after that it climbs while the training loss keeps falling.</div>
</div>

| Epoch range | `accuracy`             | `val_accuracy`         | `loss`                | `val_loss`                 | What it means                                                     |
|:------------|:-----------------------|:-----------------------|:----------------------|:---------------------------|:------------------------------------------------------------------|
| 1 to 5      | 0.865 to 0.938         | 0.869 to 0.919         | 0.446 to 0.206        | 0.372 to 0.243             | **rapid learning**: picking up obvious patterns                   |
| 5 to 20     | rises slowly to 0.961  | plateaus at about 0.93 | falls to 0.128        | flat, lowest 0.239 at 8    | **fine-tuning**: little left to gain                              |
| 20 to 100   | creeps up to 0.990     | stays at about 0.93    | falls to 0.032        | climbs to 0.321            | **overfitting**: training on noise specific to the train set      |

The single most important signal: when `val_loss` starts **rising** while `loss` keeps **falling**, stop. The model has begun memorising the training data.

---

## Concept: validation_split vs Test Set

`validation_split=0.2` reserves the **last 20% of your training data** for validation.

<div class="lecture-visual">
  <img src="/static/lecture_assets/nn_validation_split.png" alt="Horizontal stacked bar chart of 2000 samples split into three coloured segments. Cyan 'Training portion (1280)' on the left labelled 'weights actually update here'. Orange 'Validation (320)' in the middle labelled 'per-epoch monitoring (no updates)'. Red 'Test (400)' on the right labelled 'sealed until the very end'. A grey bracket above the first two segments marks 'X_train (1600 — fed to model.fit)' and a separate bracket above the third segment marks 'X_test (untouched)'.">
  <div class="vis-caption">Where <code>validation_split=0.2</code> carves the data inside <code>model.fit()</code>. The training portion is the only part where weights change; the validation portion is monitored each epoch; the test set is sealed until Exercise 4.</div>
</div>

| Subset             | Size                    | Source                             | What it is used for                                               |
|:-------------------|:------------------------|:-----------------------------------|:------------------------------------------------------------------|
| Training portion   | 1280 (80% of `X_train`) | `X_train`, first 80%               | gradient updates — weights actually change here                   |
| Validation portion | 320 (20% of `X_train`)  | `X_train`, last 20%                | per-epoch monitoring — no weight updates                          |
| Test set           | 400                     | `X_test`, never touched by `fit()` | held back until **after** all training, used for the final report |

Never use `X_test` inside the training loop. The test set evaluates how well the trained model generalises to truly unseen data.

---

## What Each Task Asks You to Do

### Task 1: Train for 20 Epochs

Call `model.fit()` with `validation_split=0.2`, `epochs=20`, `batch_size=32`. Store the returned object in `history`. Watch the per-epoch output to see loss decreasing.

### Task 2: Extract Final Accuracy

Access `history.history['accuracy'][-1]` and `history.history['val_accuracy'][-1]`. Print both and compute the gap. As a rule of thumb, a gap below 0.02 means the model is not significantly overfitting. The lab prints 0.033: overfitting has started, but it is still mild.

### Task 3: Plot Training Curves

Create side-by-side plots for loss and accuracy, both showing train vs validation. For a healthy model they track each other closely. Here they start to part after about epoch 5.

### Task 4 (BONUS) — Train Longer and Find the Peak

Train the same architecture for 100 epochs. Use `np.argmax()` on `val_accuracy` to find which epoch had the best validation accuracy. Compare that to the final epoch accuracy, then do the same with `np.argmin()` on `val_loss`. The loss shows the cost of overtraining much more clearly than the accuracy does.

---

## Common Mistakes

- **Not storing the return value of model.fit()**: `model.fit(...)` without assignment — you lose the history and can't plot curves.
- **Printing from `history.history` before training**: `history` doesn't exist until after `model.fit()` completes.
- **Confusing validation_split with the test set**: The validation portion of X_train and X_test are different things. Never evaluate on X_test until the very end.
- **Plotting loss on wrong axis**: Loss and accuracy have different scales. Always put them on separate subplots.

---

## Where next

- **Do the lab:** [Lab 3: Compile and Train](handson.md)
- **Solution script:** [solution_compile_and_train.py](solution_compile_and_train.py)
- **Next exercise:** [Evaluate and Improve](../4_evaluate_and_improve/lecture.md)
- **Lesson index:** [Lesson 3.1: Your First Neural Network in Keras](../README.md)
