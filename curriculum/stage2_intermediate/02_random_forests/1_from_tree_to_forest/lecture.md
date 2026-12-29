# From Tree to Forest

> Back to [Lesson 2.2: Random Forests](../README.md)

---

## What You Will Learn

- Why a single decision tree with no depth limit overfits dramatically
- What bagging (Bootstrap Aggregation) does and why it helps
- How averaging predictions from many trees reduces variance
- Why random forests outperform single trees on noisy data

---

## Concept: The Single Tree Overfit Problem

A single `DecisionTreeClassifier` with `max_depth=None` will grow until every training sample is perfectly classified — memorising noise, outliers, and peculiarities of the training set. On new data, those memorised patterns don't generalise.

<div class="lecture-visual">
  <img src="/static/lecture_assets/rf_overfit_gap.png" alt="Bar chart with two bars. Left green bar 'Training accuracy' reaches 1.000 with the value labelled. Right red bar 'Test accuracy' reaches 0.729 with the value labelled. An orange double-headed arrow between the two bar tops marks the overfit gap = 0.271. Title: Single DecisionTree with no depth limit memorises the training set.">
  <div class="vis-caption">Real lab numbers from <code>DecisionTreeClassifier(max_depth=None)</code> on the PE files. A training accuracy of 1.000 is the warning sign: the tree has memorised noise, not learned a rule.</div>
</div>

These numbers come from the lab data, where the classes overlap and about 15% of the labels are wrong. The tree keeps splitting until every wrong label fits too, so it learns the mistakes as if they were rules.

