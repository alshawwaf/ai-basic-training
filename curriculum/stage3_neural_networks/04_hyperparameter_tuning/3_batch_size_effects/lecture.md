# Batch Size Effects

> **How to use this page:** Read this page first, then open the [lab](handson.md). The finished script is [solution_batch_size_effects.py](solution_batch_size_effects.py).

---

## What you will learn

- How batch size affects gradient quality and training noise
- The tradeoff between computational speed and generalisation
- Why the deep learning community settled on 32–256 as the standard range
- How to measure wall-clock training time in Python

---

## Concept: What a batch is

During training, instead of computing the gradient over the entire dataset at once (too slow) or one sample at a time (too noisy), we use a **mini-batch** — a random subset of samples.

```text
Full dataset: 1600 training samples

batch_size=32    → 50 batches per epoch → 50 gradient updates per epoch
batch_size=256   →  7 batches per epoch →  7 gradient updates per epoch (the last batch holds 64 samples)
batch_size=1600  →  1 batch per epoch   →  1 gradient update per epoch ("full batch")
```

Each gradient update uses only the samples in that batch to compute the gradient. Smaller batches = noisier gradient estimates.

**One epoch, two extremes (1600 samples)**

|   `batch_size`    | Batches per epoch | Samples per batch | Weight updates per epoch | Character              |
|:-----------------:|------------------:|------------------:|-------------------------:|:-----------------------|
|        32         |                50 |                32 |                       50 | many small noisy steps |
| 1600 (full batch) |                 1 |              1600 |                        1 | one big stable step    |

With `batch_size=32` the model takes 50 small, slightly-wrong steps per epoch — the noise averages out across batches. With full-batch the model takes a single very accurate step that uses every sample at once.

<div class="lecture-visual">
  <img src="/static/lecture_assets/hp_batch_updates.png" alt="Two panels with the same bowl-shaped loss curve. Left, 'batch_size = 32, 50 small noisy steps per epoch': many cyan dots of uneven spacing run from an orange start dot at the top left to a green end dot near the bottom. Right, 'batch_size = 1600 (full batch), 1 big stable step': one violet arrow from the start dot to the end dot.">
  <div class="vis-caption">The same training samples seen, two update strategies. This is a drawing, not a measurement. In a real network one full-batch step does not reach the bottom, as the numbers below show.</div>
</div>

---

## Concept: The noise-stability tradeoff

| Batch size       | Gradient quality      | Updates per epoch | Generalisation             | GPU memory |
|:-----------------|:----------------------|:------------------|:---------------------------|:-----------|
| Small (8–32)     | Noisy (high variance) | Many              | Often better               | Low        |
| Medium (64–256)  | Balanced              | Moderate          | Good                       | Moderate   |
| Large (512–2048) | Stable (low variance) | Few               | Sometimes worse            | High       |
| Full batch       | Very stable           | 1                 | Needs many more epochs     | Very high  |

The noise from small batches acts as implicit **regularisation** — it prevents the model from settling into sharp, narrow minima that don't generalise. This is counter-intuitive, and researchers still argue about how much of the effect it explains.

The lab shows a simpler effect first. With the number of epochs fixed at 30, batch size 32 makes 1,500 updates and reaches 0.8975, 512 makes 120 and reaches 0.8150, and the full batch makes 30 and reaches 0.7325. The large-batch models score lower on the training data too, so this is undertraining, not poor generalisation.

<div class="lecture-visual">
  <img src="/static/lecture_assets/hp_batch_results.png" alt="Two bar charts. Left, 'Final validation accuracy': batch size 32 reaches 0.8975, 512 reaches 0.8150 and the full batch of 1600 reaches 0.7325. Right, 'Wall-clock training time (30 epochs)' in seconds for the same three batch sizes.">
  <div class="vis-caption">The lab numbers as bars, always after 30 epochs. The accuracy falls with the number of updates: 1,500, then 120, then 30. The times come from one PC and change on every run, so do not read much into them.</div>
</div>

> **Want to go deeper?** [Gradient descent (Wikipedia)](https://en.wikipedia.org/wiki/Gradient_descent)

---

## Concept: The sharp vs flat minima insight

Research (Keskar et al., 2017) found that large-batch training tends to converge to **sharp minima** — points where the loss is low but the surrounding loss landscape is steep. Small perturbations (new test data) push the model off the cliff.

Small-batch training converges to **flat minima** — the model stays near a low-loss region even under perturbation, which is exactly what generalisation requires.

**Sharp vs flat minima — what each batch regime converges to**

| Minimum type | Trained by    | Loss landscape near the minimum                           | Behaviour on unseen data                                                 |
|:-------------|:--------------|:----------------------------------------------------------|:-------------------------------------------------------------------------|
| **Sharp**    | large batches | deep but very narrow — loss climbs steeply on either side | a small input shift pushes the model off the cliff → poor generalisation |
| **Flat**     | small batches | low and wide — loss stays low across a broad region       | small perturbations keep loss low → much better generalisation           |

The noise injected by small batches makes it hard for SGD to *settle* into a sharp valley — it keeps getting bumped out, and only the wide flat regions are stable enough for it to stick.

<div class="lecture-visual">
  <img src="/static/lecture_assets/hp_sharp_vs_flat.png" alt="A loss curve with two valleys of about the same depth. Left, a wide valley with a green dot at the bottom, labelled 'Flat minimum (small-batch training), robust to perturbation'. Right, a very narrow valley with a red dot at the bottom, labelled 'Sharp minimum (large-batch training), poor generalisation'.">
  <div class="vis-caption">Same loss, two shapes. In the narrow valley a small shift of the data sends the loss up steeply. In the wide valley the loss stays low, so the model still works on new samples.</div>
</div>

---

## Concept: Timing training in Python

```python
import time
start = time.time()
model.fit(...)
elapsed = time.time() - start
print(f"Training time: {elapsed:.1f}s")
```

Use this to compare wall-clock time across batch sizes. Larger batches are often faster per epoch because modern hardware (GPUs especially) are optimised for large matrix operations.

---

## What each task asks you to do

### Task 1: Small batch: batch_size=32

Train for 30 epochs with batch_size=32. Record val_accuracy and wall-clock time.

### Task 2: Large batch: batch_size=512

Train for 30 epochs with batch_size=512. Compare accuracy and time.

### Task 3: Full batch: batch_size=1600

Use the full training set as one batch. Observe: how much accuracy is lost with only 30 updates?

### Task 4: Summary table (bonus)

Print a formatted comparison table:

```text
Batch Size | Val Accuracy | Time (s)
```

---

## Common mistakes

- **All three give the same accuracy**: This can happen with simple problems: the dataset is easy enough that any batch size works. Large batches also catch up when you train for more epochs, because the number of updates is what differs.
- **batch_size=1600 gives an error**: Your training set may not be exactly 1600. Use `len(X_train)` instead of a hardcoded number.
- **Training time looks backwards (full batch slower than 512)**: On a dataset this small most of the time is fixed overhead in every epoch, not computation. Your machine may show different ratios. Focus on the accuracy comparison, not the timing.

**Next step**

- Do the [lab](handson.md)
- Back to the [lesson index](../README.md)
