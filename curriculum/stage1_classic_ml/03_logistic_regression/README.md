# Logistic Regression

Is this URL phishing, yes or no? Logistic regression answers with a probability. In this lesson you turn web addresses into numbers, train a classifier on 1,000 generated URLs, and choose the threshold at which a probability becomes an alert.

## What you build

You start with one feature, the length of a URL, and see why a straight line cannot answer a yes or no question. Then you count eight features per URL, train the model and read its mistakes. On 200 test URLs it catches 91 of 100 phishing URLs and raises 12 false alarms.

The last step moves the threshold. At 0.24 instead of 0.5 the same model catches 96 attacks, and the false alarms double to 24. Which setting is better depends on what each mistake costs.

## The four steps

| Step | You learn | Read | Build | Compare |
|:--|:--|:--|:--|:--|
| From Regression to Classification | Why a line fails, what the sigmoid does | [Lecture](1_from_regression_to_classification/lecture.md) | [Lab](1_from_regression_to_classification/handson.md) | [Solution](1_from_regression_to_classification/solution_from_regression_to_classification.py) |
| Feature Engineering for URLs | How an address becomes eight numbers | [Lecture](2_feature_engineering_urls/lecture.md) | [Lab](2_feature_engineering_urls/handson.md) | [Solution](2_feature_engineering_urls/solution_feature_engineering_urls.py) |
| Train and Evaluate | Scaling, weights, confusion matrix | [Lecture](3_train_and_evaluate/lecture.md) | [Lab](3_train_and_evaluate/handson.md) | [Solution](3_train_and_evaluate/solution_train_and_evaluate.py) |
| From Probability to Decision | Where an alert begins | [Lecture](4_threshold_tuning/lecture.md) | [Lab](4_threshold_tuning/handson.md) | [Solution](4_threshold_tuning/solution_threshold_tuning.py) |

## Run a solution

Start the script in the main folder of the project, the one that holds `curriculum`:

```bash
cd curriculum/stage1_classic_ml/03_logistic_regression
python 1_from_regression_to_classification/solution_from_regression_to_classification.py
```
