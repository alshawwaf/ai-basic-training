# From Probability to Decision

The model says 0.42. Is that an alert? The model does not know. It gives a probability, and a rule turns that into an action. The usual rule says "alert from 0.5 on", but 0.5 is a habit, not a law. This part shows what changes when you move it.

## Two ways to ask the model

`predict()` returns a finished answer, 0 or 1. Inside, it compares the probability with 0.5 and throws the probability away. `predict_proba()` gives you the probability itself, and you do the comparison:

```python
probs  = model.predict_proba(X_test_scaled)[:, 1]  # P(phishing) for each URL
alerts = probs >= 0.3                              # your own threshold
```

The function returns two columns, first legitimate and then phishing. The part `[:, 1]` picks the second one. Take the first by mistake and you raise alerts for the safest URLs.

## Where the threshold bites

Most URLs are clear cases. In the picture the legitimate ones pile up near 0 and the phishing ones near 1. For those it does not matter whether the threshold is 0.4 or 0.6. Only 9 of the 200 test URLs have a probability between these two values.

<div class="lecture-visual"><img src="/static/lecture_assets/logreg_proba_hist.png" alt="Histogram of the probabilities for the 200 test URLs. Legitimate URLs are concentrated near 0, phishing URLs near 1, with a few of both in between. A dashed line marks 0.5."><div class="vis-caption">The probabilities of the 200 test URLs, split by their true class. The dashed line is the default threshold; what lies on its wrong side is a mistake.</div></div>

The model itself makes some of these mistakes with confidence. One legitimate URL gets 0.99, and one phishing URL gets 0.11. No sensible threshold repairs those. Only better features or more data can.

## What moving it costs

Lower the threshold and you flag more URLs. You catch more phishing, so recall rises. You also flag more honest URLs, so precision falls. Raise it, and the reverse happens. This is the **precision-recall trade-off**, and the lab measures it on the same model:

| Threshold | Alerts | Phishing caught | False alarms |
|---:|---:|---:|---:|
| 0.2 | 126 | 98 | 28 |
| 0.3 | 111 | 92 | 19 |
| 0.5 | 103 | 91 | 12 |
| 0.7 | 92 | 87 | 5 |
| 0.8 | 86 | 84 | 2 |

Read it row by row and the exchange rate appears. From 0.5 to 0.3 you catch one more attack and pay with seven false alarms. From 0.3 to 0.2 you catch six more and pay with nine. No row is "correct". The right one depends on what each mistake costs you.

Nothing is retrained here. The same model with the same weights becomes a cautious detector or a strict one because a single number moves. That also means you can change it later, when the number of analysts or the threat changes.

## Two traps

The first trap is choosing the threshold on the test data and then reporting the result of the same data. The value then fits these 200 URLs a little too well. The lab does it for simplicity. In a project you keep a third part of the data, the validation set, for such choices.

The second trap is trusting the lab's precision. Here every second URL is phishing. In real traffic it may be one in a hundred or fewer, and then the same 12% of flagged legitimate URLs bury the real alerts. The Reflect question of this step lets you work it out.

> **Security angle:** Many products hide this number behind "sensitivity: low, medium, high". When a customer complains about too many alerts, the first question is not whether the model is bad. Ask where the threshold stands, and which mistake hurts them more: a missed attack or an analyst who stops reading. The lesson Model Evaluation shows how to choose a value from these costs.

<!-- keeps the two boxes apart -->

> **Takeaway:** The model delivers a probability; the threshold is a business decision. Moving it does not make the model better, it chooses which mistakes you prefer.
