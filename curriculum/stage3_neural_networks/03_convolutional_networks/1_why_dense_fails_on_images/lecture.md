# Why Dense Fails on Images

Move a handwritten 4 two pixels to the right and you still read a 4. A Dense network often does not. It never learned what a 4 looks like, only which pixels are usually bright. That matters for every kind of data where position and neighbourhood carry meaning, from pictures to the bytes of a program file.

## What a Dense layer receives

The lab uses MNIST, a set of handwritten digits. Each picture is a grid of 28 × 28 grey pixels with values from 0 to 1. A Dense layer cannot take a grid, so the rows are laid end to end into one list of 784 numbers. This is called **flattening**.

The next picture shows the same digit before and after. On the left you see a 9. On the right the shape is gone, because pixels that stood above each other are now 28 places apart.

<div class="lecture-visual"><img src="/static/lecture_assets/cnn_image_vs_flat.png" alt="Left: a handwritten 9 as a 28 by 28 image. Right: the same 784 pixel values as a bar chart over the pixel index, a row of narrow peaks."><div class="vis-caption">One test image, shown twice. No value was lost, only the arrangement. A Dense layer has no way to know that index 401 and index 429 touch each other.</div></div>

Each of the 128 neurons in the lab's Dense layer has its own weight for each of the 784 pixels. So a neuron learns statements such as "pixels 401 and 402 are bright in many threes". It cannot learn "there is a curve", because a curve somewhere else lights up other pixels with other weights.

## How far a shifted digit gets

MNIST hides this weakness, because every digit was centred when the set was made. The Dense network of the lab reads 0.907 of the test digits correctly. The table shows what happens when all 10,000 test digits move to the right and nothing is trained again.

| Shift to the right | Dense network | CNN from the third lab |
|:--|:--|:--|
| none | 0.907 | 0.969 |
| 1 pixel | 0.856 | 0.957 |
| 2 pixels | 0.667 | 0.906 |
| 3 pixels | 0.465 | 0.729 |
| 5 pixels | 0.143 | 0.312 |

At 5 pixels the Dense network is close to guessing, which gives 0.10. The CNN holds on longer, and the reason is the next step of this lesson: it uses one small detector at every position. It is not immune, though. Its last layers are Dense as well, and they still expect the digit near the centre.

## The shuffle test

Here is a stricter test. Pick one random order of the 784 pixels and rearrange every picture in the same way. For you the digits turn into noise, as the picture shows.

<div class="lecture-visual"><img src="/static/lecture_assets/cnn_shuffled_pixels.png" alt="Left: a clear handwritten 9. Right: the same pixel values in shuffled positions, scattered over the whole image like noise."><div class="vis-caption">Both images hold the same 784 values. The shuffle is the same for all images, so every pixel still means the same thing, but neighbours are no longer neighbours.</div></div>

Now train two new networks on the shuffled digits. The Dense network scores 0.910, as good as before. It lost nothing, because it never used the arrangement. A CNN trained in the same way falls from about 0.97 to about 0.88, below the Dense network. The arrangement was its advantage, and the shuffle took it away.

This is also the rule for choosing. A CNN pays off when neighbouring values belong together. In a table of features such as port, bytes and duration, the order of the columns means nothing, so a CNN has nothing to find there.

> **Security angle:** Think of signatures. A rule that says "these four bytes at offset 0x1F0" works like a Dense layer: it fails as soon as an attacker inserts one byte before them. A rule that searches for the four bytes at any offset is a filter. When a vendor describes a deep-learning engine, ask the same question: what happens when the pattern moves?

<!-- -->

> **Takeaway:** A Dense network learns which pixel is bright, not which shape is there. Where neighbours matter, use a model that looks at neighbours.
