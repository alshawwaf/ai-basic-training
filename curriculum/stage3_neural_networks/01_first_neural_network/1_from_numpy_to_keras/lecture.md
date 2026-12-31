# What is a Neuron?

A firewall log line says: many failed logins, a little outbound traffic, a host you know. Is that an attack? A neuron answers with arithmetic. It multiplies each input by a weight, adds everything up and turns the sum into one number. A neural network is a large set of these small calculations, wired together.

## How one neuron weighs the evidence

Take three inputs that are already scaled, so that 0 means "average". The weights say how much each input counts and in which direction. The numbers below are chosen by hand for the example; in a real network, training finds them.

| Input | Value | Weight | Value × weight |
|:--|--:|--:|--:|
| Failed logins | 2.0 | 1.2 | 2.4 |
| Bytes sent out | 0.5 | 0.8 | 0.4 |
| Known host | 1.0 | -1.5 | -1.5 |
| Bias | | | -0.5 |
| **Sum** | | | **0.8** |

Failed logins push the sum up, and the known host pulls it down. The bias is a fixed offset that belongs to the neuron. With a bias of -0.5, the evidence has to exceed 0.5 before the sum turns positive. Set "known host" to 0 and the sum jumps from 0.8 to 2.3.

The last part is the activation function, a fixed rule that shapes the sum. One common rule, called ReLU, passes a positive sum through and turns a negative one into 0. Here it gives 0.8. The picture shows the same path from left to right: inputs, weights, sum with bias, activation.

<div class="lecture-visual">
  <img src="/static/lecture_assets/nn_dense_neuron.png" alt="One neuron. Four inputs x1 to x4 on the left are each joined to a sum by a line with its weight, w1 to w4. A bias b enters the sum from below. The sum z goes through a box labelled relu and leaves as the output. Below: output = relu(x1 w1 + x2 w2 + x3 w3 + x4 w4 + b).">
  <div class="vis-caption">One neuron with four inputs. It owns four weights and one bias, and these five numbers are all it can learn. This is a drawing, not a measurement.</div>
</div>

You have met this before. A neuron that ends in a sigmoid instead of ReLU is the logistic regression from stage 1, with the same weights and the same bias.

## From one neuron to a layer

A layer is a group of neurons that all read the same inputs, each with its own weights and bias. In Keras, the library of this lesson, such a layer is called `Dense`. The foundation scripts of this stage build it by hand in NumPy:

```python
class Layer_Dense:
    def __init__(self, n_inputs, n_neurons):
        self.weights = 0.10 * np.random.randn(n_inputs, n_neurons)
        self.biases = np.zeros((1, n_neurons))

    def forward(self, inputs):
        self.output = np.dot(inputs, self.weights) + self.biases
```

`np.dot` does all the multiplying and adding of the table above, for every neuron at once. Keras needs one line for the same work and includes the activation:

```python
keras.layers.Dense(8, activation='relu')
```

## Why the weights start at random

Look at `np.random.randn` in the code. If every weight started at 0, all neurons of a layer would compute the same output. They would also receive the same correction in every training step, so they would stay copies of each other. Eight neurons would then do the work of one.

Small random start values break this tie. Each neuron begins somewhere else and can specialise. The price is that an untrained network guesses: the weights carry no knowledge until training has corrected them many times.

## Security angle: can you read the weights?

With one neuron you can. A weight of 1.2 on failed logins tells an analyst why the alert fired, and a negative weight on a known host explains why another one did not. That is why logistic regression is still popular in alert scoring.

In a network the output of one neuron feeds dozens of others, and no single weight tells the story any more. Expect the question "why did it block this?" from every customer who has to justify a decision to an auditor. The more layers a model has, the more work the answer takes.

> **Takeaway:** A neuron multiplies, adds and applies one fixed rule. The knowledge of a network sits in its weights, and training is the search for good ones.
