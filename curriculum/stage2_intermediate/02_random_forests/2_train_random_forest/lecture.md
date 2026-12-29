# Train a Random Forest

> Back to [Lesson 2.2: Random Forests](../README.md)

---

## What You Will Learn

- The key parameters of `RandomForestClassifier`
- How `oob_score=True` gives a free estimate of generalisation
- How to compare a single tree to a forest on the same data
- How to read the classification report for a binary security classifier

---

## Concept: RandomForestClassifier Key Parameters

```python
from sklearn.ensemble import RandomForestClassifier

rf = RandomForestClassifier(
    n_estimators=100,  # number of trees
    max_depth=None,  # individual tree depth (None = grow fully, then bag)
    max_features='sqrt',  # features considered at each split (sqrt(n_features) typical)
    oob_score=True,  # use out-of-bag samples for free validation
    n_jobs=-1,  # use all CPU cores
    random_state=42
)
```

| Parameter      | Effect                                                                         |
|:---------------|:-------------------------------------------------------------------------------|
| `n_estimators` | More trees → more stable predictions; diminishing returns after ~200           |
| `max_features` | Fewer features per split → more diverse trees → less correlation between trees |
| `max_depth`    | Limits individual tree depth; but random forests are usually grown fully       |
| `oob_score`    | If True, computes OOB accuracy automatically (free; no extra data needed)      |

