# Random Forests

One deep decision tree remembers its training files, wrong verdicts included. A random forest trains many trees on different random samples and lets them vote. In this lesson you use one to separate malware from benign Windows programs (PE files).

## The data

All labs use the same 8,000 generated files, half malware and half benign. Each file has seven features, such as its entropy, its number of imports and a packer signature. The two classes overlap, and about 15% of the verdicts are wrong on purpose. So even a perfect detector would score only about 0.85.

## The four steps

| Step | What it answers | Read | Build | Compare |
|:--|:--|:--|:--|:--|
| From Tree to Forest | Why does one tree fail? | [Lecture](1_from_tree_to_forest/lecture.md) | [Lab 1](1_from_tree_to_forest/handson.md) | [Solution](1_from_tree_to_forest/solution_from_tree_to_forest.py) |
| Train a Random Forest | What makes the trees differ? | [Lecture](2_train_random_forest/lecture.md) | [Lab 2](2_train_random_forest/handson.md) | [Solution](2_train_random_forest/solution_train_random_forest.py) |
| Feature Importance | Which features decide? | [Lecture](3_feature_importance/lecture.md) | [Lab 3](3_feature_importance/handson.md) | [Solution](3_feature_importance/solution_feature_importance.py) |
| Tune the Forest | How many trees are enough? | [Lecture](4_tune_the_forest/lecture.md) | [Lab 4](4_tune_the_forest/handson.md) | [Solution](4_tune_the_forest/solution_tune_the_forest.py) |

## What the labs measure

| Model | Training accuracy | Test accuracy | OOB score |
|:--|--:|--:|--:|
| One tree, no depth limit | 1.000 | 0.729 | |
| Ten trees that vote | | 0.817 | |
| Random forest, 100 trees | 1.000 | 0.844 | 0.837 |

The OOB score tests each tree on the training files it never saw. The second step explains it.

## Run the labs and solutions

The labs share the file `pe_files.py`, which you write in the first lab. The solution of each lab stands on its own. Start it in the main folder of the project, the one that holds `curriculum`:

```bash
cd curriculum/stage2_intermediate/02_random_forests
python 1_from_tree_to_forest/solution_from_tree_to_forest.py
```
