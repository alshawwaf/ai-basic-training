# Confusion Matrix

Your detector judged 2,000 events and made 29 mistakes. Which 29? A false alarm costs an analyst a few minutes. A missed attack can cost a network. One number cannot tell them apart, so you count the answers in four boxes. That table is the confusion matrix, and all the scores in this lesson are read from it.

## Two questions, four boxes

For each event, ask two things: what did the model say, and what was it really? Two answers to each question give four boxes. "Positive" means that the model raised an alert. "True" means that it was right.

| | Model says benign | Model says attack |
|:--|:--|:--|
| **Really benign** | True negative (TN): ignored, rightly | False positive (FP): a false alarm |
| **Really an attack** | False negative (FN): a missed attack | True positive (TP): an attack caught |

Read each name from the back. A false negative is a "negative" that was false: the model stayed silent, and it should not have. This is the box that never opens a ticket. You learn about it from the incident, not from the console.

## Every score is a slice of the table

Here are the results of the lab. A logistic regression judged 1,900 benign events and 100 attacks. The two dashed frames in the picture show which boxes the two most important scores use.

<div class="lecture-visual"><img src="/static/lecture_assets/me_metric_zones.png" alt="The four boxes with the lab results: TN 1,894, FP 6, FN 23, TP 77. One frame marks the row of real attacks for recall, another the column of alerts for precision."><div class="vis-caption">Recall reads the row of the real attacks. Precision reads the column of the alerts. The 77 caught attacks are part of both.</div></div>

| Score | Question it answers | From the lab | Result |
|:--|:--|:--|--:|
| Accuracy | How many of all answers are right? | (1,894 + 77) / 2,000 | 0.986 |
| Precision | How many alerts are real? | 77 / (77 + 6) | 0.928 |
| Recall | How many attacks are caught? | 77 / (77 + 23) | 0.770 |
| Specificity | How many benign events stay quiet? | 1,894 / (1,894 + 6) | 0.997 |
| False positive rate | How many benign events raise an alert? | 6 / (6 + 1,894) | 0.003 |

Precision and recall share the number on top, the 77 caught attacks. The number below the line makes the difference: it says which group you are talking about, the alerts or the attacks.

## The mistake that is easy to make

"The false positive rate is 0.3%" sounds as if 3 alerts in 1,000 were false. It does not say that. It counts from all **benign events**. Of the **alerts**, 6 out of 83 are false, and that is 7%. Both figures describe the same six events.

The gap grows when attacks are rare, because the benign events are so many. So when somebody quotes a "false positive rate", ask: per event, or per alert? The analyst feels the second one.

## Read the numbers, not the colours

A heatmap is the usual way to draw the matrix. With classes of about the same size, a good model shows a strong diagonal. With rare attacks it does not. Only the box with the 1,894 true negatives has a strong colour, and the 77 catches look almost the same as the mistakes.

<div class="lecture-visual"><img src="/static/lecture_assets/me_confusion_heatmap.png" alt="Heatmap of the lab results. The box TN = 1,894 stands out in a strong colour, the boxes FP = 6, FN = 23 and TP = 77 look almost the same."><div class="vis-caption">The strong colour only says that benign traffic is common. It says nothing about how well the attacks are found.</div></div>

To compare the rows fairly, let scikit-learn give each row as shares of its own total. The attack row then reads 0.23 missed and 0.77 caught:

```python
cm = confusion_matrix(y_test, y_pred, normalize='true')
```

One more habit helps. In scikit-learn the rows are the truth and the columns are the predictions. Other tools and books turn the table around, so look at the labels before you read a number.

> **Security angle:** Two IDS vendors both claim good detection. Do not compare their accuracy. Ask each of them for the four counts, measured on the same traffic. Then look at the missed attacks first and at the false alarms second. If one of the four numbers is missing, ask for FN by name. It is the hardest one to know in real life, because nobody reports an attack that nobody saw.

<!-- keeps the two boxes apart -->

> **Takeaway:** Four counts say more than any single score. Ask for all four, and check whether a rate is counted per event or per alert.
