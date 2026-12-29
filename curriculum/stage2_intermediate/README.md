# Stage 2 — Intermediate Machine Learning

Stage 2 deals with real security data: messy logs, no labels, and models that look good until they meet new traffic. Four lessons cover features, ensembles, clustering and honest evaluation, then a project puts them together.

---

## Goal

Handle real-world messiness: engineer features from raw logs, build more powerful models, detect overfitting, and work with unsupervised data.

---

## What's New in Stage 2

| Concept               | Why it matters                                                         |
|:----------------------|:-----------------------------------------------------------------------|
| Feature engineering   | Raw logs are useless to ML — you must extract signal                   |
| Random Forests        | More powerful and robust than a single decision tree                   |
| Unsupervised learning | Detect anomalies without labelled attack data                          |
| Cross-validation      | Reliably measure model performance without overfitting your evaluation |

---

## Key Idea: Most Security Data Is Unlabelled

In Stage 1, every sample had a label (attack / benign). In the real world, you often don't have labels. No one has hand-labelled every connection in your firewall logs.

This is where **unsupervised learning** comes in — the model finds unusual patterns without needing to be told what an attack looks like.

---

## Lessons

| Lesson | What you do | Exercises | Slides |
|:--|:--|:--|:--|
| [Lesson 2.1: Feature Engineering](01_feature_engineering/README.md) | Turn raw log lines into ML-ready numerical features | 4 | [Light](01_feature_engineering/Lecture-6-Feature-Engineering.pptx) · [Dark](01_feature_engineering/Lecture-6-Feature-Engineering-dark.pptx) |
| [Lesson 2.2: Random Forests](02_random_forests/README.md) | An ensemble of decision trees: more accurate and less prone to overfitting | 4 | [Light](02_random_forests/Lecture-7-Random-Forests.pptx) · [Dark](02_random_forests/Lecture-7-Random-Forests-dark.pptx) |
| [Lesson 2.3: k-Means Clustering (Unsupervised Learning)](03_clustering_anomaly/README.md) | Find anomalous network behaviour without needing attack labels | 4 | [Light](03_clustering_anomaly/Lecture-8-Clustering-Anomaly-Detection.pptx) · [Dark](03_clustering_anomaly/Lecture-8-Clustering-Anomaly-Detection-dark.pptx) |
| [Lesson 2.4: Cross-Validation & Overfitting](04_overfitting_crossval/README.md) | Reliably estimate real-world model performance | 4 | [Light](04_overfitting_crossval/Lecture-9-Overfitting-CrossValidation.pptx) · [Dark](04_overfitting_crossval/Lecture-9-Overfitting-CrossValidation-dark.pptx) |

**Stage project:** [Network Intrusion Detector](project/intrusion_detector.py), a full pipeline on generated connections with KDD Cup-style features. The classes overlap, so the result is good but not perfect:

- **Attack or normal:** test AUC of 0.986 and an accuracy of 0.96.
- **Which attack:** 98% of the DoS connections are found, but only half of the R2L sessions. R2L is the rarest class, and such a session looks almost like a normal login. The overall accuracy of 0.95 hides that.
- **Threshold:** moving it from 0.50 to 0.30 raises the attacks caught from 90.9% to 95.4%. The price is 64 false alarms per 1,000 normal connections instead of 11.

---

## Dependencies

```bash
pip install pandas scikit-learn matplotlib seaborn
```

---

## Where next

- **Next stage:** [Stage 3: Neural networks](../stage3_neural_networks/README.md)
- **Previous stage:** [Stage 1: Classic ML](../stage1_classic_ml/README.md)
- **Course overview:** [README of the project](../../README.md)
