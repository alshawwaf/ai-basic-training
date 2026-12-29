# Early Stopping

> **How to use this page:** Read this page first, then open the [lab](handson.md). The finished script is [solution_early_stopping.py](solution_early_stopping.py).

---

## What you will learn

- How `EarlyStopping` monitors validation loss and stops training automatically
- How `restore_best_weights=True` ensures the model ends with its best state
- How `patience` controls the balance between stopping too early vs too late
- How to read the training history to report on what actually happened

---

## Concept: Why early stopping?

Setting `epochs=200` without early stopping means the model trains for the full 200 epochs — even when val_loss stopped improving long before. In a full 200-epoch run of the lab's network, the best epoch is about number 12. The more than 180 epochs after it:

- Waste computation time
- Allow the model to slowly overfit (val_loss gradually worsens)

Early Stopping solves both problems automatically.

---

## Concept: How EarlyStopping works

```python
keras.callbacks.EarlyStopping(
    monitor='val_loss', # metric to watch
    patience=5, # wait this many non-improving epochs
    restore_best_weights=True, # rewind to the best epoch
    min_delta=0.001 # minimum change to count as improvement
)
```

Timeline example with `patience=5`. The numbers in the picture and the tables are an example, not the lab run:

<div class="lecture-visual">
  <img src="/static/lecture_assets/dr_patience_timeline.png" alt="Six rounded boxes in a horizontal row, each representing one epoch. Box 1 (green) labelled 'Epoch 18, val_loss = 0.169, ↓ best'. Boxes 2-5 (orange) labelled 'Epoch 19-22, val_loss = 0.174-0.181, count = 1-4'. Box 6 (red) labelled 'Epoch 23, val_loss = 0.184, count = 5, STOP'. A gold curved arrow loops from the last box back to the first, with a label below 'restore_best_weights=True → rewind to epoch 18'.">
  <div class="vis-caption">Patience walkthrough. Each non-improving epoch increments a counter; when it reaches <code>patience=5</code>, training halts and <code>restore_best_weights=True</code> rewinds the model back to the epoch with the lowest val_loss.</div>
</div>

The model that gets restored is from epoch 18 (val_loss = 0.169) — the best it ever achieved.

**The same run as a table:**

| Epoch  | val_loss         | Patience counter | Event                                                |
|:-------|:-----------------|:----------------:|:-----------------------------------------------------|
| 15     | 0.178            |        0         | New best                                             |
| 16     | 0.174            |        0         | New best                                             |
| 17     | 0.171            |        0         | New best                                             |
| **18** | **0.169 (best)** |      **0**       | New best, weights saved here                         |
| 19     | 0.174            |        1         | Worse than best                                      |
| 20     | 0.177            |        2         | Still worse                                          |
| 21     | 0.179            |        3         | Still worse                                          |
| 22     | 0.181            |        4         | Still worse                                          |
| **23** | 0.184            |   **5: STOP**    | Patience exhausted, weights restored from epoch 18   |

---

## Concept: restore_best_weights

Without `restore_best_weights=True`:

- Model stops at epoch 23 but keeps epoch-23 weights
- Epoch 23 weights may be slightly overfit compared to epoch 18

With `restore_best_weights=True`:

- Model stops at epoch 23 but restores epoch-18 weights
- You get the best model for free, automatically

**Same training run, two final-state policies**

|                            | `restore_best_weights=False` | `restore_best_weights=True`                |
|:---------------------------|:-----------------------------|:-------------------------------------------|
| Epoch where training stops | 23                           | 23                                         |
| Weights kept at the end    | epoch 23 (slightly overfit)  | **epoch 18** (the best the model ever was) |
| Final `val_loss`           | 0.184                        | **0.169**                                  |

The "stop epoch" and the "best epoch" are different things. `restore_best_weights=True` gives you the best model for free — there's almost no reason to leave it off.

<div class="lecture-visual">
  <img src="/static/lecture_assets/dr_early_stopping_curves.png" alt="Line chart of train and val loss over the 10 epochs of a real EarlyStopping run. Cyan train loss falls. Red val loss falls to its lowest point at epoch 5, marked by a large gold dot, and is slightly higher afterwards. A grey dashed vertical line marks epoch 10, where training was halted, with an orange shaded region between the best epoch and the stop epoch labelled '5 non-improving epochs'.">
  <div class="vis-caption">Real run from <code>solution_early_stopping.py</code>. The gold dot is where the model is rewound to (epoch 5). The dashed line is where training halts after 5 epochs in a row without a new best (epoch 10). Without early stopping the run would have gone on for 190 more epochs. Your own numbers can differ a little: another TensorFlow version or processor changes the last digits.</div>
</div>

Always use `restore_best_weights=True` unless you have a specific reason not to.

---

## Concept: Choosing patience

| patience | Effect                         | Risk                            |
|:--------:|:-------------------------------|:--------------------------------|
|   1–2    | Stops very aggressively        | May stop before model converges |
|   5–10   | Standard balanced choice       | None significant                |
|  15–20   | Lenient, rides out plateaus    | Costs more epochs               |
|   50+    | Essentially no early stopping  | Defeats the purpose             |

Rule of thumb: use `patience = max(5, 10% of expected_epochs)`.

> **Want to go deeper?** [Overfitting (Wikipedia)](https://en.wikipedia.org/wiki/Overfitting)

---

## What each task asks you to do

### Task 1: Train with EarlyStopping

Create the callback with `patience=5, restore_best_weights=True`. Pass it in `callbacks=[early_stop]`. Set `epochs=200`. Print how many epochs actually ran — should be well under 200.

### Task 2: Plot with stop marker

Add a vertical dashed line at the actual stop epoch and a gold dot at the minimum val_loss point. This visually demonstrates that training was halted at the right time.

### Task 3: Training efficiency report

Calculate how many epochs were "saved" and estimate the time saved. On real datasets with millions of samples, early stopping can save hours of GPU time.

### Task 4: Compare patience values (bonus)

Train with patience=1, 5, and 20. Print a table of the epochs run, the best epoch, and the val_loss and val_accuracy at that epoch. patience=1 can stop too early and miss a better epoch; patience=20 searches longer and costs more epochs. With `restore_best_weights=True` those extra epochs do not hurt the final model.

---

## Common mistakes

- **Monitoring train loss instead of val_loss**: If you monitor `loss` instead of `val_loss`, early stopping triggers when train loss stops improving — which may never happen (train loss keeps falling with overfitting). Always monitor `val_loss`.
- **Forgetting `restore_best_weights=True`**: Without it, you get the weights from the final epoch, not the best epoch. Always set it to True.
- **Setting patience=0 or patience=1**: With noisy val_loss curves, setting patience too low causes premature stopping. Use at least 3-5.
- **Not passing callbacks as a list**: Keras documents `callbacks` as a list. Always use `callbacks=[early_stop]` (a list).

**Next step**

- Do the [lab](handson.md)
- Back to the [lesson index](../README.md)
