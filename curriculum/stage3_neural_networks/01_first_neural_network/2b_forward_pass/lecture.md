# The Forward Pass

A new connection arrives and the sensor has to decide: alert or not? The data goes through the network once, from the input to the output, and comes out as a probability. This trip is the forward pass. It is all that happens when a finished model is in use, and it changes nothing in the model.

## One connection, step by step

Take the inputs you know from What is a Neuron?: failed logins 2.0, bytes sent out 0.5, known host 1.0. Two hidden neurons read them, each with its own weights. The output neuron reads the two results. All weights here are chosen for the example.

| Neuron | Weighted sum with bias | After activation |
|:--|:--|--:|
| Hidden 1 (ReLU) | 2.0 × 1.2 + 0.5 × 0.8 - 1.0 × 1.5 - 0.5 = 0.8 | 0.80 |
| Hidden 2 (ReLU) | -2.0 × 0.6 + 0.5 × 1.0 + 1.0 × 0.4 + 0.1 = -0.2 | 0 |
| Output (sigmoid) | 0.80 × 1.5 - 0 × 0.7 - 0.3 = 0.9 | 0.71 |

The second hidden neuron stays silent for this connection, and the first one carries the decision. The network reports a probability of 0.71 for an attack. The network of the lab does the same with 97 neurons and 2,720 multiplications for each row.

## Many rows at once

A layer does not work row by row. It takes a table, one line for each connection, and multiplies it with its table of weights in one go. In Keras, `predict()` runs the forward pass:

```python
y_proba = model.predict(X_test_s, verbose=0)   # shape (400, 1)
y_proba = y_proba.flatten()                    # shape (400,)
```

The shapes tell you whether the wiring is right. 400 rows with 10 features go in, 400 rows with 64 values leave the first layer, then 32, then 1. `flatten()` removes the last, empty dimension, so that the list fits the labels.

Working on many rows at once also saves time. On one office PC without a graphics card, a single row took 11 milliseconds and all 400 rows took the same 11 milliseconds. Most of that is the overhead of starting the call, so you feed a detector in batches.

## From probability to decision

The network returns a probability, not a verdict. You add a threshold: above it, raise an alert. The picture shows the rule for four connections.

<div class="lecture-visual">
  <img src="/static/lecture_assets/nn_threshold_pipeline.png" alt="Four rows. On the left the sigmoid outputs 0.92, 0.14, 0.67 and 0.03, in the middle the test greater than 0.5, on the right the label: 0.92 and 0.67 become attack, 0.14 and 0.03 become benign.">
  <div class="vis-caption">Everything above 0.5 becomes an attack, the rest is benign. The threshold is yours to choose and is not part of what the network has learned.</div>
</div>

You know the trade from the lesson Logistic Regression: a lower threshold catches more and raises more false alarms. The trained network of the lab gives these figures on 400 test connections, 48 of them labelled as attacks:

| Threshold | Attacks caught | False alarms |
|--:|--:|--:|
| 0.5 | 33 of 48 | 9 |
| 0.3 | 37 of 48 | 15 |
| 0.2 | 39 of 48 | 22 |

## Before training, a confident guess

A new network already returns a neat number between 0 and 1. It means nothing, because the weights are random. In the lab, the untrained two-layer network rates three rows of random numbers at 0.84, 0.63 and 0.67. The shapes are right and the values are noise. A correct shape proves the wiring and never the knowledge.

## Security angle: training and use are two places

The forward pass is what runs at the customer (inference). It needs the finished weights and little computing power, so a small network can run on a gateway or an endpoint. Training needs the labelled data and happens somewhere else, often at the vendor.

That gives you two questions for every AI feature. Where does the forward pass run, and does the traffic leave the site for it? And how do new weights reach the device? A model file is as sensitive as a signature update: whoever can replace it decides what gets detected.

> **Takeaway:** In use, a network multiplies its way from input to one probability and learns nothing. The threshold that turns this number into an alert is a decision of the operator.
