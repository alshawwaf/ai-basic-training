# Decision Trees

A decision tree learns a flowchart of yes/no questions from labelled traffic, so an analyst can read exactly why a connection was flagged. You build one that separates benign traffic, port scans, exfiltration and DoS, then stop it from memorising the training data.

---

## Concept: Learning Rules from Data

A decision tree works exactly like a flowchart of yes/no questions. The drawing shows the main ones of the tree that the workshop trains in exercise 2:

```mermaid
flowchart TD
    A{"connection_rate > 50 per second?"} -- YES --> D["DoS"]
    A -- NO --> B{"unique_dest_ports > 8?"}
    B -- YES --> P["port_scan"]
    B -- NO --> C{"bytes_sent > 10,000?"}
    C -- YES --> E["exfil"]
    C -- NO --> G["benign"]

    style D fill:#d9534f,color:#fff
    style P fill:#d9534f,color:#fff
    style E fill:#d9534f,color:#fff
    style G fill:#5cb85c,color:#fff
```

1. Does this source open more than about 50 connections per second? Then it is a **DoS**.
2. If not, does it touch more than 8 ports? Then it is a **port scan**.
3. If not, does it send more than about 10,000 bytes? Then it is **data exfiltration**. Otherwise the traffic is **benign**.

The model learns *which questions to ask* and *at what thresholds* by finding the splits that best separate your classes in the training data.

---

## Real-Life Example: Network Traffic Classifier

Features from a network connection log:

- `connection_rate`: connections per second from this source
- `bytes_sent`: total bytes sent
- `bytes_received`: total bytes received
- `unique_dest_ports`: how many different ports were contacted
- `duration_seconds`: how long the connection lasted
- `failed_connections`: how many connections failed

A port scan looks like: many unique ports, short duration, many failed connections.
A data exfil looks like: long connection, large bytes_sent, few unique ports.

---

## Why Decision Trees Matter in Security

1. **Interpretable** — you can explain exactly why a connection was flagged
2. **No scaling needed** — unlike logistic regression, raw values work fine
3. **Handles non-linear patterns** — can capture complex threshold combinations
4. **Basis for Random Forests** — Stage 2 builds on this

---

## Key Concepts

### How splits are chosen

At each node, the tree tries every possible split on every feature and picks the one that best separates the classes. It measures separation with **Gini impurity** or **entropy**.

### Overfitting

An unconstrained tree will memorise the training data perfectly — but fail on new data. You control this with:

- `max_depth` — limits how deep the tree grows
- `min_samples_split` — minimum samples needed to split a node

### Feature Importance

```python
model.feature_importances_
```

Tells you which features the tree relied on most. Great for understanding *why* your model works.

---

## Key sklearn API

Say you have extracted connection features (`duration_seconds`, `bytes_sent`, `unique_dest_ports`, etc.) from 10,000 network log entries, labelled either "Benign" or "Attack". Here's how you train the tree and visualise the rules it learned:

```python
from sklearn.tree import DecisionTreeClassifier, plot_tree

model = DecisionTreeClassifier(max_depth=4, random_state=42)
model.fit(X_train, y_train)

# Visualise the actual rules the model learned
plot_tree(model, feature_names=feature_names, class_names=['Benign', 'Attack'],
          filled=True, fontsize=8)
```

---

## What to Notice When You Run It

1. The visualised tree — read the actual rules the model learned
2. Feature importances — which network features are most informative?
3. Accuracy: 0.858 on the test set at depth 4. A logistic regression trained on the same rows reaches 0.885, so you choose the tree here for its readable rules, not for its score. The 0.895 of Lesson 1.3 comes from other data, so it does not compare with these two
4. Try increasing `max_depth` and see what happens to accuracy on train vs test. In exercise 4 test accuracy peaks at 0.877 at depth 6 and falls to 0.812 at depth 15, while training accuracy climbs to 0.983

---

## Workshop: Network Traffic Classifier with Decision Trees

In this workshop you will build a decision tree classifier that identifies four types of network traffic: benign, port_scan, exfiltration, and DoS. You will learn how decision trees split data, how to read the rules the model learned, how to identify the most informative network features, and how to tune tree depth to avoid overfitting. The four traffic types overlap and about 8% of the rows get a random label, so no tree can be perfect here, just as on real traffic.

Read each lecture, do its lab, then compare your script with the solution.

| # | Exercise | What it covers | Read | Do | Check |
|:--|:--|:--|:--|:--|:--|
| 1 | **How Trees Make Decisions** | The if/else concept, Gini impurity, information gain | [Lecture](1_how_trees_make_decisions/lecture.md) | [Lab](1_how_trees_make_decisions/handson.md) | [Solution](1_how_trees_make_decisions/solution_how_trees_make_decisions.py) |
| 2 | **Train and Read the Tree** | DecisionTreeClassifier, plot_tree(), interpret rules | [Lecture](2_train_and_read_the_tree/lecture.md) | [Lab](2_train_and_read_the_tree/handson.md) | [Solution](2_train_and_read_the_tree/solution_train_and_read_the_tree.py) |
| 3 | **Feature Importance** | .feature_importances_, which network features matter most | [Lecture](3_feature_importance/lecture.md) | [Lab](3_feature_importance/handson.md) | [Solution](3_feature_importance/solution_feature_importance.py) |
| 4 | **Depth and Overfitting** | max_depth sweep, train vs test accuracy, sweet spot | [Lecture](4_depth_and_overfitting/lecture.md) | [Lab](4_depth_and_overfitting/handson.md) | [Solution](4_depth_and_overfitting/solution_depth_and_overfitting.py) |

### Run a solution

Start the script in the main folder of the project, the one that holds `curriculum`:

```bash
python curriculum/stage1_classic_ml/04_decision_trees/1_how_trees_make_decisions/solution_how_trees_make_decisions.py
```

---

## Where next

- **Next lesson:** [Lesson 1.5: Model Evaluation](../05_model_evaluation/README.md)
- **Stage index:** [Stage 1: Classic ML](../README.md)
