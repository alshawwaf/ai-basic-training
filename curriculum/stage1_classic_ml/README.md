# Stage 1: Classic ML

You write a rule when you know the pattern. Machine learning finds the pattern for you: you show it examples with the right answers, and it works out the rule. This stage takes you from that idea to a phishing detector that you have trained and tested yourself.

You need a little Python and no experience with machine learning.

## What you can do afterwards

- Say what a feature, a label and a model are, with an example from security.
- Train three kinds of model with scikit-learn: linear regression, logistic regression and a decision tree.
- Explain why a detector can be 95% accurate and still catch nothing.
- Choose an alert threshold, and say what it costs in false alarms and missed attacks.

## The path every model takes

Two parts of the data stand side by side. The features describe each email or connection in numbers, and the label gives the right answer, such as spam or legitimate. Learning from labels is called supervised learning, and this stage uses nothing else.

1. Collect the data and clean it.
2. Split it into a training set and a test set.
3. Train the model on the training set.
4. Measure it on the test set, which it has never seen.
5. Improve it, then use it.

Do not choose settings by their test score, or that score becomes too good to be true. The lesson [Cross-Validation & Overfitting](../stage2_intermediate/04_overfitting_crossval/README.md) in stage 2 shows the clean way.

## The five lessons

About 7 hours 40 minutes together.

| Lesson | What you do | Time | Slides |
|:--|:--|:--|:--|
| 1.1 [What is Machine Learning?](01_what_is_ml/README.md) | Inspect a dataset before anything is trained | 100 min | [Light](01_what_is_ml/Lecture-1-What-is-ML.pptx) · [Dark](01_what_is_ml/Lecture-1-What-is-ML-dark.pptx) |
| 1.2 [Linear Regression](02_linear_regression/README.md) | Predict server response time from traffic | 90 min | [Light](02_linear_regression/Lecture-2-Linear-Regression.pptx) · [Dark](02_linear_regression/Lecture-2-Linear-Regression-dark.pptx) |
| 1.3 [Logistic Regression](03_logistic_regression/README.md) | Decide whether a URL is phishing | 90 min | [Light](03_logistic_regression/Lecture-3-Logistic-Regression.pptx) · [Dark](03_logistic_regression/Lecture-3-Logistic-Regression-dark.pptx) |
| 1.4 [Decision Trees](04_decision_trees/README.md) | Sort network traffic with rules you can read | 90 min | [Light](04_decision_trees/Lecture-4-Decision-Trees.pptx) · [Dark](04_decision_trees/Lecture-4-Decision-Trees-dark.pptx) |
| 1.5 [Model Evaluation](05_model_evaluation/README.md) | Judge a detector when attacks are rare | 90 min | [Light](05_model_evaluation/Lecture-5-Model-Evaluation.pptx) · [Dark](05_model_evaluation/Lecture-5-Model-Evaluation-dark.pptx) |

## The project: a phishing URL classifier

[phishing_detector.py](project/phishing_detector.py) runs the whole path on 4,000 generated URLs. The two classes overlap and about 3% of the labels are wrong, so no model can be perfect.

Logistic regression wins with a test AUC of 0.941; the two decision trees reach 0.881 and 0.844. AUC says how well a model ranks phishing above legitimate URLs: 1.0 is perfect, 0.5 is guessing.

## Set up

```bash
pip install pandas scikit-learn matplotlib seaborn
```

## Where to go from here

- **Start:** [What is Machine Learning?](01_what_is_ml/README.md)
- **Next stage:** [Stage 2: Intermediate ML](../stage2_intermediate/README.md), with messy logs and data without labels
- **Course overview:** [README of the project](../../README.md)
