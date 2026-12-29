# Hyperparameters & Tuning

Weights are learned. Everything else is your choice: learning rate, batch size, depth, width, dropout. This lesson shows what each knob does and how to search for a good setting.

---

## Concept: The knobs you turn

Model parameters (weights and biases) are *learned* during training. **Hyperparameters** are the settings you choose *before* training. They control *how* the model learns.

Getting hyperparameters right can decide whether a model works at all. In exercise 2 the same network reaches 90% validation accuracy with one learning rate and about 62% with two others.

---

## Key hyperparameters

### Learning rate (most important)

Controls how big each weight update step is.

| Learning rate | Effect                            |
|:--------------|:----------------------------------|
| Too high      | Loss oscillates, may diverge      |
| Too low       | Trains very slowly, may get stuck |
| Just right    | Steady decrease in loss           |

Common starting point: `0.001` (Adam default). Try: `[0.01, 0.001, 0.0001]`

### Number of layers and neurons

More layers = more capacity to learn complex patterns, but more risk of overfitting.

Rule of thumb: start small, add complexity only if the model is underfitting.

```text
Start:          Dense(32) → Dense(16) → output
Add if needed:  Dense(64) → Dense(32) → Dense(16) → output
```

### Batch size

- Small batches (8–32): noisier updates, can escape local minima, slower per epoch
- Large batches (256–1024): stable updates, faster per epoch, but fewer updates, so they need more epochs

### Dropout rate

- 0.1–0.2: light regularisation
- 0.3–0.5: strong regularisation (useful with limited data)

### Epochs and early stopping

Don't tune epochs manually. Use early stopping with `patience=10–20`.

---

## Systematic tuning approaches

### Manual tuning

Intuition-based: start with defaults, change one thing at a time.

### Grid search

Try all combinations of a pre-defined set. Expensive but thorough.

### Random search

Sample randomly from a hyperparameter space. Often better than grid search at the same budget.

### Keras Tuner (automated)

```bash
pip install keras-tuner
```

```python
import keras_tuner as kt

def build_model(hp):
    units = hp.Int('units', min_value=16, max_value=256, step=16)
    lr = hp.Float('lr', min_value=1e-4, max_value=1e-2, sampling='log')
    ...
```

---

## What to notice when you run it

1. Learning rate sensitivity: compare the loss for 0.1, 0.001 and 0.00001
2. How batch size changes the number of updates, and with it the accuracy after 30 epochs
3. Which hyperparameter combination achieves the best validation accuracy, and how small the lead is

---

## Workshop

You will develop an empirical intuition for the most important neural network hyperparameters. Starting from the distinction between learned weights and settings you choose, you will experiment with learning rate, batch size and architecture search, and see how each affects training speed, stability and final accuracy. Each exercise is self-contained, so you can run them in any order after exercise 1.

Exercise 1 uses the 10-feature dataset from Lesson 3.2. Exercises 2 to 4 use a balanced synthetic dataset with 20 features and 1,600 training samples. Each class is spread over four groups, so the settings make a visible difference.

### Exercises

| # | Lecture                                                             | Lab                                           | Solution                                                                    | What you do                                                          |
|:--|:--------------------------------------------------------------------|:----------------------------------------------|:----------------------------------------------------------------------------|:---------------------------------------------------------------------|
| 1 | [What are hyperparameters?](1_what_are_hyperparameters/lecture.md)  | [Lab](1_what_are_hyperparameters/handson.md)  | [Script](1_what_are_hyperparameters/solution_what_are_hyperparameters.py)   | Inspect weights before and after training, and list every knob       |
| 2 | [Learning rate sensitivity](2_learning_rate_sensitivity/lecture.md) | [Lab](2_learning_rate_sensitivity/handson.md) | [Script](2_learning_rate_sensitivity/solution_learning_rate_sensitivity.py) | Compare learning rates of 0.001, 0.1 and 0.00001                     |
| 3 | [Batch size effects](3_batch_size_effects/lecture.md)               | [Lab](3_batch_size_effects/handson.md)        | [Script](3_batch_size_effects/solution_batch_size_effects.py)               | Compare batch sizes of 32, 512 and the full training set             |
| 4 | [Architecture search](4_architecture_search/lecture.md)             | [Lab](4_architecture_search/handson.md)       | [Script](4_architecture_search/solution_architecture_search.py)             | Run a grid search over units and layers, with results in a DataFrame |

For each exercise, read the lecture, work through the lab, then compare your file with the solution script.

### Run an exercise

Start it in the main folder of the project, the one that holds `curriculum`:

```bash
python curriculum/stage3_neural_networks/04_hyperparameter_tuning/1_what_are_hyperparameters/solution_what_are_hyperparameters.py
```

### Tips

- Exercise 4 trains 9 models, so it takes about two to three minutes in total on a CPU.
- Use `verbose=0` in `model.fit()` inside loops to keep the terminal readable.
- Weights start at random values. The scripts fix the seeds, so your runs repeat exactly. Another TensorFlow version or processor can change the last digits.

**Next: the stage project**

- [packet_classifier.py](../project/packet_classifier.py), a full neural network pipeline on network connection data
- Then [Stage 4: Generative AI](../../stage4_genai/README.md)
- Back to [Stage 3](../README.md)
