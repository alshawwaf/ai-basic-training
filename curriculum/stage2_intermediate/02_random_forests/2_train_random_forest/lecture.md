# Train a Random Forest

A vote among analysts is worth little if they all trained on the same cases and all look at the same clue first. A random forest therefore adds a second random draw, and gives you an honest test score on the side.

## A second draw keeps the trees different

Bagging gives every tree its own sample of files. The trees still tend to look alike, because one strong feature wins the first cut every time. In the lab data that feature is `has_packer_sig`: it is the best first cut of all seven.

So a random forest hides most features at every cut. The default is the square root of their number. For seven features that is 2.6, rounded down to 2. A tree must use the better of the two features it is offered, even if a stronger one exists.

<div class="lecture-visual">
  <img src="/static/lecture_assets/rf_feature_subsampling.png" alt="Table of seven features and three trees. Tree 1 is offered file_entropy and num_sections and splits on file_entropy. Tree 2 is offered virtual_size_ratio and num_imports and splits on virtual_size_ratio. Tree 3 is offered file_entropy and import_entropy and splits on file_entropy.">
  <div class="vis-caption">Three trees at one cut, as an example. Each may choose from two features only. Tree 2 is not offered entropy, so it has to start somewhere else than its two neighbours.</div>
</div>

Each tree gets a little weaker this way, and the vote gets better, because it now has more than one opinion to count.

## The settings that matter

```python
rf = RandomForestClassifier(
    n_estimators=100,      # number of trees
    max_features='sqrt',   # features offered at each cut
    oob_score=True,        # test each tree on the files it missed
    n_jobs=-1,             # use all processor cores
    random_state=42        # same result in every run
)
```

| Setting | What it does | Usual choice |
|:--|:--|:--|
| `n_estimators` | More trees give a steadier vote and take more time | 100, the default |
| `max_features` | Fewer features make the trees more different | `'sqrt'`, the default |
| `max_depth` | Limits how deep each tree grows | No limit: the vote handles the overfitting |

## A test score without a test set

Drawing with replacement leaves out about 37% of the files for each tree. They are called **out-of-bag**, or OOB. The tree has never seen them, so they can test it.

<div class="lecture-visual">
  <img src="/static/lecture_assets/rf_oob_concept.png" alt="Strip of 30 training files. About 63 percent are in the sample of one tree, about 37 percent are out of bag. Lab forest of 200 trees: OOB score 0.840, test 0.844.">
  <div class="vis-caption">The training files as one tree sees them. The files it did not draw become its private test set, and every tree has another one.</div>
</div>

For the OOB score, each training file is judged only by the trees that missed it. This does a similar job to **cross-validation**, which tests a model several times and keeps a different part of the data aside each time. The lesson Cross-Validation & Overfitting covers that method. The forest gets its estimate from a single training run.

## What the forest gains

<div class="lecture-visual">
  <img src="/static/lecture_assets/rf_tree_vs_forest.png" alt="Bar chart. Training accuracy is 1.000 for the single tree and for the forest. Test accuracy is 0.729 for the tree and 0.844 for the forest. The OOB score of the forest is 0.837.">
  <div class="vis-caption">One tree against 100 trees on the same files. Training accuracy cannot tell them apart. The OOB score of 0.837 comes close to the test result.</div>
</div>

Both models score 1.000 on the files they learned from, so never compare the OOB score with training accuracy. Compare it with the test score: 0.837 and 0.844. The forest pays for its lead of eleven points with clarity. You can read the rules of one tree, but not those of a hundred.

> **Security angle:** The forest gives each file a score between 0 and 1, the average vote of its trees. In the lab, the ten files where score and given verdict disagree most all carry a wrong verdict. An analyst can use the forest this way round. Sort by disagreement, review the top of the list, and repair the training data before the next run.

<!-- -->

> **Takeaway:** A random forest draws twice, files for each tree and features for each cut. The files each tree missed give you a fair test score without setting any data aside.
