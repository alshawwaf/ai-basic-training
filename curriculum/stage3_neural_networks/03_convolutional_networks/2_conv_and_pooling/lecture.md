# Conv2D and MaxPooling2D

> **How to use this page:** Read this page first, then open the [lab](handson.md). The finished script is [solution_conv_and_pooling.py](solution_conv_and_pooling.py).

---

## What you will learn

- How `Conv2D(filters, kernel_size)` slides a filter window over an image
- How `MaxPooling2D(pool_size)` downsamples feature maps
- How to trace spatial dimensions through conv + pooling layers
- Why Conv2D uses dramatically fewer parameters than Dense for the same task

---

## Concept: How a convolutional filter works

A `Conv2D(32, (3,3))` layer creates 32 filters, each of shape 3×3 pixels.

The filter slides across the input image one position at a time. At each position, it computes a dot product (element-wise multiply + sum) plus a bias term.

**Example:** A 3x3 filter on a 6x6 input produces a 4x4 output (6 - 3 + 1 = 4 positions per axis).

<div class="lecture-visual">
  <img src="/static/lecture_assets/cnn_filter_slide.png" alt="Left, a 6×6 grid of numbers with three 3×3 windows outlined in orange, green and violet. Middle, a 3×3 filter with the rows 1 0 -1, 2 0 -2 and 1 0 -1. Right, the 4×4 output map. The three output cells that belong to the windows have the same colours and hold -1, -5 and 5.">
  <div class="vis-caption">Convolution in one picture. At every position the nine numbers in the window are multiplied by the nine filter weights and added up, and a bias is added (0 here). Orange window: 8 + 2×5 + 6 − 3 − 2×9 − 4 = −1. There are 16 positions, so the output is a 4×4 feature map.</div>
</div>

Key insight: **the same filter weights are applied at every position**. This is weight sharing — a "horizontal edge detector" learned once detects horizontal edges everywhere.

---

## Concept: Shape arithmetic

For `Conv2D` with `valid` padding (default) and stride=1:

```text
output_size = input_size - kernel_size + 1
```

| Input | Kernel | Output per filter |
|:------|:------:|:------------------|
| 28×28 |  3×3   | 26×26             |
| 28×28 |  5×5   | 24×24             |
| 26×26 |  3×3   | 24×24             |

For `MaxPooling2D((2,2))`:

```text
output_size = input_size / pool_size, rounded down
```

| Input     | Pool | Output |
|:----------|:-----|:-------|
| **26×26** | 2×2  | 13×13  |
| **13×13** | 2×2  | 6×6    |

**Shape trace through Conv + Pool on MNIST:**

| Layer                 | Output shape | How                                                  |
|:----------------------|:-------------|:-----------------------------------------------------|
| **Input**             | (28, 28, 1)  | Greyscale image                                      |
| **Conv2D(32, (3,3))** | (26, 26, 32) | 28 - 3 + 1 = 26, 32 filters each produce a 26x26 map |
| **MaxPool(2, 2)**     | (13, 13, 32) | 26 / 2 = 13, keep max of each 2x2 block              |

<div class="lecture-visual">
  <img src="/static/lecture_assets/cnn_shape_trace.png" alt="Five boxes connected by arrows from left to right. Grey 'Input (28, 28, 1)'. Cyan 'Conv2D(32) (26, 26, 32)' with the note 28 - 3 + 1 = 26. Orange 'MaxPool(2,2) (13, 13, 32)' with the note 26 / 2 = 13. Cyan 'Conv2D(64) (11, 11, 64)' with the note 13 - 3 + 1 = 11. Orange 'MaxPool(2,2) (5, 5, 64)' with the note 11 / 2 = 5.5, rounded down to 5.">
  <div class="vis-caption">The first block of the table, followed by the second block that Exercise 3 adds. Conv shrinks height and width by <code>kernel − 1</code> and sets the number of channels to the number of filters. Pooling halves height and width, rounded down, and leaves the channels alone.</div>
</div>

---

## Concept: MaxPooling2D

**2x2 MaxPool example:**

Input (4×4), with the maximum of each 2×2 block in bold:

| Col 1 | Col 2 | Col 3 | Col 4 |
|------:|------:|------:|------:|
|     1 | **3** |     2 | **4** |
|     2 |     0 |     1 |     3 |
|     0 | **2** | **3** |     1 |
|     1 |     0 |     0 |     3 |

Output (2×2):

| Col 1 | Col 2 |
|------:|------:|
| **3** | **4** |
| **2** | **3** |

<div class="lecture-visual">
  <img src="/static/lecture_assets/cnn_max_pooling.png" alt="Left, a 4×4 input grid divided into four coloured 2×2 blocks: orange top left, green top right, violet bottom left, red bottom right. An arrow labelled 'MaxPool(2,2), keep max of each block' points to a 2×2 output grid with the values 3, 4, 2 and 3 in the matching colours.">
  <div class="vis-caption">The same example in colour. From each 2×2 block only the largest value is kept. There is nothing to learn in this step: it is just a maximum.</div>
</div>

Benefits:

- Reduces spatial dimensions (less computation for later layers)
- Provides small-translation invariance (a feature slightly shifted still activates)
- No learnable parameters (just a max operation)

> **Want to go deeper?** [Pooling layer (Wikipedia)](https://en.wikipedia.org/wiki/Convolutional_neural_network#Pooling_layer)

---

## Concept: Parameter count

```text
Conv2D(32, (3,3)) on 1-channel (greyscale) input:
  weight params: 3 × 3 × 1_channel × 32_filters = 288
  bias params: 32_filters = 32
  TOTAL: 320 parameters

Dense(32) on flat 784-pixel input:
  weight params: 784 × 32 = 25,088
  bias params: 32
  TOTAL: 25,120 parameters

Ratio: 25,120 / 320 = 78.5. Dense needs over 78 times as many parameters for 32 units as Conv2D needs for 32 filters.
```

---

## What each task asks you to do

### Task 1: Build Conv + pool and trace shapes

Build `Conv2D(32,(3,3),relu) → MaxPooling2D((2,2))` and call `model.summary()`. Trace: input (28,28,1) → after conv (26,26,32) → after pool (13,13,32). Print the arithmetic manually.

### Task 2: Count parameters

Manually compute Conv2D parameter count: `3×3×1×32 + 32 = 320`. Compare to Dense equivalent: `784×32 + 32 = 25,120`. Print the ratio: Dense needs about 78 times as many.

### Task 3: Visualise image and explain filters

Display the first MNIST test image. Print pixel values in a small region. Explain conceptually what filters look for (edges, corners, curves).

### Task 4: Compare kernel sizes (3,3) vs (5,5) (bonus)

Rebuild with a 5×5 kernel. Compare output shapes and parameter counts. Larger kernels see bigger context but have more parameters and produce smaller output maps.

---

## Common mistakes

- **Confusing filter count with parameter count**: 32 filters does NOT mean 32 parameters. Each filter has `kernel_h × kernel_w × channels` weights plus 1 bias. For Conv2D(32,(3,3)) on greyscale that is 10 per filter and `320` in total.
- **Adding MaxPooling before Conv2D**: MaxPooling goes AFTER Conv2D. The Conv2D creates the feature maps; MaxPooling downsamples them.

**Next step**

- Do the [lab](handson.md)
- Back to the [lesson index](../README.md)
