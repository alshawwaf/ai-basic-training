# Overfitting

You know the pattern from decision trees: the score on the training data keeps rising while the score on unseen data stalls. A network shows it over time. With every further epoch it can move from learning the attack pattern to learning the individual rows. The question is when to stop.

## Three parts of the data, three jobs

To see the moment, you need rows that never correct a weight. `validation_split=0.2` sets aside the last 20% of the training rows for this. The picture shows the shares; look for the part that changes the weights.

<div class="lecture-visual">
  <img src="/static/lecture_assets/nn_validation_split.png" alt="A bar of 2,000 rows in three parts. Training portion with 1,280 rows, where the weights are updated. Validation with 320 rows, checked after each epoch without updates. Test with 400 rows, kept closed until the very end. The first two parts together are X_train with 1,600 rows.">
  <div class="vis-caption">The split of the lab. Only the 1,280 rows on the left change the weights. The 320 validation rows watch the training, and the 400 test rows wait for the final exam.</div>
</div>

The validation rows help you decide when to stop, so they are no longer neutral. The final score comes from the test rows, which stay closed until all decisions are made.

> **Warning:** `validation_split` takes the last rows without mixing them first. If your file is sorted by label, the validation part may hold a single class. Shuffle such a file before you call `fit`.

## Reading the two curves

The second part of the lab trains the same network for 100 epochs. In the left chart, follow both lines from the dashed mark on.

<div class="lecture-visual">
  <img src="/static/lecture_assets/nn_training_curves.png" alt="Two line charts over 100 epochs. Loss: the training line falls steadily to about 0.03, the validation line is lowest at epoch 8, marked by a dashed line, and climbs to about 0.32. Accuracy: the training line rises to about 0.99, the validation line stays at about 0.93.">
  <div class="vis-caption">Measured in the lab. Up to epoch 8 both losses fall. After that the training loss keeps falling and the validation loss climbs, while the validation accuracy hardly moves.</div>
</div>

| After epoch | Training loss | Validation loss | Validation accuracy |
|--:|--:|--:|--:|
| 1 | 0.446 | 0.372 | 0.869 |
| 8 | 0.173 | 0.239 | 0.922 |
| 20 | 0.129 | 0.248 | 0.928 |
| 100 | 0.032 | 0.321 | 0.931 |

The turning point is epoch 8. Between epochs 8 and 20 the validation loss rises by only 0.009, so stopping at 10 or 15 would do as well. At epoch 100 it is a third higher than at its best.

## Why the loss warns you and the accuracy does not

At epoch 100 the validation accuracy looks as good as ever. Accuracy counts only which side of 0.5 a prediction falls on. The loss also asks how sure the model was. An overtrained network makes about as many mistakes as before and makes them with more confidence.

The best accuracy is a poor guide for another reason. In the lab it appears at epoch 53, with 0.9375. One row among 320 moves the accuracy by 0.003, so that peak is mostly luck. Watch the loss.

Two cures belong to networks. Early stopping ends the training when the validation loss no longer falls, and keeps the best weights. Dropout switches off random neurons during training, so that no single one can memorise a row. The lesson Deeper Networks & Dropout covers both.

## Security angle: learning the indicators by heart

An overfitted detector behaves like a list of old indicators. It recognises the samples from its training data, down to details that only the last campaign had. A new build of the same malware changes those details and passes.

The danger is that the score looks excellent, because the vendor or your own team measured it on similar data. Ask for a test on newer data: train on January to June, test on July. If the detection rate drops sharply, the model has learned the campaign and not the behaviour.

> **Takeaway:** Stop when the validation loss stops falling, not when the training score is perfect. A model that keeps getting better on old attacks can get worse on new ones.
