# The Accuracy Trap

> Back to [Lesson 1.5: Model Evaluation](../README.md)

---

## What You Will Learn

- Why accuracy is misleading when classes are imbalanced
- What `DummyClassifier` is and why it exposes accuracy's weakness
- How to immediately spot the accuracy trap by checking recall for the minority class
- Why security datasets are almost always imbalanced

---

## Concept: Class Imbalance in Security

> **Want to go deeper?** [Supervised Learning — Wikipedia](https://en.wikipedia.org/wiki/Supervised_learning)

In most real-world security monitoring, attacks are rare. The public datasets counted in [Lesson 1.1, lecture 3](../../01_what_is_ml/2_coding_exercises/3_class_balance/lecture.md) run from 0.17% (credit card fraud) to 42.8% (phishing URLs), and live traffic usually holds far fewer attacks than such a collection. The examples below use 5%.

If 95% of events are benign and 5% are attacks, a model that simply predicts "benign" for every single event achieves **95% accuracy** — without ever detecting a single attack. This is the accuracy trap.

**The imbalanced dataset — 10,000 events**

| Class | Count | Share of dataset |
|:--|:--|:--|
| **benign** | 9,500 | 95% |
| **attack** | 500 | 5% |

**DummyClassifier (always predicts "benign"):**

|  | Actually benign | Actually attack |
|:--|:--|:--|
| **Correct (TN)** | 9,500 | - |
| **Missed (FN)** | - | 500 |

**Result:** accuracy = **95%** · attacks caught = **0 of 500**.

<div class="lecture-visual">
  <img src="/static/lecture_assets/me_imbalance_bar.png" alt="Bar chart of 10000 events split into 9500 benign (cyan) and 500 attack (red), with an annotation pointing to the benign bar saying 'a model that always says benign already scores 95% accuracy'">
  <div class="vis-caption">The lab dataset at a glance. Because benign vastly outnumbers attack, a useless "always-benign" model already starts at 95% accuracy.</div>
</div>

---

## Concept: DummyClassifier

sklearn's `DummyClassifier` makes predictions using simple rules, ignoring the input features entirely:

| Strategy        | Behaviour                                            |
|:----------------|:-----------------------------------------------------|
| `most_frequent` | Always predicts the most common class                |
| `stratified`    | Predicts randomly in proportion to class frequencies |
| `uniform`       | Predicts each class with equal probability           |
| `constant`      | Always predicts a specified constant                 |

`most_frequent` on a 95/5 dataset always predicts "benign" → 95% accuracy. This is the baseline that any real model must beat — and it must beat it on metrics that matter (recall on attacks), not just accuracy.

---

## Concept: The Real Question

When you report model performance for a security tool, the question is not:
> "What percentage of all events did we classify correctly?"

The question is:
> "Of all the actual attacks, how many did we catch?"
> "Of all the alerts we raised, how many were real attacks?"

These are **recall** and **precision** for the attack class — covered in Exercise 3.

---

## Concept: Spotting the Trap Immediately

When you see a classification report with high accuracy but near-zero recall for the minority (attack) class:

```text
              precision   recall  f1-score  support
      benign       0.95     1.00      0.97      950
      attack       0.00     0.00      0.00       50
    accuracy                          0.95     1000
```

This tells you immediately: the model is useless for its security purpose. `accuracy = 0.95` is a lie.

**How to spot the trap — check attack-class recall**

`accuracy = 0.95` looks good. But the attack-class row tells the real story:

| Class  | precision | recall   |   f1 | support |
|:-------|----------:|:---------|-----:|--------:|
| benign |      0.95 | **1.00** | 0.97 |     950 |
| attack |      0.00 | **0.00** | 0.00 |      50 |

`recall = 0.00` for the attack class means **zero attacks were caught** — the headline accuracy number is hiding a model that has completely failed at its job.

<div class="lecture-visual">
  <img src="/static/lecture_assets/me_dummy_vs_lr.png" alt="Grouped bar chart comparing two models. DummyClassifier on the left has accuracy 0.95 and attack-class recall 0.00. LogisticRegression on the right has accuracy 0.99 and attack-class recall 0.77. The recall bars tell a very different story than the accuracy bars">
  <div class="vis-caption">Real lab numbers. Both models look fine on accuracy — the attack-class recall is what separates a useful model from a useless one.</div>
</div>

---

## What Each Task Asks You to Do

### Task 1: Create the Imbalanced Dataset

Generate 10,000 network events: 9,500 benign and 500 attacks (5% attack rate). Print the class distribution to confirm the imbalance.

### Task 2: Train a DummyClassifier

Fit a `DummyClassifier(strategy='most_frequent')` on the training data. Print its accuracy on the test set. Then print the classification report. Show that recall for attacks is 0.

### Task 3: Compare to a Real Classifier

Train a LogisticRegression on the same data. Compare accuracy AND recall-on-attacks between DummyClassifier and LogisticRegression.

### Task 4 (BONUS) — Why 95% is Not Impressive

Calculate: if there are 10,000 real network events per day and the DummyClassifier is deployed, how many attacks (at 5% rate) go undetected? Print the number. Then calculate the same for LogisticRegression with the recall you measured in Task 3.

---

## Expected Outputs

```text
TASK 1 — Class imbalance in the dataset
benign:  9500 (95.0%)
attack:   500 (5.0%)

TASK 2 — DummyClassifier: the accuracy trap
DummyClassifier accuracy: 0.950  ← looks good!

Classification report:
              precision    recall  f1-score   support

      benign       0.95      1.00      0.97      1900
      attack       0.00      0.00      0.00       100

    accuracy                           0.95      2000
   macro avg       0.47      0.50      0.49      2000
weighted avg       0.90      0.95      0.93      2000

TASK 3 — DummyClassifier vs LogisticRegression
Model                       Accuracy  Attack Recall
----------------------------------------------------
DummyClassifier                0.950          0.000
LogisticRegression             0.986          0.770

Of 100 test attacks: Dummy caught 0, LR caught ~77

TASK 4 (BONUS) — Daily missed attacks
Daily attacks (5% of 10,000): 500
  DummyClassifier          : 500 / 500 missed (100%)
  LogisticRegression       : 115 / 500 missed (23%)
```

> **Accuracy hides the difference:** The two models are 3.6 points of accuracy apart (0.950 and 0.986), but one catches no attacks and the other catches 77 of 100. The attacks overlap with benign traffic and a few labels are wrong, so 23 attacks are still missed.

---

## Common Mistakes

| Mistake                                         | Consequence                              | Fix                                                |
|:------------------------------------------------|:-----------------------------------------|:---------------------------------------------------|
| Reporting only accuracy for a security model    | Hides complete failure to detect attacks | Always report recall for attack class              |
| Not checking class balance before modelling     | Accuracy trap                            | Always call `value_counts()` first                 |
| Using DummyClassifier as the final model        | 0% attack detection rate                 | DummyClassifier is only a baseline, not a solution |
| Forgetting `zero_division=0` in precision_score | `UndefinedMetricWarning` when the model predicts no attacks | Pass `zero_division=0`          |

---

## Where next

- **Do the lab:** [Lab 1: The Accuracy Trap](handson.md)
- **Solution script:** [solution_the_accuracy_trap.py](solution_the_accuracy_trap.py)
- **Next exercise:** [Confusion Matrix](../2_confusion_matrix/lecture.md)
- **Lesson index:** [Lesson 1.5: Model Evaluation](../README.md)
