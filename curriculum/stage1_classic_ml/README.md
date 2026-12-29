# Stage 1 — Classic Machine Learning

Stage 1 takes you from "what is a model" to a trained and properly evaluated phishing classifier. Five lessons, each built on a security example and scikit-learn, and one project that ties them together.

---

## Goal

Understand what ML is, how models learn from data, and build your first classifiers using scikit-learn.

---

## The Core Idea

**Traditional programming:** you write the rules.

```python
if "free money" in email:
    mark_as_spam()
```

**Machine learning:** you show labelled examples, and the computer figures out the rules.

Imagine you have 10,000 emails that your security team has already reviewed. Each email is described by measurable properties — word count, number of links, whether there's an attachment, how old the sender's domain is. Each one has also been tagged: spam or legitimate. You hand all of that to a model and ask it to find the pattern.

**The data** — `emails` is 10,000 rows, one per email. Each row is a list of measurable properties:

```python
# word_count, num_links, has_attachment, domain_age_days
emails[0] = [42, 8, 1, 3]
```

**The labels** — `labels` is the correct answer for each email, in the same order:

```python
labels = [1, 0, 1, 1, 0, ...]  # 1 = spam, 0 = legitimate
```

The connection between them is position: `emails[0]` pairs with `labels[0]`, `emails[1]` with `labels[1]`, and so on for all 10,000. There is no ID column linking them — the lists must stay in the same order. If you shuffle one without shuffling the other, the model learns nonsense.

**Training** — `.fit()` reads through all 10,000 pairs and adjusts the model's internal numbers until its predictions match the labels:

```python
model.fit(emails, labels)
```

The model has now found a pattern like *"emails with many links + a very young sender domain tend to be spam"*. It encodes that pattern as numbers (weights) — not as rules you wrote.

**Prediction** — `.predict()` takes one new email the model has never seen and applies the pattern it learned during `.fit()`:

```python
model.predict([new_email])  # a list with one row

# → [1] (spam)
```

You never told it what spam looks like — it worked it out from the examples.

ML is pattern recognition at scale. Instead of hand-crafting rules, you hand the model data and let it extract patterns automatically. This is why it works well in cybersecurity — attackers constantly change their tactics, but their *statistical patterns* often persist across campaigns.

> **Want to go deeper?** [Machine Learning — Wikipedia](https://en.wikipedia.org/wiki/Machine_learning) — a thorough overview of what ML is, how it works, and where it is applied.

---

## Three Types of ML

| Type              | How it learns                                     | Cyber example                         |
|:------------------|:--------------------------------------------------|:--------------------------------------|
| **Supervised**    | Labeled examples: "this is malware / this is not" | Malware classifier, phishing detector |
| **Unsupervised**  | No labels — finds structure on its own            | Anomaly detection in network traffic  |
| **Reinforcement** | Learns by trial and error with rewards            | Automated pentesting agents           |

**Stage 1 focuses on supervised learning** — the most practical and widely used type.

> **Want to go deeper?** [Supervised Learning — Wikipedia](https://en.wikipedia.org/wiki/Supervised_learning) — covers the full concept, with links to unsupervised and reinforcement learning for comparison.

---

## The ML Workflow

This loop applies to every single ML project you'll ever build:

1. Get data
2. Clean and prepare it
3. Split it into a training set and a test set
4. Train a model on the training set
5. Evaluate on the test set
6. Tune, then repeat from step 4
7. Deploy and use

The split in step 3 is critical: you never evaluate on data the model was trained on, because it would look artificially good. You need to test on data it has never seen — just like in real life. The same goes for tuning: if you keep the settings with the best test score, that score becomes too good as well. Compare settings on a separate validation set or with cross-validation, as in [Lesson 2.4](../stage2_intermediate/04_overfitting_crossval/README.md), and keep the test set for the last check.

> **Want to go deeper?** [Training, Validation, and Test Sets — Wikipedia](https://en.wikipedia.org/wiki/Training,_validation,_and_test_data_sets) — explains the purpose of each split and why evaluating on training data gives falsely optimistic results.

---

## Key Vocabulary

| Term                | Plain English                                                               | Learn more                                                                                                   |
|:--------------------|:----------------------------------------------------------------------------|:-------------------------------------------------------------------------------------------------------------|
| **Feature**         | An input variable (e.g. URL length, number of dots in domain)               | [Feature Engineering — Wikipedia](https://en.wikipedia.org/wiki/Feature_engineering)                         |
| **Label / Target**  | The answer the model predicts (e.g. phishing = 1, legit = 0)                |                                                                                                              |
| **Training set**    | Data used to teach the model                                                |                                                                                                              |
| **Test set**        | Held-out data used to evaluate the model honestly                           |                                                                                                              |
| **Accuracy**        | % of predictions that were correct — often misleading in security           | [Precision and Recall — Wikipedia](https://en.wikipedia.org/wiki/Precision_and_recall)                       |
| **Overfitting**     | Model memorised training data but fails on new data                         | [Overfitting — Wikipedia](https://en.wikipedia.org/wiki/Overfitting)                                         |
| **Underfitting**    | Model is too simple to capture the real pattern                             | ↑ same article                                                                                               |
| **Class imbalance** | One label appears far more often — normal traffic vastly outnumbers attacks | [Imbalanced Data — Wikipedia](https://en.wikipedia.org/wiki/Oversampling_and_undersampling_in_data_analysis) |

---

## Lessons

| Lesson | What you do | Exercises | Slides |
|:--|:--|:--|:--|
| [Lesson 1.1: What is Machine Learning?](01_what_is_ml/README.md) | Load, inspect and visualise a dataset before training anything | 5 | [Light](01_what_is_ml/Lecture-1-What-is-ML.pptx) · [Dark](01_what_is_ml/Lecture-1-What-is-ML-dark.pptx) |
| [Lesson 1.2: Linear Regression](02_linear_regression/README.md) | Predict a continuous value: server response time from traffic load | 4 | [Light](02_linear_regression/Lecture-2-Linear-Regression.pptx) · [Dark](02_linear_regression/Lecture-2-Linear-Regression-dark.pptx) |
| [Lesson 1.3: Logistic Regression](03_logistic_regression/README.md) | Make binary decisions: phishing URL, yes or no | 4 | [Light](03_logistic_regression/Lecture-3-Logistic-Regression.pptx) · [Dark](03_logistic_regression/Lecture-3-Logistic-Regression-dark.pptx) |
| [Lesson 1.4: Decision Trees](04_decision_trees/README.md) | Classify network traffic as threat or benign with rule-based splits | 4 | [Light](04_decision_trees/Lecture-4-Decision-Trees.pptx) · [Dark](04_decision_trees/Lecture-4-Decision-Trees-dark.pptx) |
| [Lesson 1.5: Model Evaluation](05_model_evaluation/README.md) | Accuracy, precision, recall, F1 and the confusion matrix: what they mean and when to use each | 5 | [Light](05_model_evaluation/Lecture-5-Model-Evaluation.pptx) · [Dark](05_model_evaluation/Lecture-5-Model-Evaluation-dark.pptx) |

**Stage project:** [Phishing URL Classifier](project/phishing_detector.py), an end-to-end pipeline on a generated phishing URL dataset. The two URL classes overlap and about 3% of the labels are wrong. LogisticRegression wins the comparison with a test AUC of 0.9408, ahead of the two trees (0.8810 and 0.8441).

---

## Dependencies

```bash
pip install pandas scikit-learn matplotlib seaborn
```

---

## Where next

- **Next stage:** [Stage 2: Intermediate ML](../stage2_intermediate/README.md)
- **Course overview:** [README of the project](../../README.md)