> **Want to go deeper?** [Decision tree learning (Wikipedia)](https://en.wikipedia.org/wiki/Decision_tree_learning)

---

## Concept: Bootstrap Aggregation (Bagging)

Bagging creates diversity among trees:

1. Draw a **bootstrap sample** — randomly sample N rows from the training set *with replacement*
2. Train one tree on that sample
3. Repeat K times → K different trees, each slightly different
4. **Aggregate** predictions: majority vote (classification) or average (regression)

<div class="lecture-visual">
  <img src="/static/lecture_assets/rf_bagging_flow.png" alt="Top-down bagging flow diagram. A grey 'Training data (N rows)' box at the top. Four arrows point down to four cyan bootstrap sample boxes labelled Sample 1 to Sample K. Each bootstrap sample feeds a violet tree box (Tree 1 to Tree K). Each tree outputs a circle showing its individual prediction (1, 0, 1, 1) coloured green or red. A black box at the bottom reads 'Majority vote → final prediction = 1'.">
  <div class="vis-caption">The full bagging pipeline. K different bootstrap samples create K different trees; their majority vote becomes the ensemble's answer.</div>
</div>

Because each tree sees a different random subset, no single noisy point can dominate all trees. The ensemble averages out errors.

**Out-of-Bag (OOB) samples:** In each bootstrap sample, ~37% of training rows are *not* sampled. These "out-of-bag" samples can be used as a free validation set, giving an unbiased estimate of test performance without a separate hold-out set.

<div class="lecture-visual">
  <img src="/static/lecture_assets/rf_oob_concept.png" alt="Strip of 30 cells representing training rows. About two-thirds of the cells are coloured cyan (rows that landed in this tree's bootstrap sample) and one-third are orange (out-of-bag rows). A two-row legend explains the colours. A bottom caption reads: oob_score on the lab forest of 200 trees = 0.840, test = 0.844. OOB tracks the held-out test score for free.">
  <div class="vis-caption">Each bootstrap leaves about 37% of the rows untouched. scikit-learn uses those orange rows as a free validation set, so no separate hold-out is needed.</div>
</div>

> **Want to go deeper?** [Random forest (Wikipedia)](https://en.wikipedia.org/wiki/Random_forest)

---

## Concept: Why Averaging Reduces Variance

If each tree makes an error with variance σ², but errors are independent:

- Averaging N trees → variance σ²/N
- Standard deviation √(σ²/N) = σ/√N

With 100 fully independent trees, the standard deviation of predictions would be 10× smaller than a single tree. Real trees share most of their training rows, so their errors are partly correlated and the gain is smaller: in the lab the spread of the accuracy falls from 0.012 to 0.003, about 4×. Random forests get the benefit of reduced variance while keeping the bias of individual trees similar.

<div class="lecture-visual">
  <img src="/static/lecture_assets/rf_variance_reduction.png" alt="Scatter plot with 20 points per series across the x-axis (run 0 to 19). Red dots show single-tree test accuracy with mean 0.723 and a visible spread of 0.012. Cyan dots show random-forest test accuracy clustered tightly around 0.841 with a spread of 0.003. Two horizontal dashed lines mark the means. Annotation: the single tree is 4.4 times more variable.">
  <div class="vis-caption">20 runs, each on a fresh bootstrap sample of the training data. Single trees scatter; the forests stay close to the same accuracy. That tight cluster <em>is</em> the variance reduction.</div>
</div>

---

## What Each Task Asks You to Do

### Task 1: Single Tree with No Limit

Train `DecisionTreeClassifier(max_depth=None)` on the PE file dataset. Print training and test accuracy. Calculate the overfit gap.

### Task 2: Manual Bagging Demo

Without using RandomForest, manually create 10 bootstrap samples from the training data, train a tree on each, and average their predictions. Compare accuracy to the single unlimited tree.

### Task 3: Show the Variance Reduction

Draw 20 fresh bootstrap samples of the training data. On each one, train an unlimited tree and a random forest (n_estimators=100). Record the test accuracies and compute mean and std for both groups. Changing only the seed is not enough: a single tree that sees the same rows again changes much less. Show that the std of forest accuracies is much smaller.

### Task 4 (BONUS) — OOB Score

Train a `RandomForestClassifier(oob_score=True)`. Print `model.oob_score_` and compare it to the actual test accuracy. Verify that OOB is a reliable estimate.

---

## Expected Outputs

```text
TASK 1 — Single unlimited decision tree
Training accuracy: 1.000
Test accuracy:     0.729
Overfit gap: 0.271

TASK 2 — Manual bagging (10 trees, bootstrap sampling)
Single tree test accuracy:    0.729
Manual ensemble (10 trees): 0.817

TASK 3 — Single tree vs forest: variance comparison
20 single trees: mean=0.723, std=0.012
20 random forests: mean=0.841, std=0.003

TASK 4 (BONUS) — OOB score as free validation estimate
OOB score: 0.840
Test score: 0.844
Difference: 0.005 <- small = OOB is reliable
```

Ten bagged trees already gain almost 9 points over one tree, and the forests gain about 12. The forest accuracies also spread about four times less. The scores stop near 0.85 because about 15% of the labels in the lab data are wrong, in the test set too.

---

## Common Mistakes

| Mistake                                | Consequence                                                     | Fix                                                  |
|:---------------------------------------|:----------------------------------------------------------------|:-----------------------------------------------------|
| Using `max_depth=None` in production   | Overfitting, poor generalisation                                | Always set a depth limit or use random forest        |
| Drawing with `replace=False`           | Every tree gets the same rows, so the vote gains almost nothing | Use `np.random.choice(..., replace=True)`            |
| Comparing OOB to training accuracy     | OOB should compare to TEST accuracy                             | OOB approximates test set performance                |
| Using too few trees (n_estimators=5)   | High variance remains                                           | Use 100 as the default; Exercise 4 finds the minimum |

---

## Where next

- **Do the lab:** [Lab 1: From Tree to Forest](handson.md)
- **Solution script:** [solution_from_tree_to_forest.py](solution_from_tree_to_forest.py)
- **Next exercise:** [Train a Random Forest](../2_train_random_forest/lecture.md)
- **Lesson index:** [Lesson 2.2: Random Forests](../README.md)
