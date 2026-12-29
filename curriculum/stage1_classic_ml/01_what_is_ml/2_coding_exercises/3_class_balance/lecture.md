# Class Balance & the Accuracy Trap

> Read this guide fully before opening the lab.

---

## What You Will Learn

- What class imbalance is and why it matters more in security than anywhere else
- How to measure it and calculate the imbalance ratio
- Why a model with 95% accuracy can catch zero attacks
- How to calculate the **naive baseline** — the accuracy a model gets without learning anything

---

## Concept: What Class Imbalance Is

> **Want to go deeper?** [Supervised Learning — Wikipedia](https://en.wikipedia.org/wiki/Supervised_learning)

In a classification dataset, **class imbalance** means one class has far more examples than another.

This is the rule in security ML, not the exception. Four public datasets, counted:

| Public dataset | Samples | Fraud, spam or attacks |
|:--|--:|--:|
| [Credit card payments](https://www.tensorflow.org/tutorials/structured_data/imbalanced_data) | 284,807 | 492 (0.17%) |
| [SMS messages](https://archive.ics.uci.edu/dataset/228/sms+spam+collection) | 5,574 | 747 (13.4%) |
| [Network flows, CICIDS2017](https://arxiv.org/abs/1910.02203) | 2,830,743 | 557,646 (19.7%) |
| [URLs, PhiUSIIL](https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset) | 235,795 | 100,945 (42.8%) |

A high share says little about your own network. In CICIDS2017, for example, the attacks were launched on purpose from one test network against another. Live traffic usually holds far fewer. Count the classes in your own data before you train.

The digits dataset in this lesson is **balanced**. Every class has between 174 and 183 samples, so accuracy is a fair measure of model quality:

<div class="lecture-visual">
  <img src="/static/lecture_assets/class_balance_digits.png" alt="Bar chart of the digits dataset showing all ten digit classes with 174 to 183 samples each">
  <div class="vis-caption">Real <code>value_counts()</code> output for <code>digits.target</code>. The largest class has 183 samples, the smallest 174 (ratio 1.05 : 1).</div>
</div>

A dataset with rare attacks looks very different. This example has 9,500 normal samples and 500 attacks:

<div class="lecture-visual">
  <img src="/static/lecture_assets/class_balance_security.png" alt="Bar chart with a tall blue Normal bar at 9500 and a tiny red Attack bar at 500">
  <div class="vis-caption">A 95% / 5% split. The model can "cheat" by always predicting Normal and still reach 95% accuracy.</div>
</div>

---

## Concept: The Naive Accuracy Trap

Here is a model that achieves 95% accuracy on a network intrusion dataset:

```python
def predict(connection):
    return "normal"  # always. no matter what.
```

It has learned nothing. It does not look at a single feature. It simply predicts the majority class every time.

If 95% of your data is labelled "normal," this strategy scores 95% — and catches **zero attacks**. The confusion matrix, a table that counts every kind of right and wrong answer, shows the failure:

<div class="lecture-visual">
  <img src="/static/lecture_assets/class_balance_trap.png" alt="Confusion matrix where TN=9500, FP=0, FN=500, TP=0; title says always predict Normal, accuracy 95 percent, recall 0 percent">
  <div class="vis-caption">Every real attack falls into the FN cell (false negative, a missed attack). Accuracy still reads 95% because the 9,500 normal samples dominate the count.</div>
</div>

This is called the **naive baseline** — the score an unintelligent model achieves by always predicting the majority class. An accuracy near this number proves nothing. An accuracy below it does not make a model useless either: in Lesson 1.5 one setting has an accuracy of 94.5% and catches 95 of 100 attacks.

The trap is easy to fall into:

**The Accuracy Trap — step by step**

|   # | What you do          | What you think          | What's actually happening                      |
|----:|:---------------------|:------------------------|:-----------------------------------------------|
|   1 | Train the model      | "Time to see the score" | model memorises *"always say normal"*          |
|   2 | See **95% accuracy** | "Looks great!"          | accuracy is dominated by 95% normal traffic    |
|   3 | Deploy to production | "Ship it"               | model has never correctly flagged an attack    |
|   4 | Attacks arrive       | *(silence)*             | **every attack goes undetected · recall = 0%** |

- You train a model
- You see 95% accuracy
- You conclude the model is excellent
- You deploy it
- Every single attack goes undetected

Check the class balance before you train, and never read accuracy without recall next to it.

---

## Concept: The Metrics That Expose the Trap

Accuracy is:

```text
(correct predictions) / (total predictions)
```

It does not distinguish between types of correct and types of wrong. You need metrics that do:

| Metric                   | What it measures                                                   |
|:-------------------------|:-------------------------------------------------------------------|
| **Precision**            | Of all the times the model said "attack" — how often was it right? |
| **Recall** (Sensitivity) | Of all the actual attacks — how many did the model catch?          |
| **F1-score**             | Harmonic mean of precision and recall — a single balanced number   |

The naive model has:

- Accuracy: 95% ← looks good
- Recall (attack class): 0% ← catches nothing
- F1-score (attack class): 0% ← useless

You will calculate all of these properly in **Lesson 1.5 — Model Evaluation**. For now, learn to spot the problem before it happens.

---

## Concept: How to Measure Imbalance

```python
counts = df["target"].value_counts()

majority = counts.max()  # most frequent class
minority = counts.min()  # least frequent class
ratio = majority / minority
```

Rule of thumb for how serious the imbalance is:

| Ratio        | Severity       | Action                                                      |
|:-------------|:---------------|:------------------------------------------------------------|
| 1:1 – 2:1    | Balanced       | None needed                                                 |
| 2:1 – 10:1   | Mild imbalance | Use `class_weight="balanced"`                               |
| 10:1 – 100:1 | Severe         | Oversample minority (SMOTE) or undersample majority         |
| > 100:1      | Extreme        | Anomaly detection approaches; standard classifiers struggle |

---

## Concept: What You Can Do About It

It helps to know that these techniques exist. Anomaly detection comes back in Lesson 2.3 and class weights in Stage 3. The course does not use the other two:

**`class_weight="balanced"` (easiest)**
Many scikit-learn classifiers accept this parameter, such as logistic regression, decision trees and random forests. It automatically penalises errors on the minority class more heavily during training. Zero extra code.

```python
model = LogisticRegression(class_weight="balanced")
```

**Oversampling the minority class (SMOTE)**
Generates synthetic samples of the minority class to even out the distribution. The `imbalanced-learn` library provides this.

**Undersampling the majority class**
Randomly remove majority class samples. Simple but discards real data. Only use when data is plentiful.

**Anomaly detection framing**
Instead of classifying normal vs attack, model "what does normal look like?" and flag anything that deviates significantly. This sidesteps the label problem entirely — useful when you have very few attack examples.

---

## What Each Task Asks You to Do

### Task 1: Count samples per class

`df["target"].value_counts().sort_index()` counts each class and sorts by label.

`.sort_index()` forces 0, 1, 2... order (rather than sorted by count). Always use this when you want to see the natural label ordering.

### Task 2: Calculate the imbalance ratio

Get `.max()` and `.min()` from the counts Series. Divide. Print with context.

Then print what the naive accuracy would be for a hypothetical security dataset with a 19:1 ratio (95% vs 5%) — just arithmetic, no model needed.

### Task 3: Simulate the security scenario

Create two variables: `normal_count = 950`, `attack_count = 50`.

Calculate:

- What percentage is normal? (950/1000 × 100)
- What accuracy does a model that always predicts "normal" achieve?
- What percentage of attacks does it catch?

Print these formatted clearly.

### Task 4: ASCII bar chart

Loop over the class counts. For each class, print a bar of `#` characters proportional to its count. This builds the habit of visual sanity-checking.

---

## The Bigger Picture

This lesson uses a balanced dataset intentionally — it lets you learn the workflow without fighting imbalance at the same time. In **Lesson 1.5** you will work with an imbalanced one: 95% benign traffic and 5% attacks.

In every classification lesson from this point on, the first check after loading data is: what is the class distribution? Before checking accuracy. Before looking at any other metric. Always.

---

## Where next

- **Do the lab:** [Lab 3: Class Balance & the Accuracy Trap](handson.md)
- **Solution script:** [solution_class_balance.py](solution_class_balance.py)
- **Next exercise:** [Visualising Your Data](../4_visualise/lecture.md)
- **Lesson index:** [Lesson 1.1: What is Machine Learning?](../../README.md)
