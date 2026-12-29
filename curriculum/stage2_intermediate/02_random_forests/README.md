# Random Forests

One deep decision tree memorises its training data. A random forest trains many trees on different random samples and lets them vote, which gives steadier results. You use one to separate malware from benign PE files.

---

## Concept: Wisdom of the Crowd

A single decision tree is like asking one analyst to classify a file. A **Random Forest** is like asking 100 analysts and taking a vote.

Each tree in the forest:

1. Is trained on a **random subset** of the training data (bootstrap sampling)
2. At each split, only considers a **random subset** of features

The final prediction is the majority vote (classification) or average (regression):

```mermaid
flowchart TD
    Data["Training Data"] --> T1["Tree 1\n(random subset)"]
    Data --> T2["Tree 2\n(random subset)"]
    Data --> T3["Tree 3\n(random subset)"]
    Data --> TN["Tree N\n(random subset)"]

    T1 --> V1["malware"]
    T2 --> V2["benign"]
    T3 --> V3["malware"]
    TN --> VN["malware"]

    V1 --> Vote["Majority Vote\n3 malware, 1 benign"]
    V2 --> Vote
    V3 --> Vote
    VN --> Vote

    Vote --> Result["MALWARE"]
    style Result fill:#d9534f,color:#fff
    style Vote fill:#f0ad4e,color:#000
```

---

## Why This Is Better Than One Tree

| Problem with one tree           | How Random Forest fixes it                                   |
|:--------------------------------|:-------------------------------------------------------------|
| Overfits training data          | Each tree sees different data → ensemble averages out errors |
| Sensitive to small data changes | Random sampling creates diversity                            |
| One bad split ruins everything  | Bad splits in one tree don't affect others                   |

Random Forest is one of the most reliable, out-of-the-box ML algorithms. It's the first thing many practitioners reach for on tabular data.

---

## Real-Life Example: Malware Classifier

Features extracted from a PE (Portable Executable) file:

- File entropy (high entropy = packed/encrypted)
- Import table features (which DLLs it uses)
- Section characteristics (executable sections, number of sections)
- File size, header properties

A Random Forest can catch patterns across many feature combinations that a single decision tree would miss.

---

## Key Concepts

### Out-of-Bag (OOB) Error

Each tree is trained on ~63% of the data. The remaining 37% can be used as a free validation set — no need for a separate test split during training.

```python
model = RandomForestClassifier(oob_score=True)
model.fit(X_train, y_train)
print(model.oob_score_)  # free accuracy estimate
```

### Feature Importance

More reliable than a single tree — averaged over all trees, so less sensitive to noise.

### n_estimators

More trees = better (up to a point), but slower. 100-300 is usually sufficient. In the lab, accuracy comes within 0.5% of its best at 50 trees.

---

## Key sklearn API

Say you have extracted PE file features for 20,000 files — half malware, half benign — and stored them in a DataFrame. Each row is one file; the columns are things like `file_entropy`, `num_sections`, `has_network_imports`. Here's how you train the forest:

```python
from sklearn.ensemble import RandomForestClassifier

model = RandomForestClassifier(
    n_estimators=200,
    max_depth=None,  # let trees grow fully
    oob_score=True,
    n_jobs=-1,  # use all CPU cores
    random_state=42
)
model.fit(X_train, y_train)
```

---

## What to Notice When You Run It

1. Compare the forest with the single unlimited tree in lab 2: test accuracy 0.844 against 0.729
2. The OOB score — this is a free generalisation estimate
3. Feature importances — which PE file properties are most suspicious?
4. The learning curve — how does performance change as you add more trees?

---

## Workshop: Malware vs Benign PE File Classifier with Random Forests

You will build a random forest classifier that distinguishes malware from benign PE (Portable Executable) files using static analysis features — file entropy, section count, imported functions, etc. You will see why a single decision tree overfits, how bagging solves this, and how to tune the forest size and feature selection.

Read each lecture, do its lab, then compare your script with the solution.

| # | Exercise | What it covers | Read | Do | Check |
|:--|:--|:--|:--|:--|:--|
| 1 | **From Tree to Forest** | Single tree overfitting demo, bagging concept | [Lecture](1_from_tree_to_forest/lecture.md) | [Lab](1_from_tree_to_forest/handson.md) | [Solution](1_from_tree_to_forest/solution_from_tree_to_forest.py) |
| 2 | **Train a Random Forest** | RandomForestClassifier, oob_score, tree vs forest accuracy | [Lecture](2_train_random_forest/lecture.md) | [Lab](2_train_random_forest/handson.md) | [Solution](2_train_random_forest/solution_train_random_forest.py) |
| 3 | **Feature Importance** | Stable importances, single tree vs forest stability | [Lecture](3_feature_importance/lecture.md) | [Lab](3_feature_importance/handson.md) | [Solution](3_feature_importance/solution_feature_importance.py) |
| 4 | **Tune the Forest** | n_estimators sweep, max_features, learning curve | [Lecture](4_tune_the_forest/lecture.md) | [Lab](4_tune_the_forest/handson.md) | [Solution](4_tune_the_forest/solution_tune_the_forest.py) |

### Run a solution

Start it in the main folder of the project, the one that holds `curriculum`:

```bash
python curriculum/stage2_intermediate/02_random_forests/1_from_tree_to_forest/solution_from_tree_to_forest.py
```

---

## Where next

- **Next lesson:** [Lesson 2.3: k-Means Clustering (Unsupervised Learning)](../03_clustering_anomaly/README.md)
- **Stage index:** [Stage 2: Intermediate ML](../README.md)
