# Neural Net vs Baseline

Your network is right for 94% of the test connections. Is that good? A rule that calls everything benign reaches 88% on the same data and catches nothing. A result means something only next to a simpler one, so you train a logistic regression on the same rows and compare. That simple model is the baseline.

## Pick a measure that sees the attacks

Only 48 of the 400 test rows are labelled as attacks. Accuracy is dominated by the other 352. Look at two things instead: how many attacks are caught at your threshold, and how well the model ranks attacks above normal traffic at any threshold. The second is the AUC you know from the lesson Model Evaluation, where 0.5 is a coin toss and 1.0 is a perfect ranking.

```python
test_loss, test_acc = model.evaluate(X_test_s, y_test, verbose=0)
y_proba = model.predict(X_test_s, verbose=0).flatten()
nn_auc = roc_auc_score(y_test, y_proba)
```

`evaluate` gives you the loss and the accuracy. The AUC needs the probabilities, so take them from `predict` and do not round them to 0 and 1 first.

## The result of the lab

| Test set, threshold 0.5 | Logistic regression | Network 64-32 |
|:--|--:|--:|
| Accuracy | 0.917 | 0.940 |
| Attacks caught | 18 of 48 | 33 of 48 |
| False alarms | 3 | 9 |
| AUC | 0.831 | 0.910 |
| Parameters | 11 | 2,817 |

The network wins, and by a useful margin. It finds 15 more attacks for 6 more false alarms. The accuracy hides this: 0.917 and 0.940 look almost the same. The reason for the win lies in the data. No straight line separates these attacks well, and the hidden layers can bend.

Does a third hidden layer help further? The chart puts the three models side by side.

<div class="lecture-visual">
  <img src="/static/lecture_assets/nn_nn_vs_lr_auc.png" alt="Bar chart of the test AUC. Logistic regression 0.831, network with two hidden layers 0.910, network with three hidden layers 0.915. A dashed line at 0.5 marks the value of a random guess.">
  <div class="vis-caption">Measured in the lab. The step from the baseline to a network is worth 0.08, the extra hidden layer 0.005. The axis starts near 0.5, the value of a coin toss, so differences look larger.</div>
</div>

## One result is one throw of the dice

48 attacks are a small sample, and a gain of 0.005 is far too small to trust. We repeated the comparison on six more data sets made by the same generator:

| Comparison | Smallest gain in AUC | Largest gain |
|:--|--:|--:|
| Network against logistic regression | +0.008 | +0.077 |
| Third hidden layer against two | -0.012 | +0.010 |

The network beat the baseline every time, once by almost nothing. The third layer lost twice in six tries, which is what chance looks like. The rule that follows: count a gain only if it holds on several samples and changes what the analyst sees.

If two models are level, take the simpler one. It is faster to retrain, easier to explain and has fewer ways to fail.

## Security angle: turn the AUC into a workload

A SOC manager does not buy AUC. Translate it into alerts for a day. In the lab the network raises 9 false alarms among 352 normal rows, or 2.6%. The baseline raises 3, or 0.9%.

At 100,000 normal connections a day, that would be about 2,600 false alarms against 850. The better model by AUC may drown the team unless you move the threshold. So agree first on how many alerts a day the team can handle. Then compare the models at that number and count the attacks each one finds.

> **Takeaway:** Never judge a network alone. Put a simple baseline next to it, compare both at the same number of false alarms, and pay for complexity only when the gain survives new data.
