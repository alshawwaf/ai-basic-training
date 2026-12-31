# Hyperparameters & Tuning

Training finds the weights of a network. Everything around that is your choice: how large each correction is, how many rows are read before it, how big the network is. This lesson shows what these settings do and how to search for good ones without fooling yourself.

In the lab, the same network on the same data reaches 90% validation accuracy with one learning rate and about 62% with two others.

## The four steps

| Step | Lecture | Lab | Solution | What you do |
|:--|:--|:--|:--|:--|
| What Are Hyperparameters? | [Read](1_what_are_hyperparameters/lecture.md) | [Lab](1_what_are_hyperparameters/handson.md) | [Script](1_what_are_hyperparameters/solution_what_are_hyperparameters.py) | Watch weights change, list every setting, measure luck |
| Learning Rate Sensitivity | [Read](2_learning_rate_sensitivity/lecture.md) | [Lab](2_learning_rate_sensitivity/handson.md) | [Script](2_learning_rate_sensitivity/solution_learning_rate_sensitivity.py) | Compare 0.001, 0.1 and 0.00001 |
| Batch Size Effects | [Read](3_batch_size_effects/lecture.md) | [Lab](3_batch_size_effects/handson.md) | [Script](3_batch_size_effects/solution_batch_size_effects.py) | Compare 32, 512 and all rows in one batch |
| Architecture Search | [Read](4_architecture_search/lecture.md) | [Lab](4_architecture_search/handson.md) | [Script](4_architecture_search/solution_architecture_search.py) | Train nine networks and choose one |

Do the first step first; the other three can be done in any order. Together they take about 90 minutes.

## A sensible order for tuning

1. Start with the defaults: Adam, learning rate 0.001, batch size 32, a small network.
2. Find a learning rate that makes the loss fall smoothly. Move in factors of ten.
3. Enlarge the network only if it does badly on its training data, too.
4. Let early stopping choose the number of epochs.
5. Repeat the best setting with several seeds, then score it once on data it has never seen.

## The data

The first lab uses the ten-feature data set of the lesson First Neural Network in Keras. The other three use a synthetic set with 20 features and 1,600 training rows, half of them attacks. Each class is spread over four groups, so the settings make a visible difference.

## Run a solution

Start it in the main folder of the project, the one that holds `curriculum`:

```bash
cd curriculum/stage3_neural_networks/04_hyperparameter_tuning
python 2_learning_rate_sensitivity/solution_learning_rate_sensitivity.py
```

The last script trains nine networks and takes a few minutes. All scripts set their seeds, so two runs on one PC print the same numbers.

The stage ends with its project: [packet_classifier.py](../project/packet_classifier.py), a complete pipeline on network connection data.
