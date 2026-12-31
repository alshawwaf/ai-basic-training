# Stage 3: Neural Networks

A neural network is a stack of small calculations that learns its own features. In this stage you build one, watch it memorise its training data, and learn to stop that. You also see when a simpler model is the better choice.

It builds on stages 1 and 2: logistic regression, overfitting, and the split into training, validation and test data.

## What you can do afterwards

- Explain a neuron, a layer, a loss and a training epoch in plain words.
- Build, train and test a network with Keras.
- Read a loss curve, and act on overfitting with dropout and early stopping.
- Say why image models use convolution, and what malware looks like as an image.
- Tune a network with a plan instead of by luck.

## How a network learns

A neuron multiplies each input by a weight, adds a bias and passes the sum through an activation function. A layer is many neurons side by side. Training repeats four moves: predict, measure the error (the loss), work out each weight's share of it, and move every weight a small step.

## Before lesson 3.1: eight short scripts

These scripts build a network in plain NumPy. They are optional, and they show the arithmetic that Keras hides. Run them in order:

1. [A neuron](foundations/1_basic_neuron.py)
2. [A layer](foundations/2_neuron_layer.py)
3. [The dot product](foundations/3_dot_product.py)
4. [Layers as classes](foundations/4_layers_as_classes.py)
5. [ReLU](foundations/5_relu_activation.py)
6. [Softmax](foundations/6_softmax_activation.py)
7. [Cross-entropy loss](foundations/7_cross_entropy_loss.py)
8. [The full forward pass](foundations/8_full_forward_pass.py)

## The four lessons

7 hours together.

| Lesson | What you do | Time | Slides |
|:--|:--|:--|:--|
| 3.1 [First Neural Network in Keras](01_first_neural_network/README.md) | Build a network and compare it with a simple model | 120 min | [Light](01_first_neural_network/Lecture-10-First-Neural-Network.pptx) · [Dark](01_first_neural_network/Lecture-10-First-Neural-Network-dark.pptx) |
| 3.2 [Deeper Networks & Dropout](02_dropout_regularisation/README.md) | Cause overfitting, then reduce it | 90 min | [Light](02_dropout_regularisation/Lecture-11-Dropout-Regularisation.pptx) · [Dark](02_dropout_regularisation/Lecture-11-Dropout-Regularisation-dark.pptx) |
| 3.3 [Convolutional Neural Networks](03_convolutional_networks/README.md) | Read digits, then program files drawn as images | 120 min | [Light](03_convolutional_networks/Lecture-12-Convolutional-Networks.pptx) · [Dark](03_convolutional_networks/Lecture-12-Convolutional-Networks-dark.pptx) |
| 3.4 [Hyperparameters & Tuning](04_hyperparameter_tuning/README.md) | Test learning rate, batch size and network size | 90 min | [Light](04_hyperparameter_tuning/Lecture-13-Hyperparameter-Tuning.pptx) · [Dark](04_hyperparameter_tuning/Lecture-13-Hyperparameter-Tuning-dark.pptx) |

## The project: a connection classifier

[packet_classifier.py](project/packet_classifier.py) uses the methods of the first two lessons. Despite its name, each row is a whole connection, not a packet.

- **Network or random forest:** the test AUC is 0.989 against 0.985. On a table of features the simpler model is almost as good.
- **When attacks are rare:** the script then classifies 20,000 new connections, 1% of them attacks. At a threshold of 0.50 it raises 669 alerts, and 480 are false.
- **A stricter threshold:** at 0.90 there are 249 alerts with 74 false ones, but 25 of the 200 attacks pass.

## Set up

```bash
pip install tensorflow nnfs numpy pandas scikit-learn matplotlib
```

Scripts 5, 6 and 8 take their practice data from the package `nnfs`.

## Where to go from here

- **Start:** [First Neural Network in Keras](01_first_neural_network/README.md)
- **Next stage:** [Stage 4: Generative AI](../stage4_genai/README.md), with networks that write text
- **Previous stage:** [Stage 2: Intermediate ML](../stage2_intermediate/README.md)
