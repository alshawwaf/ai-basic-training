# Stage 3 — Neural Networks

Start with the foundation scripts, which build a network in plain NumPy. Then work through the four Keras lessons in order. Each lesson folder holds a slide deck, a lecture and a lab per exercise, and a solution script.

---

## Goal

Build neural networks step by step — understanding exactly what each layer, activation, and loss function does — then apply that knowledge using Keras to build practical security classifiers.

---

## Key concepts

### What is a neuron?

A neuron takes inputs, multiplies each by a weight, sums them up, adds a bias, and passes the result through an activation function:

```text
output = activation( sum(inputs × weights) + bias )
```

Stack thousands of these together and you get a neural network.

### What are weights and biases?

- **Weights** — how much each input matters (the model learns these during training)
- **Bias** — a constant offset so the neuron can fire even when all inputs are zero
- Training = adjusting weights and biases until the network makes accurate predictions

### What is an activation function?

Without activation functions, a deep network collapses into a single linear equation — no matter how many layers you stack. Activation functions introduce non-linearity, allowing the network to learn complex patterns.

| Function    | Formula              | Used for                                    |
|:------------|:---------------------|:--------------------------------------------|
| **ReLU**    | max(0, x)            | Hidden layers (most common)                 |
| **Softmax** | exp(x) / sum(exp(x)) | Output layer for multi-class classification |
| **Sigmoid** | 1 / (1 + exp(-x))    | Output layer for binary classification      |

### What is loss?

Loss measures how wrong the model is. Training = minimising loss via backpropagation and gradient descent.

---

## How training works

```text
Input features
      ↓
[Layer 1: Dense + ReLU]    ← learns low-level patterns
      ↓
[Layer 2: Dense + ReLU]    ← learns combinations of patterns
      ↓
[Output Layer: Sigmoid]    ← outputs probability of attack
      ↓
Loss (how wrong are we?)
      ↓
Backpropagation (adjust weights to reduce loss)
      ↓
Repeat for N epochs
```

1. **Forward pass:** the first Dense layer learns low-level patterns, the next one learns combinations of them, and the sigmoid output gives the probability of an attack.
2. **Loss:** measures how wrong that probability is.
3. **Backpropagation:** works out how much each weight contributed to the error.
4. **Update:** moves every weight a small step, then the loop repeats for N epochs.

---

## Lessons

### Foundations: a network from scratch

Eight scripts in the `foundations` folder. Run them in order before Lesson 3.1. Scripts 5, 6 and 8 take their practice data from the `nnfs` package, so install the dependencies below first.

| #   | Script                                                         | What you build             |
|:----|:---------------------------------------------------------------|:---------------------------|
| 1   | [1_basic_neuron.py](foundations/1_basic_neuron.py)             | Your first neuron          |
| 2   | [2_neuron_layer.py](foundations/2_neuron_layer.py)             | A layer of neurons         |
| 3   | [3_dot_product.py](foundations/3_dot_product.py)               | Vectorising with NumPy     |
| 4   | [4_layers_as_classes.py](foundations/4_layers_as_classes.py)   | Layers as Python classes   |
| 5   | [5_relu_activation.py](foundations/5_relu_activation.py)       | The ReLU activation        |
| 6   | [6_softmax_activation.py](foundations/6_softmax_activation.py) | The softmax activation     |
| 7   | [7_cross_entropy_loss.py](foundations/7_cross_entropy_loss.py) | Cross-entropy loss         |
| 8   | [8_full_forward_pass.py](foundations/8_full_forward_pass.py)   | The full network with loss |

### Keras lessons

| Lesson | Topic                                                             | What it covers                                                                           | Slides                                                                   |
|:-------|:------------------------------------------------------------------|:-----------------------------------------------------------------------------------------|:-------------------------------------------------------------------------|
| 3.1    | [First neural network](01_first_neural_network/README.md)         | Build, compile and train a network with Keras                                            | [Light](01_first_neural_network/Lecture-10-First-Neural-Network.pptx) · [Dark](01_first_neural_network/Lecture-10-First-Neural-Network-dark.pptx)     |
| 3.2    | [Dropout and regularisation](02_dropout_regularisation/README.md) | See overfitting happen, then reduce it with dropout, batch normalisation and early stopping | [Light](02_dropout_regularisation/Lecture-11-Dropout-Regularisation.pptx) · [Dark](02_dropout_regularisation/Lecture-11-Dropout-Regularisation-dark.pptx) |
| 3.3    | [Convolutional networks](03_convolutional_networks/README.md)     | Build a CNN for MNIST, then look at malware as images                                    | [Light](03_convolutional_networks/Lecture-12-Convolutional-Networks.pptx) · [Dark](03_convolutional_networks/Lecture-12-Convolutional-Networks-dark.pptx) |
| 3.4    | [Hyperparameter tuning](04_hyperparameter_tuning/README.md)       | Learning rate, batch size and a grid search over architectures                           | [Light](04_hyperparameter_tuning/Lecture-13-Hyperparameter-Tuning.pptx) · [Dark](04_hyperparameter_tuning/Lecture-13-Hyperparameter-Tuning-dark.pptx)   |

