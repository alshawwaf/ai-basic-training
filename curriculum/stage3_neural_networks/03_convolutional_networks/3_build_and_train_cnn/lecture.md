# Build and Train a CNN

> **How to use this page:** Read this page first, then open the [lab](handson.md). The finished script is [solution_build_and_train_cnn.py](solution_build_and_train_cnn.py).

---

## What you will learn

- How to assemble a full CNN from the building blocks covered in Exercise 2
- How to train and evaluate the CNN on MNIST digit classification
- How CNN accuracy compares to the Dense baseline (slower to train, higher accuracy)
- How to read CNN training curves

---

## Concept: Complete CNN architecture

The standard pattern for image classification:

<div class="lecture-visual">
  <img src="/static/lecture_assets/cnn_full_architecture.png" alt="Eight boxes connected by arrows, each with the output shape below it: grey Input (28, 28, 1), cyan Conv2D(32) (26, 26, 32), orange MaxPool (13, 13, 32), cyan Conv2D(64) (11, 11, 64), orange MaxPool (5, 5, 64), violet Flatten (1600,), green Dense(128) (128,), red Dense(10) (10,). The labels above read 'feature extractor (convolutional)' and 'classifier head (Dense)'.">
  <div class="vis-caption">The full CNN with two convolutional layers. Cyan boxes detect features, orange boxes downsample, and the green and red Dense layers classify. Below each box is the shape after that layer.</div>
</div>

Layer by layer:

| Layer                     | Output shape   | What it does                                        |
|:--------------------------|:---------------|:----------------------------------------------------|
| Input                     | `(28, 28, 1)`  | one greyscale image                                 |
| `Conv2D(32, (3,3), relu)` | `(26, 26, 32)` | detects low-level features: edges, corners          |
| `MaxPool2D((2,2))`        | `(13, 13, 32)` | halves the spatial size, keeps the strongest signal |
| `Conv2D(64, (3,3), relu)` | `(11, 11, 64)` | combines edges into curves and digit parts          |
| `MaxPool2D((2,2))`        | `(5, 5, 64)`   | halves spatial size again                           |
| `Flatten()`               | `(1600,)`      | unrolls the 2D feature maps into one long vector    |
| `Dense(128, relu)`        | `(128,)`       | classification reasoning over the detected features |
| `Dense(10, softmax)`      | `(10,)`        | one probability per digit class (0–9)               |

Convolutions shrink each spatial dimension by `kernel - 1` (here `3 - 1 = 2`), and pooling halves it, rounding down (11 becomes 5). Trace those rules once and the shape column above is fully predictable.

---

## Concept: How Conv layers stack

Early convolutional layers learn simple features (edges, gradients).
Later layers combine those simple features into complex ones (loops, straight lines, curves of specific angles).

```text
Conv layer 1:  detects pixel-level gradients (edges)
Conv layer 2:  detects combinations of edges (curves, corners, angles)
Dense head:    maps detected shapes to digit identity
```

This hierarchical feature learning is why CNNs generalise well on images. The convolutional layers are cheap: 320 and 18,496 parameters. The whole CNN is not smaller than the Dense baseline, though (225,034 against 101,770), because most of its parameters sit in the Dense layer after Flatten.

> **Want to go deeper?** [Convolutional neural network (Wikipedia)](https://en.wikipedia.org/wiki/Convolutional_neural_network)

---

## Concept: Flatten layer

Before a Dense layer can process the 2D feature maps, they must be flattened to 1D:

```text
Feature maps: (5, 5, 64) → Flatten → (1600,)
```

`Flatten()` just reshapes the tensor. It has no learnable parameters.

**Flatten — 3D feature maps to a 1D vector**

| Stage                 | Tensor shape                       | Total values        |
|:----------------------|:-----------------------------------|:--------------------|
| After last conv block | `(5, 5, 64)` — 64 maps, each 5 × 5 | `5 × 5 × 64 = 1600` |
| After `Flatten()`     | `(1600,)` — single long vector     | `1600`              |

`Flatten` doesn't *change* any values — it just unrolls the cube into a row, so the next `Dense(128)` layer can see the 1600 numbers as a flat feature vector.

---

## What each task asks you to do

### Task 1: Build and compile

Build the 2-conv CNN described above. Call `model.summary()`. Note the total parameter count (~225,034) and verify the shape trace manually.

### Task 2: Train 5 epochs and compare

Train with `batch_size=128, validation_split=0.1`. After training, call `model.evaluate(X_test, y_test)`. Compare CNN test accuracy to the Dense baseline of 0.907. With 5 epochs on 6,000 images the CNN reaches about 0.97.

<div class="lecture-visual">
  <img src="/static/lecture_assets/cnn_vs_dense_accuracy.png" alt="A bar chart titled 'The CNN beats the Dense baseline (trained on 6,000 images)'. Grey bar, Dense baseline after 3 epochs: 0.9072 with 101,770 parameters. Cyan bar, CNN with 2 convolutional layers after 5 epochs: 0.9688 with 225,034 parameters. Violet bar, CNN with 3 convolutional layers after 5 epochs: 0.9667 with 130,890 parameters. The axis starts at 0.85.">
  <div class="vis-caption">Results of the lab models. The CNN cuts the error from about 9% to about 3%. The third bar is the bonus model of Task 4: one more convolutional layer brings no gain here, but it needs fewer parameters, because the vector after Flatten is shorter. Your last digits may differ a little.</div>
</div>

### Task 3: Plot training curves

Side-by-side: training loss (left) and training accuracy (right), both showing train and validation. The CNN reaches a lower loss than the Dense model.

<div class="lecture-visual">
  <img src="/static/lecture_assets/cnn_training_curves.png" alt="Two line charts for the CNN with 2 convolutional layers over 5 epochs. Left, loss: the training loss falls from about 1.0 to below 0.1, the validation loss from about 0.3 to about 0.1. Right, accuracy: training rises from about 0.74 to about 0.97, validation from about 0.92 to about 0.97. The final test accuracy is 0.969.">
  <div class="vis-caption">Most of the learning happens in the first two epochs. After that the curves flatten, and training and validation stay close together.</div>
</div>

### Task 4: 3 Conv layers (bonus)

Add a third `Conv2D(64,(3,3))` before the Flatten. Trace the size of the maps first: 28 → 26 → 13 → 11 → 5 → 3, so a third 3×3 filter still fits. Compare the accuracy with the 2-layer CNN. On digits this simple the extra layer brings no gain.

---

## Common mistakes

- **Forgetting Flatten() before Dense**: the model still builds, because a Dense layer only works on the last axis. Its output is then `(None, 5, 5, 10)` instead of `(None, 10)`, and `fit()` stops with a shape error.
- **Wrong loss function**: With 10 integer class labels (0-9), use `sparse_categorical_crossentropy`. Use `categorical_crossentropy` only if labels are one-hot encoded.
- **Using `input_shape` on the wrong layer**: Only the first layer needs `input_shape`. All subsequent layers infer their input shape from the previous layer's output.

**Next step**

- Do the [lab](handson.md)
- Back to the [lesson index](../README.md)
