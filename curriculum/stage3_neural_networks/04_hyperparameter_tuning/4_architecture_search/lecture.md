# Architecture Search

> **How to use this page:** Read this page first, then open the [lab](handson.md). The finished script is [solution_architecture_search.py](solution_architecture_search.py).

---

## What you will learn

- How to define a search space of architectures (width × depth)
- How to run a manual grid search and store results systematically
- How to read a results table to identify winning configurations
- Why architecture search is the foundation of automated NAS (Neural Architecture Search)

---

## Concept: Architecture as a hyperparameter

When people talk about hyperparameter tuning, they often mean learning rate and batch size. But the **architecture itself** is also a hyperparameter:

- How many hidden layers? (depth)
- How many units per layer? (width)
- What activation function?
- Should you use dropout? With what rate?

Changing these can matter too, once the learning rate is sensible.

---

## Concept: The grid search strategy

A **grid search** tries every combination in a defined search space:

```python
units_options = [32, 64, 128]
depth_options = [1, 2, 3]
# 3 × 3 = 9 models to train
```

**Grid search results — every cell is one trained model**

| depth ＼ units |    32 | 64        |   128 |
|:---------------|------:|:----------|------:|
| **1**          | 0.848 | 0.860     | 0.875 |
| **2**          | 0.873 | 0.883     | 0.888 |
| **3**          | 0.850 | 0.878     | **0.890** |

Each cell is one full training run; the value is `val_accuracy` at the end. These are the numbers the lab prints. The bold cell (`depth=3, units=128`) wins, but only by a hair. The clear pattern is at the other end: the smallest network is the worst, going from 32 to 128 units helps at every depth, and beyond 64 units with two layers the gains are tiny.

<div class="lecture-visual">
  <img src="/static/lecture_assets/hp_grid_heatmap.png" alt="A 3×3 heatmap with the depths 1 to 3 as rows and 32, 64 and 128 units as columns. Each cell shows the validation accuracy and the parameter count. Depth 1: 0.8475, 0.8600, 0.8750. Depth 2: 0.8725, 0.8825, 0.8875. Depth 3: 0.8500, 0.8775, 0.8900. A gold border marks the winner, 128 units with depth 3.">
  <div class="vis-caption">The same nine results in colour, with the parameter counts. Every row gets better from left to right. The winner needs 35,841 parameters, while 64 units with two layers come within 0.01 with 5,569.</div>
</div>

<div class="lecture-visual">
  <img src="/static/lecture_assets/hp_grid_ranking.png" alt="A horizontal bar chart of the nine models sorted by validation accuracy. From the top: u=128, d=3 at 0.8900 in gold, then u=128, d=2 at 0.8875, u=64, d=2 at 0.8825, u=64, d=3 at 0.8775, u=128, d=1 at 0.8750, u=32, d=2 at 0.8725, u=64, d=1 at 0.8600, u=32, d=3 at 0.8500 and u=32, d=1 at 0.8475. Each bar also shows the parameter count.">
  <div class="vis-caption">The same nine results, sorted. The top four are only 0.0125 apart, which is 5 of the 400 validation rows. When models are this close, prefer the smaller one: it trains faster, answers faster and is less likely to overfit.</div>
</div>

For each combination:

1. Build the model
2. Train it
3. Record val_accuracy
4. Move to the next

At the end, sort by val_accuracy and pick the winner.

This is the brute-force approach. It works fine when the search space is small. For larger spaces, Bayesian optimisation (used by Keras Tuner, Optuna) is more efficient.

> **Want to go deeper?** [Hyperparameter optimisation (Wikipedia)](https://en.wikipedia.org/wiki/Hyperparameter_optimization)

---

## Concept: Why deeper is not always better

**Depth comparison — same width (`Dense(64)`), different number of hidden layers**

| Depth | Architecture                                         | Params (approx) | Character                                              |
|------:|:-----------------------------------------------------|:----------------|:-------------------------------------------------------|
|     1 | `Input → Dense(64) → Output`                         | ~1,400          | fast, may underfit complex problems                    |
|     2 | `Input → Dense(64) → Dense(64) → Output`             | ~5,600          | often the best balance                                 |
|     3 | `Input → Dense(64) → Dense(64) → Dense(64) → Output` | ~9,700          | more capacity, harder to train, often no accuracy gain |

On this dataset (20 features, 2 classes, 1600 samples) the second layer usually helps and the third does not. Averaged over seven versions of the data, 64 units score about 0.85 with one layer, 0.88 with two and 0.87 with three. More parameters do not automatically mean more accuracy: when the problem isn't complex enough to justify the extra capacity, the deeper model just trains slower and overfits more easily.

---

## Concept: Storing results in a DataFrame

```python
import pandas as pd

results = []
results.append({"units": 64, "depth": 2, "val_acc": 0.8825, "params": 5569})

df = pd.DataFrame(results).sort_values("val_acc", ascending=False)
print(df.to_string(index=False))
```

This gives you a clean, sortable table — much better than printing raw print statements.

---

## What each task asks you to do

### Task 1: Define the search space

Create two lists: `units_options = [32, 64, 128]` and `depth_options = [1, 2, 3]`.

### Task 2: Run the grid search

Nested loop: for each (units, depth) combination:

- Build the model with that architecture
- Train for 30 epochs (`verbose=0`)
- Record units, depth, val_accuracy, and model.count_params()
- Append to a results list

### Task 3: Print the results table

Convert results to a DataFrame, sort by val_accuracy descending, print it.

### Task 4: Identify the winner (bonus)

Print the best configuration: units, depth, val_accuracy. Then check how close the next rows are, and whether a much smaller model does almost as well.
As an extra, plot val_accuracy as a heatmap with depth on one axis and units on the other.

---

## Common mistakes

- **Loop takes too long**: 9 models × 30 epochs should take about 2-3 minutes total on CPU. Use `verbose=0` inside the loop. If it's still too slow, reduce to `units_options = [32, 64]` and `depth_options = [1, 2]`.
- **All val_accuracy values identical**: `build_model` ignores `units` and `depth`, so every row is the same network trained from the same seed. Use both arguments inside the function.
- **All params values identical, but not the accuracies**: You build the model once, outside the loop, so you're training the same model repeatedly. Make sure `build_model(units, depth)` creates a fresh Sequential model each call.
- **`count_params()` raises an error**: Call `model.count_params()` only once the model is built, for example after giving it an `Input` layer with a shape.

**Next step**

- Do the [lab](handson.md)
- Back to the [lesson index](../README.md)
