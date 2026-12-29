# Learning Rate Sensitivity

> **How to use this page:** Read this page first, then open the [lab](handson.md). The finished script is [solution_learning_rate_sensitivity.py](solution_learning_rate_sensitivity.py).

---

## What you will learn

- Why learning rate is the single most important hyperparameter
- How too-small and too-large learning rates affect training differently
- How to read a loss curve to diagnose learning rate problems
- The practical range to start from in real projects

---

## Concept: What learning rate does

In gradient descent, after computing the gradient of the loss, the model updates each weight:

```text
new_weight = old_weight − learning_rate × gradient
```

The learning rate controls **how far to step**. The gradient points uphill, so the minus sign turns the step around: downhill.

```text
lr=0.0001  → tiny steps    → slow convergence, may never reach minimum in budget
lr=0.001   → normal steps  → usually converges well (safe default for Adam)
lr=0.01    → bigger steps  → faster early, may oscillate near minimum
lr=0.1     → huge steps    → often diverges (loss explodes or oscillates wildly)
```

**Learning rate effect on the loss landscape:**

| Learning rate | Behaviour  | Loss pattern                                                                             |
|:--------------|:-----------|:-----------------------------------------------------------------------------------------|
| `lr=0.0001`   | Too slow   | Loss crawls down gradually — still decreasing after many epochs, may never reach minimum |
| `lr=0.001`    | Just right | Loss decreases smoothly and reaches the minimum efficiently                              |
| `lr=0.1`      | Too large  | Loss overshoots and oscillates (bounces) — may never converge                            |

<div class="lecture-visual">
  <img src="/static/lecture_assets/hp_lr_step_size.png" alt="Three panels with the same bowl-shaped loss curve. Left, red, step too small: eight short steps down the left side that stop far from the bottom. Middle, green, step just right: a few steps that settle at the bottom. Right, orange, step too large: the point jumps from one side of the bowl to the other on every step and hardly gets lower.">
  <div class="vis-caption">The learning rate is the step size on the loss surface. This is a drawing with one weight, not a measurement: too small and the model crawls, too large and it jumps over the minimum on every step.</div>
</div>

<div class="lecture-visual">
  <img src="/static/lecture_assets/hp_lr_loss_curves.png" alt="A line chart of the training loss over 30 epochs for three Adam learning rates. Green, lr = 0.001: falls smoothly from 0.62 to 0.12. Orange, lr = 0.1: goes up and down between about 0.39 and 0.78 and ends at 0.61. Red, lr = 0.00001: almost flat, from 0.71 to 0.64.">
  <div class="vis-caption">Real losses from the lab. Same data, same network, same number of epochs: only the learning rate differs. The green run ends with a validation accuracy of about 0.90, the orange and red runs with about 0.63 and 0.62.</div>
</div>

> **Want to go deeper?** [Learning rate (Wikipedia)](https://en.wikipedia.org/wiki/Learning_rate)

---

## Concept: The four training failure modes

| Symptom in loss curve                  | Diagnosis         | Fix              |
|:---------------------------------------|:------------------|:-----------------|
| Loss barely moves after many epochs    | lr too small      | Increase by 10×  |
| Loss improves slowly then plateaus     | lr slightly small | Increase by 2-3× |
| Loss decreases then spikes upward      | lr too large      | Decrease by 10×  |
| Loss immediately goes to NaN           | lr way too large  | Decrease by 100× |
| Loss decreases smoothly and levels off | Goldilocks zone   | Keep it          |

<div class="lecture-visual">
  <img src="/static/lecture_assets/hp_lr_diagnosis.png" alt="A table with the columns 'Symptom in loss curve', 'Diagnosis' and 'Fix'. Loss barely moves: lr too small, raise 10×. Slow then plateaus: lr slightly small, raise 2-3×. Falls then spikes upward: lr too large, lower 10×. Immediately NaN: lr way too large, lower 100×. Smooth, levels off: Goldilocks zone, keep it.">
  <div class="vis-caption">The same guide in colour. The shape of the loss curve usually tells you in which direction to move the learning rate.</div>
</div>

---

## Concept: Adam vs SGD and learning rate sensitivity

Adam (Adaptive Moment Estimation) automatically adjusts per-parameter learning rates, so it is less sensitive than vanilla SGD. That is why:

- Adam default lr=0.001 works for most problems
- SGD default lr=0.01 is more finicky

This exercise uses Adam. Even so, the difference between 0.00001, 0.001 and 0.1 is large in the lab.

---

## Concept: Reading a loss curve

```text
Good (lr=0.001):
  Epoch  1: loss=0.62
  Epoch  5: loss=0.37
  Epoch 10: loss=0.27   <- steady decline
  Epoch 20: loss=0.17
  Epoch 30: loss=0.12   <- slowing down, still improving

Bad, too slow (lr=0.00001):
  Epoch  1: loss=0.71
  Epoch 30: loss=0.64   <- barely moved

Bad, unstable (lr=0.1):
  Epoch  1: loss=0.56
  Epoch 10: loss=0.47
  Epoch 20: loss=0.49   <- going back up
  Epoch 30: loss=0.61   <- worse than at the start
```

These are the losses the lab prints.

---

## What each task asks you to do

### Task 1: Baseline: lr=0.001

Train the network with Adam at lr=0.001. Record final val accuracy.

```python
model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=0.001),
    loss='binary_crossentropy',
    metrics=['accuracy'],
)
```

### Task 2: Too large: lr=0.1

Repeat with lr=0.1. Compare the loss trajectory — look for spikes or divergence.

### Task 3: Too small: lr=0.00001

Repeat with lr=0.00001. Observe how little progress is made in 30 epochs.

### Task 4: Compare all three (bonus)

Print the training loss of all three runs side by side at epochs 1, 5, 10, 20 and 30.

---

## Common mistakes

- **`NaN` in loss from epoch 1**: Your lr is so large the weights overflow. Drop lr by 100× immediately.
- **All three look the same**: Make sure you are creating a fresh model for each experiment. Reusing a trained model means you are continuing from where the previous training left off.
- **Results wildly different from expected**: Neural network training has randomness. Call `keras.utils.set_random_seed(42)` before each model build.

**Next step**

- Do the [lab](handson.md)
- Back to the [lesson index](../README.md)