### Exercises of Lesson 3.1

| Exercise                | Lecture                                                           | Lab                                                             |
|:------------------------|:------------------------------------------------------------------|:----------------------------------------------------------------|
| 1. From NumPy to Keras  | [Read](01_first_neural_network/1_from_numpy_to_keras/lecture.md)  | [Do](01_first_neural_network/1_from_numpy_to_keras/handson.md)  |
| 2. Build the Network    | [Read](01_first_neural_network/2_build_the_network/lecture.md)    | [Do](01_first_neural_network/2_build_the_network/handson.md)    |
| 3. Compile and Train    | [Read](01_first_neural_network/3_compile_and_train/lecture.md)    | [Do](01_first_neural_network/3_compile_and_train/handson.md)    |
| 4. Evaluate and Improve | [Read](01_first_neural_network/4_evaluate_and_improve/lecture.md) | [Do](01_first_neural_network/4_evaluate_and_improve/handson.md) |

### Exercises of Lesson 3.2

| Exercise                   | Lecture                                                                | Lab                                                                  |
|:---------------------------|:-----------------------------------------------------------------------|:---------------------------------------------------------------------|
| 1. Demonstrate Overfitting | [Read](02_dropout_regularisation/1_demonstrate_overfitting/lecture.md) | [Do](02_dropout_regularisation/1_demonstrate_overfitting/handson.md) |
| 2. Add Dropout             | [Read](02_dropout_regularisation/2_add_dropout/lecture.md)             | [Do](02_dropout_regularisation/2_add_dropout/handson.md)             |
| 3. Batch Normalisation     | [Read](02_dropout_regularisation/3_batch_normalisation/lecture.md)     | [Do](02_dropout_regularisation/3_batch_normalisation/handson.md)     |
| 4. Early Stopping          | [Read](02_dropout_regularisation/4_early_stopping/lecture.md)          | [Do](02_dropout_regularisation/4_early_stopping/handson.md)          |

### Exercises of Lesson 3.3

| Exercise                         | Lecture                                                                      | Lab                                                                        |
|:---------------------------------|:-----------------------------------------------------------------------------|:---------------------------------------------------------------------------|
| 1. Why Dense Fails on Images     | [Read](03_convolutional_networks/1_why_dense_fails_on_images/lecture.md)     | [Do](03_convolutional_networks/1_why_dense_fails_on_images/handson.md)     |
| 2. Conv2D and MaxPooling2D       | [Read](03_convolutional_networks/2_conv_and_pooling/lecture.md)              | [Do](03_convolutional_networks/2_conv_and_pooling/handson.md)              |
| 3. Build and Train a CNN         | [Read](03_convolutional_networks/3_build_and_train_cnn/lecture.md)           | [Do](03_convolutional_networks/3_build_and_train_cnn/handson.md)           |
| 4. Malware Visualisation Context | [Read](03_convolutional_networks/4_malware_visualisation_context/lecture.md) | [Do](03_convolutional_networks/4_malware_visualisation_context/handson.md) |

### Exercises of Lesson 3.4

| Exercise                     | Lecture                                                                 | Lab                                                                   |
|:-----------------------------|:------------------------------------------------------------------------|:----------------------------------------------------------------------|
| 1. What Are Hyperparameters? | [Read](04_hyperparameter_tuning/1_what_are_hyperparameters/lecture.md)  | [Do](04_hyperparameter_tuning/1_what_are_hyperparameters/handson.md)  |
| 2. Learning Rate Sensitivity | [Read](04_hyperparameter_tuning/2_learning_rate_sensitivity/lecture.md) | [Do](04_hyperparameter_tuning/2_learning_rate_sensitivity/handson.md) |
| 3. Batch Size Effects        | [Read](04_hyperparameter_tuning/3_batch_size_effects/lecture.md)        | [Do](04_hyperparameter_tuning/3_batch_size_effects/handson.md)        |
| 4. Architecture Search       | [Read](04_hyperparameter_tuning/4_architecture_search/lecture.md)       | [Do](04_hyperparameter_tuning/4_architecture_search/handson.md)       |

### Project

[packet_classifier.py](project/packet_classifier.py): a neural network that classifies network connections, using the methods of Lessons 3.1 and 3.2. Each row of the data describes one whole connection, not a single packet. The generated classes overlap, so the result is good but not perfect:

- **Network or random forest:** the network reaches a test AUC of 0.989, the random forest 0.985. On a table of features the simpler model is almost as good.
- **From the test set to a real network:** the script then classifies 20,000 newly generated connections, of which only 1% are attacks. At a threshold of 0.50 it raises 669 alerts, and 480 of them are false alarms.
- **Threshold:** at 0.90 there are 249 alerts with 74 false alarms, but 25 of the 200 attacks are missed.

---

## Dependencies

```bash
pip install tensorflow nnfs numpy pandas scikit-learn matplotlib
```

**Start here**

- [1_basic_neuron.py](foundations/1_basic_neuron.py), then [Lesson 3.1](01_first_neural_network/README.md)
- After the project, go on to [Stage 4: Generative AI](../stage4_genai/README.md)
