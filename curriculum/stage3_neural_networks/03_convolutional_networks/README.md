# Convolutional Neural Networks

A convolutional neural network (CNN) slides small filters over an image and finds the same pattern wherever it appears. In this lesson you build one for handwritten digits. Then you apply the idea to something closer to your work: program files, drawn as images.

## What you build

You start with a Dense network that reads digits and see what it cannot know. After four steps you have a CNN that makes a third of its mistakes: 0.969 test accuracy against 0.907, trained on the same 6,000 images.

| Step | What it covers | Files |
|:--|:--|:--|
| Why Dense Fails on Images | Flattening, shifted digits, shuffled pixels | [Lecture](1_why_dense_fails_on_images/lecture.md), [lab](1_why_dense_fails_on_images/handson.md), [solution](1_why_dense_fails_on_images/solution_why_dense_fails_on_images.py) |
| Conv2D and MaxPooling | Filters, feature maps, shapes and weights | [Lecture](2_conv_and_pooling/lecture.md), [lab](2_conv_and_pooling/handson.md), [solution](2_conv_and_pooling/solution_conv_and_pooling.py) |
| Build and Train a CNN | The full network against the Dense baseline | [Lecture](3_build_and_train_cnn/lecture.md), [lab](3_build_and_train_cnn/handson.md), [solution](3_build_and_train_cnn/solution_build_and_train_cnn.py) |
| Malware as Images | Bytes as pixels, families, packing, false alarms | [Lecture](4_malware_visualisation_context/lecture.md), [lab](4_malware_visualisation_context/handson.md), [solution](4_malware_visualisation_context/solution_malware_visualisation_context.py) |

## Run a solution

Run the scripts from the main folder of the project, the one that holds `curriculum`:

```bash
cd curriculum/stage3_neural_networks/03_convolutional_networks
python 1_why_dense_fails_on_images/solution_why_dense_fails_on_images.py
```

- MNIST, the set of handwritten digits, downloads on the first run (about 11 MB) and then stays on your PC.
- The training labs use the first 6,000 of its 60,000 training images, to keep the runs short, and all 10,000 test images.
- The third lab trains two CNNs. Without a graphics card that takes one to four minutes.
- The fourth lab needs only NumPy and Matplotlib. It contains no malware: all its patterns are drawn by code.

The lesson before this one is [Deeper Networks & Dropout](../02_dropout_regularisation/README.md). The next one, [Hyperparameters & Tuning](../04_hyperparameter_tuning/README.md), shows how to choose settings such as the number of filters with a plan.
