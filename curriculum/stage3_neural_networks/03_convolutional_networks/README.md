# Convolutional Neural Networks

A CNN slides small filters over a grid of data and finds the same pattern wherever it appears. You will build one for handwritten digits, then use the same idea to look at malware.

---

## Concept: Networks that see

A standard Dense layer treats all inputs equally — it doesn't know that pixel (10,10) is adjacent to pixel (10,11). A **Convolutional Neural Network** exploits the *spatial structure* of data.

Instead of connecting every neuron to every input, a CNN slides a small **filter** (kernel) across the input and detects local patterns wherever they appear.

---

## How a convolution works

At each position the filter is multiplied with the patch under it, value by value, and the products are added up. Here the 3×3 patch matches the filter exactly:

```text
Patch        Filter       Sum of element-wise products
1 0 1        1 0 1
0 1 0   *    0 1 0   =    1+0+1 + 0+1+0 + 1+0+1 = 5
1 0 1        1 0 1
```

The same filter slides over the *entire* image. If it detects an edge in the top-left, it will also detect the same edge in the bottom-right. This is **weight sharing**. Pooling then makes the network tolerant to small shifts.

---

## CNN architecture

| Layer                             | Role                                                    |
|:----------------------------------|:--------------------------------------------------------|
| `Conv2D(32, (3, 3))` + ReLU       | 32 feature maps: what is in each region?                |
| `MaxPooling2D((2, 2))`            | Downsample and keep the strongest activations           |
| `Conv2D(64, (3, 3))` + ReLU       | 64 higher-level feature maps                            |
| `MaxPooling2D((2, 2))`            | Downsample again                                        |
| `Flatten()`                       | Turn the 2D feature maps into one vector                |
| `Dense(128)` + ReLU               | Combine the features                                    |
| `Dense(10)` + softmax             | Class probabilities                                     |

---

## Security applications of CNNs

While CNNs are known for image tasks, they're used in security for:

- **Malware visualisation** — convert binary files to grayscale images; malware families have distinct visual patterns
- **Network traffic fingerprinting** — treat packet sequences as 1D signals
- **Log analysis** — treat log sequences as temporal data
- **CAPTCHA solving** (offensive/research)

---

## Key Keras API

```python
keras.layers.Conv2D(32, (3, 3), activation='relu', input_shape=(28, 28, 1))
keras.layers.MaxPooling2D((2, 2))
keras.layers.Flatten()
keras.layers.Dense(128, activation='relu')
```

---

## What to notice when you run it

1. The model summary — notice how many parameters are in the Conv layers vs Dense layers
2. The training accuracy: the CNN reaches about 97% on the 6,000 images the lab uses. On all 60,000 images it reaches about 99%
3. The Dense and CNN test accuracy side by side: 0.907 against 0.969
4. The shuffled pixels in exercise 1: why does the Dense model not care?

---

## Workshop

You will start by understanding why Dense layers fail on images, then build the core components of a CNN (Conv2D and MaxPooling2D), assemble a full CNN and train it on MNIST handwritten digits. Finally you explore the direct connection to cybersecurity: malware binaries rendered as greyscale images for visual classification.

The workshop uses the MNIST dataset of 28×28 greyscale digits. The training labs use the first 6,000 training images, to keep the run short, and all 10,000 test images. The labs include the data loading and preprocessing code, so do not modify it.

### Exercises

| # | Lecture                                                             | Lab                                               | Solution                                                                            | What you do                                                        |
|:--|:--------------------------------------------------------------------|:--------------------------------------------------|:------------------------------------------------------------------------------------|:-------------------------------------------------------------------|
| 1 | [Why Dense fails on images](1_why_dense_fails_on_images/lecture.md) | [Lab](1_why_dense_fails_on_images/handson.md)     | [Script](1_why_dense_fails_on_images/solution_why_dense_fails_on_images.py)         | Train a Dense baseline and see that it ignores where pixels are    |
| 2 | [Conv2D and MaxPooling2D](2_conv_and_pooling/lecture.md)            | [Lab](2_conv_and_pooling/handson.md)              | [Script](2_conv_and_pooling/solution_conv_and_pooling.py)                           | Slide filters, downsample and trace the shapes                     |
| 3 | [Build and train a CNN](3_build_and_train_cnn/lecture.md)           | [Lab](3_build_and_train_cnn/handson.md)           | [Script](3_build_and_train_cnn/solution_build_and_train_cnn.py)                     | Train the full CNN on MNIST and compare it with the Dense baseline |
| 4 | [Malware visualisation](4_malware_visualisation_context/lecture.md) | [Lab](4_malware_visualisation_context/handson.md) | [Script](4_malware_visualisation_context/solution_malware_visualisation_context.py) | Turn binaries into images and compare family patterns              |

For each exercise, read the lecture, work through the lab, then compare your file with the solution script.

### Run an exercise

Start it in the main folder of the project, the one that holds `curriculum`:

```bash
python curriculum/stage3_neural_networks/03_convolutional_networks/1_why_dense_fails_on_images/solution_why_dense_fails_on_images.py
```

### Tips

- MNIST downloads automatically on the first run (about 11 MB) and is cached locally.
- Exercise 3 trains two CNNs. Together they take one to four minutes without a GPU, depending on your PC.
- Exercise 4 needs only NumPy and Matplotlib, with no TensorFlow download.

**Next lesson**

- [Lesson 3.4: Hyperparameter tuning](../04_hyperparameter_tuning/README.md), to tune your network systematically
- Back to [Stage 3](../README.md)
