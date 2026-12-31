# Accuracy Trap

"Our model is 95% accurate." It sounds like a strong claim. Yet you can reach it with one line of code that never catches an attack. This lecture shows how that happens, and which two questions expose it.

## A detector that does nothing

Take 10,000 connections, 9,500 normal and 500 attacks. Here is the complete detector:

```python
def predict(connection):
    return "normal"   # whatever comes in
```

**Accuracy** is the share of all answers that are right. This detector is right 9,500 times out of 10,000, so its accuracy is 95%. It has found none of the 500 attacks. The figure sorts its answers into four boxes, one for each way to be right or wrong. This table is called a confusion matrix.

<div class="lecture-visual">
  <img src="/static/lecture_assets/class_balance_trap.png" alt="Table with four boxes: 9,500 true negatives, 0 false positives, 500 false negatives and 0 true positives">
  <div class="vis-caption">All answers of the detector that always says "normal". TN: normal, and called normal. FN: an attack that was missed. All 500 attacks sit in that box.</div>
</div>

The score of such a detector is the **baseline**: what you get for free by always naming the most common class. Any accuracy has to be read next to it. With 95% normal traffic, an accuracy of 95% proves nothing.

## Two questions that expose it

Accuracy mixes the easy answers with the ones that matter. Two other figures look only at the attacks:

- **Recall:** of all real attacks, how many did we catch? Here 0 of 500, so 0%.
- **Precision:** of all alarms, how many were real? Here there were no alarms, so there is nothing to divide. By habit it counts as 0.

A detector that shouts at everything has a recall of 100% and terrible precision. One that raises a single, certain alarm has the opposite. You need both figures. The **F1 score** combines them into one, and it is low as soon as either of them is low.

## A trained model falls into it too

The detector above is a joke, but honest training can end in the same place. We trained a real model to find the digit 8 and removed more and more of the 8s from the data:

| 8s removed | 8s in the test | Found | Recall | Accuracy |
|--:|--:|--:|--:|--:|
| 0% | 52 | 40 | 77% | 96.3% |
| 50% | 26 | 20 | 77% | 96.9% |
| 85% | 8 | 3 | 38% | 98.0% |
| 95% | 2 | 0 | 0% | 99.4% |

Read the last two columns from top to bottom. The detector gets worse while its accuracy rises. In the last row it finds no 8 at all and still scores 99.4%. The detector that does nothing would get 99.6% there.

The reason lies in the training. The model tries to keep its total error small, and every sample counts the same. In the last row it learned from 6 images of an 8 and 1,135 others, so ignoring the 8s costs almost nothing. The model did what it was told. We asked for the wrong thing.

## Two warnings about the figures

Recall from very few samples jumps. In the last row, one lucky hit would have turned 0% into 50%. And not every digit falls this hard: 0 is so easy to recognise that the model still finds it with 95% of the samples gone. So measure, and look at how many rare samples stand behind the percentage.

The lesson Model Evaluation takes these figures further and shows how to choose between more alarms and more misses.

## What to ask when you hear "99% accurate"

> **Security angle:** Suppose a customer has 1,000,000 events a day and 100 of them are attacks. A tool that never raises an alarm is 99.99% accurate. So when a data sheet says "99% accuracy", ask two things: how many of the real attacks did it catch, and how many alarms a day will my team have to check? Those are recall and precision, in the customer's words.

<!-- keeps the two boxes apart -->

> **Takeaway:** Accuracy tells you how often a model is right. In security you need to know how often it is right about the attacks.
