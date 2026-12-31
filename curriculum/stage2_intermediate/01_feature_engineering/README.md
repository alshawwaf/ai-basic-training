# Feature Engineering

A model cannot read a log line. This lesson turns timestamps, addresses, byte counts and protocols into numbers that describe behaviour, scales them, and measures what each step is worth.

All texts and labs use one generated firewall log with 2,000 connections. The task is to predict which connections the firewall blocks. Always answering ALLOW scores 0.693 on the test rows, so read every accuracy against that.

## The steps and their texts

| Step | What it answers | Read | Lab |
|:--|:--|:--|:--|
| The Raw Log | Why does a model reject a log? | [Lecture](1_why_raw_logs_fail/lecture.md) | [Lab 1](1_why_raw_logs_fail/handson.md) |
| Transformation Plan | What happens to each column? | [Lecture](1b_transformation_plan/lecture.md) | [Lab 1](1_why_raw_logs_fail/handson.md) |
| Parse Hidden Numbers | How do counts become behaviour? | [Lecture](2_numeric_feature_extraction/lecture.md) | [Lab 2](2_numeric_feature_extraction/handson.md) |
| Security Knowledge | How does your experience get in? | [Lecture](2b_security_knowledge/lecture.md) | [Lab 2](2_numeric_feature_extraction/handson.md) |
| Encode Categories | Why not number the protocols? | [Lecture](3_categorical_encoding/lecture.md) | [Lab 3](3_categorical_encoding/handson.md) |
| The Scaling Problem | Why must columns be comparable? | [Lecture](4_scaling_and_validation/lecture.md) | [Lab 4](4_scaling_and_validation/handson.md) |
| Feature Impact | Which features earn their place? | [Lecture](4b_feature_impact/lecture.md) | [Lab 4](4_scaling_and_validation/handson.md) |
| The Full Pipeline | How does it survive live traffic? | [Lecture](5_full_pipeline/lecture.md) | Last step of [Lab 4](4_scaling_and_validation/handson.md) |

## What the labs measure

| Change | Before | After | Measured as |
|:--|--:|--:|:--|
| Port number becomes a risk score | 0.11 | 0.44 | Correlation with BLOCK |
| Label encoding becomes one-hot encoding | 0.755 | 0.807 | Accuracy, logistic regression |
| Raw columns become engineered features | 0.760 | 0.868 | Accuracy, logistic regression |
| Unscaled features become scaled | 0.677 | 0.863 | Accuracy, nearest neighbours |

## Run the labs and solutions

The labs share the file `firewall_log.py`, which you write in the first lab. The solution of each lab stands on its own. From the main folder of the project, run:

```bash
cd curriculum/stage2_intermediate/01_feature_engineering
python 1_why_raw_logs_fail/solution_why_raw_logs_fail.py
```

> **Takeaway:** Every feature is a claim about what makes an attack different from normal traffic. Write the claim down, build the feature, then measure it.
