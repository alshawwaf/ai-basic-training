# Precision, Recall, F1

A detector can fail in two ways: it cries wolf, or it stays silent. Precision measures the first failure and recall the second. F1 puts both into one number. You know the two formulas from the confusion matrix. Now you learn how they behave together, and which one to put first for a given product.

## Two questions a customer understands

**Precision** answers: when it raises an alert, can I trust it? Low precision means alert fatigue. If nine alerts in ten are false, people stop opening them, and then the tenth goes unread too.

**Recall** answers: when an attack happens, will I hear about it? Low recall means attacks pass in silence, and nobody notices that the tool failed.

Each of them is easy to push to 100% on its own. Raise one alert, for the clearest case of the year, and your precision is perfect. Flag every event, and your recall is perfect. Neither of these detectors is of any use, so never accept one figure without the other.

## They pull against each other

A model gives each event a score, and the threshold decides which scores become alerts. Move the threshold up and only the clear cases remain: precision rises and recall falls. Move it down and the reverse happens. In the picture, follow the two solid lines from left to right.

<div class="lecture-visual"><img src="/static/lecture_assets/me_pr_tradeoff.png" alt="Precision, recall and F1 of the lab model for thresholds from 0.05 to 0.95. Precision climbs, recall falls, and F1 is a flat hill with its top near 0.485."><div class="vis-caption">One trained model at every threshold. Recall falls from 0.95 to 0.56 while precision climbs from 0.47 to 0.98. F1 hardly moves in the middle.</div></div>

Only a better model or better data improves both at once. How to pick a point on these lines is the subject of the last step, Threshold Tuning.

## Why F1 is not the average

Take the detector that flags all 2,000 test events. Its recall is 1.00 and its precision 0.05, because 100 of the alerts are real. The plain average is 0.525, which sounds acceptable. F1 is 0.095.

```python
f1 = 2 * precision * recall / (precision + recall)
```

F1 stays close to the weaker of the two. It is only high when both are high, so nobody can buy a good F1 with one extreme. That makes it a fair single number for comparing models.

F1 treats both mistakes as equally bad. In security they rarely are. **F2** is the same idea with more weight on recall. In the lab the two scores disagree about the winner:

| Model | Precision | Recall | F1 | F2 |
|:--|--:|--:|--:|--:|
| Always benign | 0.000 | 0.000 | 0.000 | 0.000 |
| Logistic regression | 0.928 | 0.770 | **0.842** | 0.797 |
| Decision tree | 0.878 | 0.790 | 0.832 | **0.806** |

The tree catches two attacks more and raises five more false alarms. F1 prefers the regression, F2 prefers the tree. The gap is small, so do not take it as proof. It shows that choosing a score already means choosing what matters.

## Which one comes first

Ask what happens after a mistake. If a person or a second check comes after the alert, false alarms are affordable and recall leads. If a machine acts on its own, each false alarm hurts someone, and precision leads.

| Product | First | Because |
|:--|:--|:--|
| Email quarantine | Recall | A missed phish can cost a password; a held mail can be released |
| Sending files to a sandbox | Recall | An extra file costs minutes, a missed one an infection |
| Automatic blocking rule | Precision | A false hit cuts off real business traffic |
| Paging the on-call team at night | Precision | People who are woken for nothing stop reacting |

One warning about reports. `classification_report` also prints averages over both classes. For the dummy that catches nothing, the weighted F1 is still 0.93. Read the row of the attack class and skip the averages.

> **Security angle:** In a meeting, turn both figures into counts. "Precision 0.93, recall 0.77" becomes: "Out of 100 alerts, 93 are real. Out of 100 attacks, we report 77." The customer can now ask the right question: what happens to the other 23? That opens the talk about a second layer, such as threat emulation behind the first check, instead of a debate about decimals.

<!-- keeps the two boxes apart -->

> **Takeaway:** Precision is trust in the alerts, recall is coverage of the attacks. Always quote both, and let the cost of a mistake decide which one leads.
