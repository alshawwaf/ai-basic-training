# Why Dense Fails on Images

> **How to use this page:** Read this page first, then open the [lab](handson.md). The finished script is [solution_why_dense_fails_on_images.py](solution_why_dense_fails_on_images.py).

---

## What you will learn

- Why flattening an image to a 1D vector destroys spatial structure
- How Dense layers still get decent accuracy on MNIST despite spatial blindness
- How to count the massive parameter cost of treating images as flat vectors
- The definitive experiment: shuffled pixels don't hurt Dense accuracy (but they take away a CNN's advantage)

---

## Concept: What Dense "sees"

A 28×28 greyscale image has 784 pixels. Flattening turns it into a 784-element array: `[0.0, 0.0, 0.12, 0.85, 0.95, 0.71, 0.0, ...]`

<div class="lecture-visual">
  <img src="/static/lecture_assets/cnn_image_vs_flat.png" alt="Two side-by-side panels of the same MNIST digit. Left panel, titled 'What you see — 28 × 28 image (digit: 9)': a greyscale image of a handwritten 9 with a cyan border. Right panel, titled 'What Dense sees — 784 numbers, no spatial relationship': a bar chart of the 784 pixel values from 0.0 to 1.0, with groups of tall bars between about index 180 and 720.">
  <div class="vis-caption">The same MNIST digit shown two ways. You see a 9. A Dense layer sees 784 brightness numbers. Pixel 0 and pixel 1 are no more "neighbours" to it than pixel 0 and pixel 783.</div>
</div>

Dense doesn't know pixel 3 is next to pixel 4. It doesn't know they form an edge. It just knows "when index 3 is high, index 4 is usually also high" — a correlation without geometry.

A Dense layer with `input_shape=(784,)` and 128 units learns:

- "When pixel 401 is bright AND pixel 402 is bright AND pixel 415 is bright → probably digit 3"

It can learn this pattern but must learn it separately for every position in the image. No generalisation across positions.

---

## Concept: Spatial invariance, and what Dense misses

If the digit "3" slides a few pixels to the right, most of the pixel correlations a Dense layer learned no longer fit. It does not know that this is the same shape in another place.

A Conv2D filter learns **one detector** (e.g., "curved line") and applies it at **every position**. If the "3" shifts right, the same filter still detects it.

| Scenario              | Dense layer                                    | Conv2D layer                                                       |
|:----------------------|:-----------------------------------------------|:-------------------------------------------------------------------|
| "3" centred in image  | Learned — recognises it                        | Learned — recognises it                                            |
| "3" shifted 1px right | Drops from 0.91 to 0.86                       | Barely changes: 0.97 to 0.96                                       |
| "3" shifted 3px right | Drops to 0.46                                  | Drops to 0.73, because the Dense head still depends on position    |
| "3" shifted 5px right | Drops to 0.14, about the same as guessing      | Drops to 0.31: better, but no longer useful                        |

The numbers are test accuracies of the two lab models when every test digit is moved to the right.

> Conv2D finds a feature **anywhere** through weight sharing: one detector applied everywhere. Pooling adds tolerance to small shifts. The CNN as a whole is shift-tolerant, not shift-proof. Dense must learn separate weights for every position.

This is why a convolutional layer uses dramatically fewer parameters:

| Architecture                | Parameters (for MNIST)         |
|:----------------------------|:-------------------------------|
| Dense(128) on 784 pixels    | 100,480                        |
| Conv2D(32,(3,3)) on 28×28×1 | 320 (288 weights + 32 biases)  |

<div class="lecture-visual">
  <img src="/static/lecture_assets/cnn_dense_vs_cnn_params.png" alt="Bar chart titled 'Parameter cost — Dense vs Conv2D for the same MNIST input'. The left red bar, 'Dense(128) on flat 784', reaches 100,480. The right bar, 'Conv2D(32, 3×3) on 28×28×1', is too small to see and is labelled 320. Orange text reads 'Dense uses 314× more parameters'.">
  <div class="vis-caption">Same MNIST input, two layer choices. The Dense layer learns a separate weight for every pair of pixel and neuron, over 100,000 parameters. The Conv2D layer with 32 filters reuses the same 3×3 weights at every position and needs 320.</div>
</div>

> **Want to go deeper?** [Convolutional neural network (Wikipedia)](https://en.wikipedia.org/wiki/Convolutional_neural_network)

---

## What each task asks you to do

### Task 1: Build and train Dense baseline

Build `Dense(128, relu) → Dense(10, softmax)` with flattened 784-pixel input. Train 3 epochs. Record the test accuracy (0.907 on the lab's 6,000 training images). Dense does quite well on MNIST, but the CNN in Exercise 3 beats it clearly.

### Task 2: Count Dense parameters

Print `model.summary()` and manually verify: `(784 × 128) + 128 = 100,480` for the first layer alone. This massive parameter count is the cost of not using spatial structure.

### Task 3: Visualise the two representations

Plot the same image as a 28×28 grid and as a flat bar chart. This makes visually concrete what Dense vs CNN "sees".

### Task 4: Shuffle pixels (bonus)

Apply a random permutation to all pixels in all images (same permutation for train and test). Retrain Dense — accuracy is nearly identical! Dense truly has no spatial awareness; pixel positions are arbitrary to it. The same shuffle costs a CNN far more: trained on shuffled digits, the CNN from Exercise 3 scores about 0.88 instead of 0.97, which is below the Dense model.

<div class="lecture-visual">
  <img src="/static/lecture_assets/cnn_shuffled_pixels.png" alt="Two images side by side under the heading 'Trained on either version, Dense scores about the same'. Left, titled 'Original — humans see 9': a clean greyscale digit 9. Right, titled 'Same pixels, shuffled positions': the same pixel values scattered over the whole image like noise.">
  <div class="vis-caption">The shuffle test. The right image holds exactly the same 784 pixel values as the left one, in other positions. A Dense network trained on either version reaches almost the same accuracy, because it never knew where the pixels were.</div>
</div>

---

## Common mistakes

- **Using the result of `evaluate()` as one number**: `model.evaluate()` returns a list `[loss, metric]`. Unpack both, or use `_` for the loss.
- **Mixing X_train and X_train_flat**: Make sure the Dense model uses the flat version `(n, 784)` and the CNN uses the 4D version `(n, 28, 28, 1)`.

**Next step**

- Do the [lab](handson.md)
- Back to the [lesson index](../README.md)
