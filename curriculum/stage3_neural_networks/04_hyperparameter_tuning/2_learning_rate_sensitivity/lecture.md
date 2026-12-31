# Learning Rate Sensitivity

The same network, the same data, 30 epochs. One run reaches 90% validation accuracy, two others stop near 62%. The only difference is the learning rate, the size of each correction. If you have time to tune one setting, tune this one.

## The size of each step

After every batch, training knows for each weight which way the loss rises. This is the gradient. The update goes the opposite way, and the learning rate decides how far:

```python
new_weight = old_weight - learning_rate * gradient
```

Think of a walk down into a valley in thick fog. You feel the slope under your feet, but you cannot see the bottom. With tiny steps you are still on the hillside at nightfall. With huge steps you jump across the valley and land on the other side, perhaps higher than before.

<div class="lecture-visual">
  <img src="/static/lecture_assets/hp_lr_step_size.png" alt="Three panels with the same bowl-shaped loss curve. Left, step too small: eight short steps that stop far from the bottom. Middle, step just right: a few steps that settle at the bottom. Right, step too large: the point jumps from one side of the bowl to the other on every step and is still far from the bottom at the end.">
  <div class="vis-caption">Three step sizes on the same loss curve. This is a drawing with one weight, not a measurement.</div>
</div>

## Five learning rates, measured

The lab trains three of these rates. The other two were measured with the same script, so you can see the full range:

| Learning rate | Training loss after 30 epochs | Validation accuracy |
|--:|--:|--:|
| 0.00001 | 0.642 | 0.6225 |
| 0.0001 | 0.409 | 0.7825 |
| 0.001 | 0.119 | 0.8975 |
| 0.01 | 0.090 | 0.8525 |
| 0.1 | 0.610 | 0.6275 |

The two ends fail for opposite reasons. At 0.00001 the network moves in the right direction and has hardly started. At 0.1 it moves a lot and gets nowhere: its loss goes up in 13 of the 29 steps from one epoch to the next, and it ends higher than it began.

The row for 0.01 is the interesting one. It has the lowest training loss and still scores worse than 0.001. It learned quickly, reached its best validation loss in epoch 4, and then began to memorise. A faster rate needs early stopping more.

<div class="lecture-visual">
  <img src="/static/lecture_assets/hp_lr_loss_curves.png" alt="A line chart of the training loss over 30 epochs for three Adam learning rates. 0.001 falls smoothly from 0.62 to 0.12. 0.1 goes up and down between about 0.39 and 0.78 and ends at 0.61. 0.00001 is almost flat, from 0.71 to 0.64.">
  <div class="vis-caption">The training loss of the three lab runs. Only the learning rate differs. The final scores of the two failed runs look alike, their curves do not.</div>
</div>

## Read the curve, then move the rate

A single score tells you that a run failed. The curve tells you why, and which way to go:

| What the loss does | Likely cause | What to try |
|:--|:--|:--|
| Barely moves | Rate too low | Multiply by 10 |
| Falls, still falling at the end | A little low, or too few epochs | Multiply by 3, or train longer |
| Falls smoothly and levels off | About right | Keep it |
| Jumps up and down | Rate too high | Divide by 10 |
| Turns into `NaN` | Far too high, or broken input data | Check the data, then divide by 100 |

Start with the default of your optimiser. Adam uses 0.001 in Keras and adapts the step for each weight, which makes it forgiving. Plain gradient descent (SGD) starts at 0.01 and needs more care. Search in factors of ten first: 0.01, 0.001, 0.0001. Refine by factors of three only around the best one.

## Security angle: a failed training makes no noise

A learning rate that is wrong raises no error. The run at 0.00001 ends normally, prints a score and saves a model file. A pipeline that retrains a detector every night would put it into production, and it would be right in 62 of 100 cases.

This happens when the data changes. New attack types and new traffic can make last month's rate unsuitable. So put a gate behind each retraining: compare the validation score with the model in production, look at the loss curve, and keep the old model if the new one is worse. Ask a vendor who retrains automatically what their gate is.

> **Takeaway:** The learning rate decides whether a network learns at all. Start at the default, move in factors of ten, and let the loss curve tell you the direction.
