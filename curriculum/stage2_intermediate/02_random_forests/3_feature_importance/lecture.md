# Feature Importance

> Back to [Lesson 2.2: Random Forests](../README.md)

---

## What You Will Learn

- How random forest feature importances are more stable than single-tree importances
- Which PE file features are most predictive of malware
- How to measure importance stability across multiple training runs
- How to use importances for feature selection

---

## Concept: Stability of Feature Importances

A single decision tree's feature importance depends heavily on which training sample it saw. Two trees trained on different samples can produce very different importance rankings.

A random forest averages importances over 100 trees, each trained on a different bootstrap sample. This produces a stable ranking: retrain on a fresh sample and the top features remain roughly the same.

**Measuring stability:**
Train the model 20 times, each time on a fresh bootstrap sample of the training data. For each feature, compute the std of its importance across runs. A small std means the feature's importance is consistent and trustworthy. Give the single tree and the forest the same samples. Changing only the seed would be unfair: a single tree would then see the same rows every time and look more stable than it is.

<div class="lecture-visual">
  <img src="/static/lecture_assets/rf_importance_stability.png" alt="Grouped horizontal bar chart. Each row is one PE feature; the red bar (single tree) is the std of that feature's importance across 20 runs, the cyan bar (random forest) is the same std across 20 forests trained on the same samples. Every cyan bar is shorter than its red bar. The largest red bars are virtual_size_ratio (0.028) and file_entropy (0.023). Annotation: on average 2.8 times more stable in the forest.">
  <div class="vis-caption">Standard deviation of each importance across 20 runs. In every run the tree and the forest get the same fresh bootstrap sample. The shorter cyan bars are what a stable importance looks like in numbers.</div>
</div>

This is the ranking you get in the lab:

<div class="lecture-visual">
  <img src="/static/lecture_assets/rf_feature_importance_bars.png" alt="Horizontal bar chart of mean Gini importance across 20 random forest runs on the lab PE files. Cyan bars sorted from largest to smallest with orange error bars showing the std across runs: code_section_size 0.241, file_entropy 0.190, virtual_size_ratio 0.174, import_entropy 0.122, num_imports 0.115, has_packer_sig 0.106, num_sections 0.052.">
  <div class="vis-caption">Average over 20 forests, error bars = std. The same three features lead in all 20 runs, with <code>code_section_size</code> always first. The single forest of Task 1 gives nearly the same values (0.251, 0.201, 0.173 on top).</div>
</div>

> **Want to go deeper?** [Random forest (Wikipedia)](https://en.wikipedia.org/wiki/Random_forest)

---

## Concept: PE File Feature Interpretation

| Feature              | High value in malware           | Security reason                                             |
|:---------------------|:--------------------------------|:------------------------------------------------------------|
| `code_section_size`  | Lower: ~38,000 vs ~48,000 bytes | Packed or minimal code leaves a small code section          |
| `file_entropy`       | ~6.5 vs ~5.8 for benign         | Packed/encrypted malware has high entropy                   |
| `virtual_size_ratio` | ~2.2 vs ~1.7 for benign         | Malware unpacks itself in memory                            |
| `import_entropy`     | Lower: ~3.7 vs ~4.1             | Malware uses targeted API calls (e.g., CreateRemoteThread)  |
| `num_imports`        | Lower: ~58 vs ~76               | Malware minimises its import table to evade static analysis |
| `has_packer_sig`     | 58% vs 15% for benign           | Packers are used to evade AV detection                      |

The values are class averages in the lab data, wrong labels included.

`has_packer_sig` separates the classes well, yet it ranks sixth of seven. It is a yes/no feature, so a tree can use it only once along a path, while a number like `file_entropy` can be split again and again. Deep trees therefore push importance towards features with many distinct values. Read a low score as "used less by the trees", not as "useless".

---

## What Each Task Asks You to Do

### Task 1: Print Forest Feature Importances

Extract and print sorted feature importances from a trained random forest. Verify they sum to 1.0.

### Task 2: Stability: Single Tree vs Forest

Train 20 single trees and 20 random forests. For each, compute feature importance for every feature. Each run draws a fresh bootstrap sample, and the tree and the forest get the same one. Report std of importance across 20 runs for both. The mean forest std should be clearly smaller.

### Task 3: Top Features Bar Chart

Create a horizontal bar chart of sorted feature importances with error bars showing std across 20 forest runs.

### Task 4 (BONUS) — Feature Selection

Keep only the top 4 features. Retrain the forest. Compare accuracy to the full-feature model.

---

## Expected Outputs

```text
TASK 1 — Random forest feature importances
           feature  importance
 code_section_size    0.251036
      file_entropy    0.201403
virtual_size_ratio    0.172685
    import_entropy    0.121638
       num_imports    0.108656
    has_packer_sig    0.095689
      num_sections    0.048892

Sum: 1.000 checkmark

TASK 2 — Importance stability (20 runs each)
Feature                  Tree Std   Forest Std
file_entropy               0.0233       0.0068
...
virtual_size_ratio         0.0279       0.0045
...
Mean of all features       0.0137       0.0048

TASK 4 (BONUS) — Top-4 feature selection
Full model (7 features): 0.844
Top-4 model (4 features): 0.836
Accuracy drop: 0.007
```

On average the forest importances move about three times less than those of a single tree. The gain is largest for `virtual_size_ratio` and also large for `file_entropy`: the two carry similar information, so a single tree leans on one or the other by chance, while a forest uses both.

---

## Common Mistakes

| Mistake                                              | Consequence                              | Fix                                    |
|:-----------------------------------------------------|:-----------------------------------------|:---------------------------------------|
| Using single-tree importances for feature selection  | Unstable; may discard important features | Use random forest importances          |
| Changing only the seed in the stability test         | A single tree looks stable by mistake    | Draw a fresh bootstrap sample per run  |
| Reporting importances without error bars             | False confidence                         | Always show std or confidence interval |

---

## Where next

- **Do the lab:** [Lab 3: Feature Importance](handson.md)
- **Solution script:** [solution_feature_importance.py](solution_feature_importance.py)
- **Next exercise:** [Tune the Forest](../4_tune_the_forest/lecture.md)
- **Lesson index:** [Lesson 2.2: Random Forests](../README.md)
