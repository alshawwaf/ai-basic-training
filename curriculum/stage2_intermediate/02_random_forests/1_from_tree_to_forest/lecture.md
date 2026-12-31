# From Tree to Forest

A decision tree sorts malware from benign files with rules you can read. Left to grow, it also turns every wrong verdict in your training data into a rule. The answer is not a better tree but many different trees and a vote.

## A tree with no limit learns the mistakes

You met overfitting in the lesson Decision Trees: a deep tree fits its training files perfectly and does worse on new ones. This lab makes the problem hard on purpose. It has 8,000 Windows programs (PE files), the two classes overlap, and about 15% of the verdicts are wrong.

A tree with no depth limit keeps cutting until every training file sits in a leaf of its own class. A benign file with a wrong malware verdict gets its own small rule. The next benign file that looks like it is then called malware. The chart shows the price.

<div class="lecture-visual">
  <img src="/static/lecture_assets/rf_overfit_gap.png" alt="Bar chart of one unlimited tree: training accuracy 1.000, test accuracy 0.729, overfit gap 0.271.">
  <div class="vis-caption">One unlimited tree in the lab. A training accuracy of 1.000 is no achievement. The tree would reach it with any verdicts, even with random ones.</div>
</div>

## Bagging: many samples, many trees, one vote

A single analyst has blind spots. Ask a hundred who learned from different cases, and take the majority. Bagging does this with trees. The name is short for bootstrap aggregating.

1. Draw as many training files as you have, and put each one back after the draw. This is a **bootstrap sample**.
2. Train a deep tree on the sample.
3. Repeat, for example 100 times.
4. For a new file, count the votes of all trees.

Because files are put back, some appear twice or more and others not at all. Each tree sees about 63% of the files, and every tree misses other ones.

<div class="lecture-visual">
  <img src="/static/lecture_assets/rf_bagging_flow.png" alt="Flow diagram: the training data feeds samples 1 to K, each sample trains one tree, each tree gives a verdict of 1 or 0, and the majority vote is 1.">
  <div class="vis-caption">Bagging from top to bottom, with 1 for malware and 0 for benign. Tree 2 is wrong here, and the other trees outvote it.</div>
</div>

By hand it takes a few lines. The lab adds the vote and compares ten such trees with one:

```python
for i in range(10):
    idx = np.random.choice(n_train, n_train, replace=True)
    tree = DecisionTreeClassifier(random_state=i)
    tree.fit(X_train.iloc[idx], y_train.iloc[idx])
    all_preds.append(tree.predict(X_test))
```

One tree gets 0.729 of the new files right. Ten trees that vote reach 0.817, although each of them overfits as badly as the first.

## Why the vote is steadier

Train the same kind of model on another sample of files, and its results move. That movement is called **variance**. The lesson Cross-Validation & Overfitting measures it in full.

Averaging shrinks variance. If 100 trees made fully independent errors, the spread of their average would be ten times smaller. Real trees share most of their files, so the gain is smaller too. In the lab the spread of the accuracy falls from 0.012 to 0.003, about four times.

<div class="lecture-visual">
  <img src="/static/lecture_assets/rf_variance_reduction.png" alt="Dot chart of 20 runs. Single trees scatter around 0.723 with a spread of 0.012. Forests stay close to 0.841 with a spread of 0.003.">
  <div class="vis-caption">Twenty rounds, each with a fresh sample of the training files. The trees scatter, while the forests stay in a narrow band and score higher.</div>
</div>

## What a vote cannot repair

A vote removes mistakes that differ from tree to tree. It keeps a mistake that all trees share. If a whole malware family is missing from the training files, no tree knows it, and a hundred trees that do not know it do not help.

The verdicts set a ceiling as well. About 15% are wrong in the test files too, so a perfect detector would score about 0.85 here. The forest, at 0.844, is almost there.

> **Security angle:** Verdicts from threat feeds and sandboxes always contain errors. If they are scattered, a forest outvotes them, and one deep tree learns each of them. An attacker who can feed you samples will not scatter them. Many similar files with the same wrong verdict end up in nearly every tree. Ask where the training verdicts come from, and how many of them a person has checked.

<!-- -->

> **Takeaway:** One deep tree remembers its training files. Many trees that learned from different samples cancel each other's mistakes, as long as they do not all make the same one.
