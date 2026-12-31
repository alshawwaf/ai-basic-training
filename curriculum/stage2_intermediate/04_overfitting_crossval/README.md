# Cross-Validation & Overfitting

The deep tree in the lab is right on 100% of its own training data and wrong on about one in five new connections. This lesson shows how to notice that early, how to measure a model fairly, and how to choose a setting you can defend.

## What you build

You work with 2,000 synthetic connections, half benign and half attack. The two kinds overlap, and about 10% of the labels are wrong, as in real alert data. A decision tree learns from them at many depths. After four steps you know why depth 3 or 4 is a better choice than depth 20, and you have the charts to prove it.

| Step | What it covers | Files |
|:--|:--|:--|
| Train, Validation, Test | Why choosing a setting needs a third set | [Lecture](1_overfitting_demo/lecture.md), [lab](1_overfitting_demo/handson.md), [solution](1_overfitting_demo/solution_overfitting_demo.py) |
| Bias and Variance | Too simple or too complex, and how to tell | [Lecture](2_bias_variance/lecture.md), [lab](2_bias_variance/handson.md), [solution](2_bias_variance/solution_bias_variance.py) |
| K-Fold Cross-Validation | Five exams instead of one | [Lecture](3_kfold_crossval/lecture.md), [lab](3_kfold_crossval/handson.md), [solution](3_kfold_crossval/solution_kfold_crossval.py) |
| Validation Curve | Sweep one setting and choose a value | [Lecture](4_validation_curve/lecture.md), [lab](4_validation_curve/handson.md), [solution](4_validation_curve/solution_validation_curve.py) |

## Run a solution

Run the scripts from the main folder of the project, the one that holds `curriculum`:

```bash
cd curriculum/stage2_intermediate/04_overfitting_crossval
python 1_overfitting_demo/solution_overfitting_demo.py
```

Each script opens its charts in a window and saves them as PNG files in the folder you run it from. Close a chart window to let the script continue.

## What limits overfitting

Depth is one of several settings that keep a model simple. This is called regularisation.

| Model | Setting | Effect |
|:--|:--|:--|
| Decision tree, random forest | `max_depth` | Fewer questions in a row |
| Decision tree, random forest | `min_samples_leaf` | No leaf for a handful of rows |
| Logistic regression | `C` | A smaller value keeps the weights smaller |

The lesson before this one is [k-Means Clustering](../03_clustering_anomaly/README.md). The [stage project](../project/intrusion_detector.py) uses all of stage 2 in one intrusion detector. After that, [Neural Networks](../../stage3_neural_networks/README.md) begin, where the same gap between training and validation returns.
