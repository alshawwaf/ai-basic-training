# Stage 2: Intermediate ML

Real security data is messy. Logs are text, most of them have no labels, and a model that looks good today can fail on tomorrow's traffic. This stage deals with all three problems and ends with a network intrusion detector.

It builds on stage 1. You should know what a decision tree is, why the test set stays hidden, and what precision, recall and AUC measure.

## What you can do afterwards

- Turn raw log lines into numbers that a model can learn from.
- Train a random forest, and say why many trees beat one.
- Find unusual connections in data that nobody has labelled.
- Measure a model so that the score still holds on new traffic.

## Most security data has no labels

In stage 1 every example came with its answer. Nobody has marked each connection in a firewall log as attack or benign. Unsupervised learning works without those answers: it groups similar connections and shows what fits no group. That is a reason to look closer, not proof of an attack.

## The four lessons

6 hours together.

| Lesson | What you do | Time | Slides |
|:--|:--|:--|:--|
| 2.1 [Feature Engineering](01_feature_engineering/README.md) | Turn a firewall log into features and measure what each step is worth | 90 min | [Light](01_feature_engineering/Lecture-6-Feature-Engineering.pptx) · [Dark](01_feature_engineering/Lecture-6-Feature-Engineering-dark.pptx) |
| 2.2 [Random Forests](02_random_forests/README.md) | Separate malware from benign programs with many trees that vote | 90 min | [Light](02_random_forests/Lecture-7-Random-Forests.pptx) · [Dark](02_random_forests/Lecture-7-Random-Forests-dark.pptx) |
| 2.3 [k-Means Clustering](03_clustering_anomaly/README.md) | Group connections without labels and flag the outliers | 90 min | [Light](03_clustering_anomaly/Lecture-8-Clustering-Anomaly-Detection.pptx) · [Dark](03_clustering_anomaly/Lecture-8-Clustering-Anomaly-Detection-dark.pptx) |
| 2.4 [Cross-Validation & Overfitting](04_overfitting_crossval/README.md) | Test a model fairly and choose a setting you can defend | 90 min | [Light](04_overfitting_crossval/Lecture-9-Overfitting-CrossValidation.pptx) · [Dark](04_overfitting_crossval/Lecture-9-Overfitting-CrossValidation-dark.pptx) |

## The project: a network intrusion detector

[intrusion_detector.py](project/intrusion_detector.py) trains random forests on 6,700 generated connections, with features in the style of the KDD Cup intrusion data. The classes overlap, so the result is good but not perfect:

- **Attack or normal:** the test AUC is 0.986 and the accuracy 0.96.
- **Which attack:** the model finds 98% of the DoS connections, but only half of the R2L sessions (remote to local). R2L is the rarest class and looks almost like a normal login. The overall accuracy of 0.95 hides that.
- **Threshold:** moving it from 0.50 to 0.30 raises the attacks caught from 90.9% to 95.4%. The price is 64 false alarms per 1,000 normal connections instead of 11.

## Set up

The packages are the same as in stage 1:

```bash
pip install pandas scikit-learn matplotlib seaborn
```

## Where to go from here

- **Start:** [Feature Engineering](01_feature_engineering/README.md)
- **Next stage:** [Stage 3: Neural Networks](../stage3_neural_networks/README.md), with models that learn their own features
- **Previous stage:** [Stage 1: Classic ML](../stage1_classic_ml/README.md)
- **Course overview:** [README of the project](../../README.md)