> **Want to go deeper?** [Random forest (Wikipedia)](https://en.wikipedia.org/wiki/Random_forest)

---

## Concept: Feature Subsampling

At each split, the random forest considers only a **random subset** of features (not all features). This is the key difference from plain bagging. It ensures that even when one feature is very strong, different trees will use different primary splits, producing more diverse, less correlated trees.

Default: `max_features='sqrt'` → √(n_features) features considered per split.

**Feature subsampling at one node, three different trees**

The full feature pool: `[entropy, packer, vsize, imports, imp_ent, code_sz, sections]`. At each split, every tree is shown only a random subset of 2 of those features (√7 ≈ 2.6, rounded down).

| Tree | Random feature subset offered at this node | Best split chosen   |
|-----:|:-------------------------------------------|:--------------------|
|    1 | `[entropy, sections]`                      | splits on `entropy` |
|    2 | `[vsize, imports]`                         | splits on `vsize`   |
|    3 | `[entropy, imp_ent]`                       | splits on `entropy` |

The trees end up splitting on **different** features even when one feature (here, `entropy`) is genuinely strong — that diversity is what stops the trees from agreeing too closely with each other and is the real source of the forest's lower variance.

<div class="lecture-visual">
  <img src="/static/lecture_assets/rf_feature_subsampling.png" alt="Diagram showing the 7 PE features in a row of grey cards across the top. Beneath, three rows labelled Tree 1, Tree 2, Tree 3 each show the same seven cards but only two are highlighted (cyan, violet and orange respectively), the rest greyed out. Tree 1 highlights file_entropy and num_sections; Tree 2 highlights virtual_size_ratio and num_imports; Tree 3 highlights file_entropy and import_entropy. To the right of each row a coloured arrow points to the chosen split feature: file_entropy, virtual_size_ratio, file_entropy.">
  <div class="vis-caption">The same three trees as in the table. Even when one feature is genuinely strong, different trees pick different splits.</div>
</div>

For 7 features: √7 ≈ 2.6, and scikit-learn rounds down → 2 features considered at each node. This is small enough to create diversity but large enough to use the good features most of the time.

---

## Concept: Single Tree vs Forest

| Property           | Single Tree                                  | Random Forest                                      |
|:-------------------|:---------------------------------------------|:---------------------------------------------------|
| Training accuracy  | 100% (overfits)                              | 100% (also overfits, but ensemble averages it out) |
| Test accuracy      | 72.9%                                        | 84.4%                                              |
| Interpretability   | High — readable rules                        | Low — cannot read 100 trees                        |
| Stability          | Low — different samples → very different trees | High — ensemble is stable                          |
| Feature importance | Unstable (single tree dependent)             | Stable (averaged over 100 trees)                   |

The accuracies come from the lab data, where about 15% of the labels are wrong. No model can be expected to score much above 85% there, so the forest is close to the ceiling and the single tree is far below it.

<div class="lecture-visual">
  <img src="/static/lecture_assets/rf_tree_vs_forest.png" alt="Grouped bar chart comparing Single Tree (red) and Random Forest (cyan) on two metrics: Train accuracy and Test accuracy. Both reach 1.000 on Train. On Test the Single Tree drops to 0.729 while the Random Forest reaches 0.844. A dotted line marks the OOB score of 0.837. Title: Both fit the train set, only the forest holds up on test.">
  <div class="vis-caption">Same data, one tree against 100. Both fit the train set perfectly, but the forest loses far less on the jump to test.</div>
</div>

---

## What Each Task Asks You to Do

### Task 1: Train the Random Forest

Train `RandomForestClassifier(n_estimators=100, oob_score=True, random_state=42)`. Print training accuracy, test accuracy, and OOB score.

### Task 2: Compare Single Tree vs Forest

Print a side-by-side table comparing a single unlimited tree vs the random forest on: training accuracy, test accuracy, OOB score (if available).

### Task 3: Classification Report

Print `classification_report` for the forest predictions on the test set. Focus on recall for the malware class.

### Task 4 (BONUS) — Predict Probabilities

Use `predict_proba()` to get P(malware) for each test sample. Print the 5 samples with the highest malware probability that were actually benign (i.e., potential false positives) and the 5 actual malware with the lowest P(malware) (hardest-to-detect malware).

---

## Expected Outputs

```text
TASK 1 — Train RandomForestClassifier
Training accuracy: 1.000
Test accuracy:     0.844
OOB score: 0.837

TASK 2 — Single tree vs random forest comparison
Model                            Train    Test     OOB
-------------------------------------------------------
Single Tree (unlimited)          1.000   0.729     N/A
Random Forest (100 trees)        1.000   0.844   0.837

TASK 3 — Classification report
              precision    recall  f1-score   support

      benign       0.83      0.86      0.85       796
     malware       0.86      0.83      0.84       804

    accuracy                           0.84      1600
   macro avg       0.84      0.84      0.84      1600
weighted avg       0.84      0.84      0.84      1600

TASK 4 (BONUS) — Hard-to-classify samples
Top 5 false positive candidates (benign, high P_malware):
 file_entropy  has_packer_sig  P_malware
     7.006614               1       0.97
...
Top 5 hard-to-detect malware (low P_malware):
 file_entropy  has_packer_sig  P_malware
     5.262093               0       0.02
...
```

To the forest, these files look like the other class, and it is right: all ten files in the two lists carry a wrong label in this data. Reviewing such a list by hand is a good way to find labelling mistakes.

---

## Common Mistakes

| Mistake                                  | Consequence                           | Fix                                    |
|:-----------------------------------------|:--------------------------------------|:---------------------------------------|
| `n_jobs=1` (default)                     | Training 100 trees is slow            | Use `n_jobs=-1` to use all cores       |
| Forgetting `random_state`                | Non-reproducible results              | Always set `random_state=42`           |
| Confusing OOB score with training score  | OOB is an out-of-sample estimate      | OOB ≈ test score; training score ≈ 1.0 |
| Using `max_features=None` (all features) | Trees become more alike (less diverse) | Use 'sqrt' or 'log2'                   |

---

## Where next

- **Do the lab:** [Lab 2: Train a Random Forest](handson.md)
- **Solution script:** [solution_train_random_forest.py](solution_train_random_forest.py)
- **Next exercise:** [Feature Importance](../3_feature_importance/lecture.md)
- **Lesson index:** [Lesson 2.2: Random Forests](../README.md)
