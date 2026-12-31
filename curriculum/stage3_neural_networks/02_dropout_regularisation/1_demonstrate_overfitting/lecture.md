# Demonstrate Overfitting

In the lesson First Neural Network in Keras, a small network began to overfit after eight epochs. What happens when the network is almost fifty times as large, as it easily is when somebody copies an architecture from a paper? It overfits after two. You build that network on purpose, because you need the disease before you can test the cures.

## Why size turns into memory

A network's **capacity** is the range of patterns it can represent. It grows with the number of parameters, the weights and biases that training adjusts. Three layers of 256 neurons sound modest, but every neuron connects to every neuron of the layer before it:

| Layer | Calculation | Parameters |
|:--|:--|--:|
| Dense(256) after 10 inputs | 10 × 256 + 256 | 2,816 |
| Dense(256) | 256 × 256 + 256 | 65,792 |
| Dense(256) | 256 × 256 + 256 | 65,792 |
| Dense(1), the output | 256 × 1 + 1 | 257 |
| **Total** | | **134,657** |

The lab has 1,600 training rows and holds 20% of them back for validation, so 1,280 rows are left to learn from. The picture compares the two numbers.

<div class="lecture-visual"><img src="/static/lecture_assets/dr_capacity_vs_data.png" alt="A large block with 134,657 trainable parameters beside a smaller block with 1,280 training samples, about 105 parameters for each sample."><div class="vis-caption">About 105 adjustable numbers for every row of data. The network has room to store each row instead of finding what the rows have in common.</div></div>

The lab makes this visible. 5% of its rows carry a random label, so no rule can explain them. The large network gets every one of them right in training. It can only have learned them by heart.

> **Note:** The ratio is a warning sign, not a law. Large models with far more parameters than rows can work well, usually with much more data and with methods like the ones in this lesson.

## How the damage shows in the curves

In the left chart below, look at the dashed line. Everything to the right of it is wasted training.

<div class="lecture-visual"><img src="/static/lecture_assets/dr_overfit_curves.png" alt="Two line charts over 50 epochs. Loss: the training line falls to almost zero, the validation line is lowest at epoch 2 and climbs to 0.78. Accuracy: the training line reaches 1.0, the validation line moves between 0.87 and 0.94 and ends at 0.93."><div class="vis-caption">Measured in the lab with 3 × 256 neurons. The validation loss is lowest after epoch 2. The validation accuracy jumps up and down between 0.87 and 0.94 and shows no clear trend.</div></div>

| After epoch | Training loss | Validation loss | What happens |
|--:|--:|--:|:--|
| 1 | 0.351 | 0.268 | Both are learning |
| 2 | 0.199 | **0.245** | The best moment |
| 10 | 0.075 | 0.305 | Memorising has begun |
| 50 | 0.001 | 0.779 | Every training row is known by heart |

Between epoch 2 and epoch 50 the validation loss triples. Final accuracy hides this: 100% on the training rows, 92.8% on the validation rows. A gap of seven points looks harmless in a report.

## Why more depth is no way out

A common reaction is to add layers. Each layer can combine the patterns of the one before it, so depth helps when the data holds patterns inside patterns, as images do. Here it only adds capacity.

The lab trains a second network with five layers and 266,241 parameters. Its accuracy gap is the same, except for one row. Its validation loss ends at 1.27 instead of 0.78. Both networks make about as many mistakes, but the deeper one makes them with more confidence.

You could also take a smaller network, and often you should. The next steps keep the large one and tame it, because the methods are the same ones that large models need.

## Security angle: the alert threshold stops working

We let two trained networks score the 400 test rows, which contain 48 attacks. One is the large network after 50 epochs. The other was stopped early and uses dropout, the methods of the next steps. Then we lowered the alert threshold, as an analyst does after a missed attack:

| Threshold | Large, 50 epochs | Stopped early |
|--:|:--|:--|
| 50% | 35 found, 10 false alarms | 31 found, 8 false alarms |
| 20% | 35 found, 13 false alarms | 40 found, 28 false alarms |
| 10% | 36 found, 16 false alarms | 42 found, 67 false alarms |

The overfitted network hardly reacts. It gave 10 of its 13 missed attacks a score below 1%, so between 50% and 10% there is almost nothing left to find. When you compare products, ask how a missed sample was scored, not only how many were missed.

> **Takeaway:** A network that is too large for its data learns the examples and not the rule. Accuracy may hide it. The rising validation loss does not.
