# First Neural Network in Keras

You build a small network in Keras, train it on attack data with few attacks, read its loss curves and compare it with logistic regression. At the end you know what each Keras call does and when a network is worth its cost.

The data set is synthetic: 2,000 connections with ten features, 90% benign and 10% attacks. 5% of the rows get a random label, so about 12% end up marked as attacks.

## The eight steps

There is one lecture for each step. The labs come in four scripts; the first three are split over two steps.

| Step | Lecture | Lab | Solution |
|:--|:--|:--|:--|
| What is a Neuron? | [Read](1_from_numpy_to_keras/lecture.md) | [Tasks 1 and 2](1_from_numpy_to_keras/handson.md) | [Script 1](1_from_numpy_to_keras/solution_from_numpy_to_keras.py) |
| Activation Functions | [Read](1b_activation_functions/lecture.md) | [Tasks 3 and 4](1b_activation_functions/handson.md) | Script 1 |
| Build a Network | [Read](2_build_the_network/lecture.md) | [Tasks 1 and 2](2_build_the_network/handson.md) | [Script 2](2_build_the_network/solution_build_the_network.py) |
| The Forward Pass | [Read](2b_forward_pass/lecture.md) | [Tasks 3 and 4](2b_forward_pass/handson.md) | Script 2 |
| The Training Loop | [Read](3_compile_and_train/lecture.md) | [Tasks 1 and 2](3_compile_and_train/handson.md) | [Script 3](3_compile_and_train/solution_compile_and_train.py) |
| Overfitting | [Read](3b_overfitting/lecture.md) | [Tasks 3 and 4](3b_overfitting/handson.md) | Script 3 |
| Neural Net vs Baseline | [Read](4_evaluate_and_improve/lecture.md) | [All tasks](4_evaluate_and_improve/handson.md) | [Script 4](4_evaluate_and_improve/solution_evaluate_and_improve.py) |
| When to Go Deep | [Read](5_when_to_go_deep/lecture.md) | | |

## Before you start

If you want to see the arithmetic first, work through the [foundation scripts](../foundations/1_basic_neuron.py). They build neurons, layers and a forward pass in plain NumPy.

Install the libraries once:

```bash
pip install tensorflow nnfs numpy pandas scikit-learn matplotlib
```

Run a solution from the main folder of the project, the one that holds `curriculum`:

```bash
cd curriculum/stage3_neural_networks/01_first_neural_network
python 1_from_numpy_to_keras/solution_from_numpy_to_keras.py
```

Keras prints processor information at the start and a warning about `input_shape`. You can ignore both. Every script sets its seeds, so two runs on one PC print the same numbers.

The lesson continues with [Deeper Networks & Dropout](../02_dropout_regularisation/README.md).
