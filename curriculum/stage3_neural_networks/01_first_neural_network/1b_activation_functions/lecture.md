# Activation Functions

A high connection rate is normal for a DNS server and alarming for a printer. No single weight on "connection rate" can express that, because the meaning depends on a second input. Activation functions give a network the bends it needs for such rules. Without them, extra layers add nothing.

## Why a network needs a bend

A weighted sum is a straight-line rule: twice the input, twice the effect. If you feed one weighted sum into another, the result is again a weighted sum, with different weights. Ten such layers can be rewritten as one.

You can measure this with the data of the lab. The network there has two hidden layers with ReLU and reaches an AUC of 0.910 on the test set. We removed the activation from both hidden layers and trained it again with the same settings. The AUC fell to 0.835. Logistic regression, which has no hidden layer at all, scores 0.831.

So 2,784 of the 2,817 parameters bought almost nothing until the bend was back.

## Three functions and where each belongs

The picture shows the three functions you need for almost every classifier. Look at the flat left half of the first curve, the two flat ends of the second, and the three bars that share a total of 1.

<div class="lecture-visual">
  <img src="/static/lecture_assets/nn_activation_functions.png" alt="Three panels. ReLU: zero for negative input, then a straight line upwards. Sigmoid: an S-shaped curve from 0 to 1 that crosses 0.5 at input 0. Softmax: three bars with 0.66, 0.24 and 0.10 for class A, B and C, which sum to 1.00.">
  <div class="vis-caption">ReLU for the hidden layers, sigmoid for a yes-or-no output, softmax for one class out of several. The bars show softmax for the scores 2.0, 1.0 and 0.1.</div>
</div>

| Function | What it does | Where it belongs |
|:--|:--|:--|
| ReLU | Negative becomes 0, positive stays as it is | Hidden layers |
| Sigmoid | Squeezes any number between 0 and 1 | Output, two classes |
| Softmax | Turns N scores into N shares that sum to 1 | Output, three or more classes |

ReLU also switches neurons off. In the trained network of the lab, 46% of the outputs of the first layer are 0 on the test rows. Different connections therefore light up different neurons, and that is how the network treats a server and a printer by different rules.

## Why not sigmoid everywhere?

Training sends a correction backwards through the layers. At each layer the correction is multiplied by the slope of the activation. The slope of a sigmoid is 0.25 at most, and close to 0 at both flat ends. After four sigmoid layers at most 0.25⁴ is left, which is 0.004. The first layers hardly learn. This is the vanishing gradient problem.

The slope of ReLU is 1 for every positive sum, so the correction passes through at full size. For a negative sum it is 0, and that has a price of its own. A neuron whose sum is negative for every row gets no correction any more and stays silent (a "dying ReLU"). Leaky ReLU, which keeps a small slope on the negative side, avoids it.

> **Note:** ReLU does not belong in the output layer of a classifier. It has no upper limit, so its result cannot be read as a probability.

## Security angle: match the output to the question

"Is this connection an attack?" is a yes-or-no question: one output neuron with sigmoid, which gives the probability of an attack. "Is it a scan, C2 traffic, exfiltration or benign?" asks for one class out of four: four output neurons with softmax.

Softmax has a side effect that matters in operations. Its shares always sum to 1, so the model must pick one of the classes it knows. A new kind of attack still receives a label, sometimes with a high share. Ask how a product handles traffic that fits none of its classes, and treat "95% scan" as "scan rather than the other three".

> **Takeaway:** The activation function is the bend that separates a network from logistic regression. ReLU inside, sigmoid or softmax at the output.
