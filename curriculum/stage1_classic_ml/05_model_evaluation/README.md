# Model Evaluation

When attacks are rare, accuracy misleads: a model that never raises an alert still scores 95% on the data of this lesson. Here you build the figures that show what a detector is worth, and you end with the setting you would recommend to a customer.

## What you build

One set of 10,000 simulated network events serves all five labs. 5% of them are attacks, the attacks overlap with normal traffic, and 20 labels are wrong on purpose. On 2,000 test events a logistic regression is right 98.6% of the time. It still misses 23 of 100 attacks and raises 6 false alarms.

The last step moves the threshold of that same model. At 0.05 it catches 95 of 100 attacks, and more than half of its alerts are false. At 0.79 nearly every alert is real, and 33 attacks pass. You learn to put this choice into words a customer can decide on.

## The five steps

| Step | You learn | Read | Build | Compare |
|:--|:--|:--|:--|:--|
| The Baseline to Beat | What a model scores for doing nothing | [Lecture](1_the_accuracy_trap/lecture.md) | [Lab](1_the_accuracy_trap/handson.md) | [Solution](1_the_accuracy_trap/solution_the_accuracy_trap.py) |
| Confusion Matrix | The four outcomes, and the scores read from them | [Lecture](2_confusion_matrix/lecture.md) | [Lab](2_confusion_matrix/handson.md) | [Solution](2_confusion_matrix/solution_confusion_matrix.py) |
| Precision, Recall, F1 | Trust in the alerts against coverage of the attacks | [Lecture](3_precision_recall_f1/lecture.md) | [Lab](3_precision_recall_f1/handson.md) | [Solution](3_precision_recall_f1/solution_precision_recall_f1.py) |
| ROC Curve and AUC | How to compare models without fixing a threshold | [Lecture](4_roc_and_auc/lecture.md) | [Lab](4_roc_and_auc/handson.md) | [Solution](4_roc_and_auc/solution_roc_and_auc.py) |
| Threshold Tuning | How to choose the setting from cost and workload | [Lecture](5_threshold_tuning/lecture.md) | [Lab](5_threshold_tuning/handson.md) | [Solution](5_threshold_tuning/solution_threshold_tuning.py) |

## Run a solution

Start the script in the main folder of the project, the one that holds `curriculum`:

```bash
cd curriculum/stage1_classic_ml/05_model_evaluation
python 1_the_accuracy_trap/solution_the_accuracy_trap.py
```

After this lesson you have everything for the project of stage 1, [phishing_detector.py](../project/phishing_detector.py).
