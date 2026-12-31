# Early Stopping

You retrain a phishing model every night. How many epochs should the job run? Ten may be too few to learn a new campaign, and two hundred may teach the model yesterday's mails by heart. Early stopping gives the decision to the validation loss: train until it stops falling, then go back to the best epoch.

## What the callback does

A callback is code that Keras runs after every epoch. This one compares the validation loss with the best value so far:

```python
stop = keras.callbacks.EarlyStopping(
    monitor='val_loss',
    patience=5,
    restore_best_weights=True
)
model.fit(X_train, y_train, validation_split=0.2,
          epochs=200, callbacks=[stop])
```

A new best value sets a counter to 0. Every other epoch adds 1. When the counter reaches the **patience**, training ends. `epochs=200` is now an upper limit and no longer a guess.

Follow the counter from left to right in this example:

<div class="lecture-visual"><img src="/static/lecture_assets/dr_patience_timeline.png" alt="Six epochs in a row. Epoch 18 has the best validation loss, 0.169. Epochs 19 to 22 are worse and raise the counter from 1 to 4. At epoch 23 the counter reaches 5 and training stops. An arrow leads back to epoch 18."><div class="vis-caption">Example numbers with a patience of 5. The arrow is the work of <code>restore_best_weights</code>: the model returns to epoch 18.</div></div>

## The last epoch is not the best one

The run in the picture stops at epoch 23, and its best epoch was 18. In between the model got worse. By default Keras keeps the weights of the last epoch, so you would ship the worse model.

`restore_best_weights=True` stores the weights at every new best value and puts them back at the end. The two settings give different models from the same run:

| | `False` (default) | `True` |
|:--|:--|:--|
| Training stops after | epoch 23 | epoch 23 |
| The model keeps | epoch 23, loss 0.184 | epoch 18, loss 0.169 |

There is hardly ever a reason to leave it off.

> **Warning:** `restore_best_weights=True` cannot find an epoch that never ran. If the patience is too short, the run may end just before a better epoch.

## How patient should you be

The lab trains the network with `Dropout(0.3)` and a patience of 5. The shaded part of the chart is the time the callback waited in vain.

<div class="lecture-visual"><img src="/static/lecture_assets/dr_early_stopping_curves.png" alt="Training and validation loss over ten epochs. The training loss falls almost all the way. The validation loss is lowest at epoch 5, marked with a dot. The five epochs after it are shaded, and a dashed line marks the stop at epoch 10."><div class="vis-caption">Measured in the lab. The model keeps epoch 5. The callback needed five more epochs to be sure, and it saved the other 190.</div></div>

The validation loss is never a smooth line. With too little patience you stop at the first bump:

| Patience | Epochs run | Best epoch | Its validation loss |
|--:|--:|--:|--:|
| 1 | 6 | 5 | 0.248 |
| 5 | 10 | 5 | 0.248 |
| 20 | 32 | 12 | 0.244 |

Patience 20 found the better epoch 12. A full run over 200 epochs confirms that no later epoch beats it. The gain is only 0.004 here, and it costs 22 more epochs.

So a long patience costs time and not quality, because the best weights come back. Start with 5 to 10. Take more when the curve is noisy or an epoch is cheap.

## Security angle: the threshold is a second decision

At a threshold of 50%, the early-stopped network finds 31 of the 48 attacks among the 400 test rows and raises 8 false alarms. The overtrained network from the first lab finds 35. Is it better? No. It is surer of its mistakes, and its threshold hardly moves anything.

The early-stopped network can still be adjusted. At a threshold of 20% it finds 40 attacks with 28 false alarms. You can shift the same trade into training with class weights: if every rare attack counts about seven times as much, the network finds 40 with 34 false alarms at 50%.

Early stopping gives you a sound model. How many alarms the SOC can handle, a person has to say.

> **Takeaway:** Let the validation loss end the training, wait a few epochs to be sure, and always go back to the best one. Then choose the alert threshold as a separate step.
