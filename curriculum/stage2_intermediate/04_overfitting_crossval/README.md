# Cross-Validation & Overfitting

The deep tree in the lab scores 100% on its own training data and is still wrong on about one in five new connections. This lesson shows how to see overfitting as it happens and how k-fold cross-validation gives a score you can trust.

---

## Concept: Does Your Model Actually Generalise?

A model that is perfect on its training data but much worse on new data has **overfit** — memorised the training examples rather than learning general patterns.

This is the single most important concept to master before moving to neural networks.

---

## What is Overfitting?

The tree of depth 50 in [lab 2](2_bias_variance/handson.md):

```text
Training accuracy:   100.0%
Validation accuracy:  78.7%

-> A gap of 21.3 points: the model memorised the training data.
```

As model complexity increases, training and validation accuracy diverge:

| Model complexity | Training accuracy | Validation accuracy | Diagnosis                           |
|:-----------------|:------------------|:--------------------|:------------------------------------|
| Low (simple)     | Low               | Low                 | Underfitting — model too simple     |
| Medium           | High              | **Peaks here**      | Sweet spot — best generalisation    |
| High (complex)   | Very high         | Falls               | Overfitting — model memorises noise |

> The gap between training and validation accuracy is the overfitting signal. When the gap opens up, the model has learned noise specific to the training set.

The model has learned noise specific to the training set — patterns that don't exist in the real world. It's like a student who memorises exam answers without understanding the material.

### Signs of overfitting

- Large gap between training and test performance
- Model performance degrades significantly on new data
- Very complex model (deep tree, many parameters) on small dataset

---

## What is Underfitting?

The opposite problem: model is too simple to capture the real pattern.

The tree of depth 1 in the same lab:

```text
Training accuracy:   76.7%
Validation accuracy: 78.7%

→ No gap, but both are poor. The model hasn't learned enough.
```

---

## The Bias-Variance Tradeoff

|                    | High Bias (underfit) | High Variance (overfit)   |
|:-------------------|:---------------------|:--------------------------|
| **Training error** | High                 | Low                       |
| **Test error**     | High                 | High                      |
| **Gap**            | Small                | Large                     |
| **Fix**            | More complex model   | Regularisation, more data |

---

## Cross-Validation

Instead of a single train/test split, cross-validation gives you a more reliable estimate:

1. Split data into `k` folds (usually 5 or 10)
2. Train on k-1 folds, evaluate on the remaining fold
3. Repeat k times, rotating the evaluation fold
4. Final score = mean ± std across all folds

```text
5-Fold Cross-Validation (k=5), the tree of depth 5 in lab 3:

Fold 1: [EVAL][train][train][train][train]  -> score: 0.856
Fold 2: [train][EVAL][train][train][train]  -> score: 0.844
Fold 3: [train][train][EVAL][train][train]  -> score: 0.819
Fold 4: [train][train][train][EVAL][train]  -> score: 0.847
Fold 5: [train][train][train][train][EVAL]  -> score: 0.819

Final: 0.837 ± 0.015
```

```python
from sklearn.model_selection import cross_val_score

scores = cross_val_score(model, X, y, cv=5, scoring='roc_auc')
print(f"AUC: {scores.mean():.4f} ± {scores.std():.4f}")
```

A low standard deviation means your model is stable across different data splits.

---

## Regularisation (Reducing Overfitting)

### For Decision Trees / Random Forests

- `max_depth` — limit tree depth
- `min_samples_split` — require minimum samples per split
- `min_samples_leaf` — minimum samples per leaf

### For Logistic Regression

- `C` parameter — smaller C = stronger regularisation (penalises large coefficients)
- `penalty='l2'` (the default) or `penalty='l1'`, which needs another solver such as `solver='liblinear'`

---

## What to Notice When You Run It

1. The overfitting demo — train vs validation curve as tree depth increases
2. Cross-validation scores — compare to a single train/test split
3. The validation curve — find the sweet spot for `max_depth`

---

## Workshop: Overfitting and Cross-Validation

You will deeply understand overfitting by watching a decision tree's train-vs-validation accuracy diverge as depth increases, visualise the bias-variance tradeoff with three concrete models, then use k-fold cross-validation to get more reliable performance estimates than a single train/test split.

Read each lecture, do its lab, then compare your script with the solution.

| # | Exercise | What it covers | Read | Do | Check |
|:--|:--|:--|:--|:--|:--|
| 1 | **Overfitting Demo** | Sweep tree depth, watch train vs val accuracy diverge | [Lecture](1_overfitting_demo/lecture.md) | [Lab](1_overfitting_demo/handson.md) | [Solution](1_overfitting_demo/solution_overfitting_demo.py) |
| 2 | **Bias-Variance Tradeoff** | Underfit vs good fit vs overfit — visualise all three | [Lecture](2_bias_variance/lecture.md) | [Lab](2_bias_variance/handson.md) | [Solution](2_bias_variance/solution_bias_variance.py) |
| 3 | **K-Fold Cross-Validation** | cross_val_score, 5-fold vs 10-fold, mean score vs spread between folds | [Lecture](3_kfold_crossval/lecture.md) | [Lab](3_kfold_crossval/handson.md) | [Solution](3_kfold_crossval/solution_kfold_crossval.py) |
| 4 | **Validation Curve** | validation_curve(), automatic parameter sweep, plot | [Lecture](4_validation_curve/lecture.md) | [Lab](4_validation_curve/handson.md) | [Solution](4_validation_curve/solution_validation_curve.py) |

### Run a solution

Start it in the main folder of the project, the one that holds `curriculum`:

```bash
python curriculum/stage2_intermediate/04_overfitting_crossval/1_overfitting_demo/solution_overfitting_demo.py
```

---

## Where next

- **Stage project:** [intrusion_detector.py](../project/intrusion_detector.py)
- **Next stage:** [Stage 3: Neural networks](../../stage3_neural_networks/README.md)
- **Stage index:** [Stage 2: Intermediate ML](../README.md)
