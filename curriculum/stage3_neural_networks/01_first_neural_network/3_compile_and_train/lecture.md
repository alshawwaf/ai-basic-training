# The Training Loop

A new network guesses. How do 2,817 random numbers turn into a detector? By a loop: predict, measure the error, correct every weight a little, repeat. The lab runs this loop 800 times in 20 epochs, and the error on the training data falls from 0.446 to 0.129.

## One turn of the loop

Training works on small portions of the data. Each portion (a batch, 32 rows in the lab) goes through four steps:

| Step | What happens |
|:--|:--|
| Forward pass | The network predicts a probability for each of the 32 rows |
| Loss | One number says how wrong these predictions are |
| Backward pass | For each weight: would the loss rise or fall if this weight grew? |
| Update | Every weight moves a small step in the direction that lowers the loss |

The answer of the backward pass is called the gradient. It is one number for each weight and gives the direction and the steepness of the change in loss. The method that computes all 2,817 of them in one sweep from the output back to the input is backpropagation.

<div class="lecture-visual">
  <img src="/static/lecture_assets/nn_training_loop.png" alt="Two rows of boxes. The upper row runs from left to right: batch input 32 by 10, Dense(64), Dense(32), Dense(1), loss. The lower row runs back from right to left: gradient of the output, gradients of the three weight tables, update of all weights. A box says: repeat for every batch, 40 steps are one epoch.">
  <div class="vis-caption">One batch: forward to the loss along the upper row, back to the weights along the lower row. After 40 batches the network has seen all its training rows once.</div>
</div>

Moving every weight a small step against its gradient is called **gradient descent**. The learning rate is the size of each correction. Too large, and the weights jump over the good values; too small, and training takes for ever. The lab uses Adam, an optimiser that adapts the step for each weight. In Keras it starts from a learning rate of 0.001.

## How wrong is wrong?

The loss for a yes-or-no question is called binary cross-entropy. It looks at the probability the network gave to the correct answer and punishes confident mistakes hard:

| Probability given to the correct answer | Loss |
|--:|--:|
| 0.9 | 0.11 |
| 0.5 | 0.69 |
| 0.1 | 2.30 |
| 0.01 | 4.61 |

Accuracy cannot drive the training. It changes only when a prediction crosses 0.5, so it gives no hint which way a weight should move. The loss reacts to every small change.

## Epochs, batches and three lines of code

One pass through all training rows is an epoch. The lab holds back 20% of its 1,600 training rows for checking, which leaves 1,280. With 32 rows in a batch that gives 40 updates in each epoch, and 800 in 20 epochs. One batch with all 1,280 rows would give a single update per epoch, and learning would crawl.

```python
model.compile(optimizer='adam', loss='binary_crossentropy',
              metrics=['accuracy'])
history = model.fit(X_train_s, y_train, epochs=20, batch_size=32,
                    validation_split=0.2)
```

`compile` chooses the loss and the optimiser, `fit` runs the loop. Keep what `fit` returns: `history.history` holds the loss and the accuracy of every epoch, and you cannot plot a curve without it.

Most of the learning happens early. The training loss of the lab falls from 0.446 after the first epoch to 0.206 after the fifth. The following 15 epochs take it to 0.129. The loss of a single batch can jump up now and then, because 32 rows are a small sample. The trend over the epochs counts. If it rises, the learning rate is often too high.

## Security angle: the loop believes the labels

The loop has no idea what an attack is. It pulls the weights towards the labels, whether these are right or not. The lab contains 5% of rows with a random label for this reason, because real alert histories contain mistakes too.

An attacker who can influence the labels or the data steers the weights. This is data poisoning: traffic that is slowly raised until it counts as normal, or false reports that mark malware as clean. So ask where the training data comes from, who labels it and who can change it. A detector that retrains on live traffic needs this answer most.

> **Takeaway:** Training is a loop of predict, measure and correct. The network becomes as good as the labels it is corrected with.
