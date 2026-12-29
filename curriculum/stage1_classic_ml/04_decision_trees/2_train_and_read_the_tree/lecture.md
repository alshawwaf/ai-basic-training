# Train and Read the Tree

> Back to [Lesson 1.4: Decision Trees](../README.md)

---

## What You Will Learn

- How to train a `DecisionTreeClassifier`
- How to visualise the tree with `plot_tree()` or export it as text
- How to read and interpret individual tree nodes
- How to extract and understand the rules the model learned

---

## Concept: DecisionTreeClassifier Parameters

> **Want to go deeper?** [Decision tree learning — Wikipedia](https://en.wikipedia.org/wiki/Decision_tree_learning)

```python
from sklearn.tree import DecisionTreeClassifier

model = DecisionTreeClassifier(
    max_depth=4,  # limits tree depth to prevent overfitting
    criterion='gini',  # use Gini impurity (alternative: 'entropy')
    random_state=42  # reproducible splits when there are ties
)
```

| Parameter           | What it controls                                                            |
|:--------------------|:----------------------------------------------------------------------------|
| `max_depth`         | Maximum number of levels in the tree; None = grow until all leaves are pure |
| `criterion`         | Splitting criterion: 'gini' (default) or 'entropy' (information gain)       |
| `min_samples_split` | Minimum samples a node must have to attempt a split                         |
| `min_samples_leaf`  | Minimum samples required in each leaf                                       |

---

## Concept: Visualising the Tree

`sklearn.tree.plot_tree()` renders the tree as a matplotlib figure:

```python
from sklearn.tree import plot_tree
import matplotlib.pyplot as plt

plt.figure(figsize=(20, 10))
plot_tree(model,
          feature_names=FEATURES,
          class_names=CLASS_NAMES,
          filled=True,  # colour nodes by majority class
          rounded=True,  # rounded boxes
          fontsize=10)
plt.show()
```

For text output (easier to read programmatically):

```python
from sklearn.tree import export_text
rules = export_text(model, feature_names=FEATURES)
print(rules)
```

---

## Concept: Reading a Tree Node

Each node in `plot_tree()` output shows:

```text
connection_rate <= 49.372        ← the split question
gini = 0.75                      ← impurity before the split
samples = 1600                   ← how many training samples reached this node
value = [388, 393, 412, 407]     ← count of each class [benign, port_scan, exfil, DoS]
class = exfil                    ← majority class at this node
```

This is the real root of the tree in the lab. The four classes are almost equally common here, so its majority class means little yet.

The **root node** is the first split — the single most informative feature/threshold. Nodes near the root usually matter more than nodes near the leaves, because more samples pass through them. It is not a rule: in the lab tree the `bytes_sent` split on level three removes far more impurity (25% of the total) than the second `unique_dest_ports` split on level two (1%).

**Reading the tree — node anatomy**

A single internal node displayed by `plot_tree()` carries five pieces of information:

| Line in the node | Example | Meaning |
|:--|:--|:--|
| **Split question** | `connection_rate <= 49.372` | the test the node applies to incoming samples |
| `gini` | `0.75` | impurity at this node *before* the split |
| `samples` | `1600` | how many training samples landed here |
| `value` | `[388, 393, 412, 407]` | class counts in the order `[benign, port_scan, exfil, DoS]` |
| `class` | `exfil` | majority class, what this node would predict if it were a leaf |

The split question routes samples to one of two children:

| Branch | Condition | Where the sample goes |
|:--|:--|:--|
| **Yes** | `feature ≤ threshold` | left child |
| **No** | `feature > threshold` | right child |

The **root node** is the first split — the single most informative feature/threshold the tree could find.

<div class="lecture-visual">
  <img src="/static/lecture_assets/dt_tree_depth4.png" alt="Decision tree visualisation produced by sklearn plot_tree at max_depth=4. The root node splits on connection_rate <= 49.372 with 1600 samples. Below it the tree splits on unique_dest_ports, bytes_sent, duration_seconds and connection_rate; the nodes are coloured by majority class (orange benign, green port_scan, blue exfil, magenta DoS)">
  <div class="vis-caption">Real <code>plot_tree(model)</code> of the lab tree with <code>max_depth=4</code>. The root split is <code>connection_rate ≤ 49.37</code>: almost all DoS traffic goes to the right, everything else to the left.</div>
</div>

---

## Concept: Interpreting Rules in a Security Context

A tree with only two levels on the lab data gives these rules with `export_text()`:

```text
|--- connection_rate <= 49.37
|   |--- unique_dest_ports <= 8.50
|   |   |--- class: 2
|   |--- unique_dest_ports >  8.50
|   |   |--- class: 1
|--- connection_rate >  49.37
|   |--- unique_dest_ports <= 10.00
|   |   |--- class: 3
|   |--- unique_dest_ports >  10.00
|   |   |--- class: 1
```

Class 1 is port_scan, 2 is exfil and 3 is DoS. This tells you: "If a source contacts many ports (9 or more, or 11 or more when its rate is very high), it is a port scan. If it contacts few ports and its connection rate is very high (above 49 per second), it is DoS." You can turn rules like these into firewall or IDS rules. Two levels are too few, though: benign traffic never gets a leaf of its own. The deeper tree in the lab adds `bytes_sent` to separate benign from exfil.

<div class="lecture-visual">
  <img src="/static/lecture_assets/dt_decision_regions.png" alt="2D decision regions plot. The background is divided into coloured rectangles by a tree trained on connection_rate and bytes_sent only (log axes), one colour per predicted class. The training points are overlaid as small coloured dots, and many of them lie in a rectangle of another colour">
  <div class="vis-caption">The decision regions of a tree that sees only two features. The boundaries are always axis-aligned rectangles — that is the only kind of region a decision tree can carve out. With two features the classes still mix, which is why the lab tree also uses the ports and the duration.</div>
</div>

---

## What Each Task Asks You to Do

### Task 1: Train the Classifier

Train a `DecisionTreeClassifier` with `max_depth=4` and `random_state=42` on the training data. Print the training and test accuracy.

### Task 2: Export the Tree as Text

Use `export_text()` to print the first 40 lines of the tree rules. Identify: what is the root node's split? What does it mean for network traffic?

### Task 3: Visualise the Tree

Use `plot_tree()` to generate a figure. Read and manually describe what happens at the root and at least one second-level node. Write your interpretation as a comment.

### Task 4 (BONUS) — Extract a Specific Decision Path

Pick one test sample and trace it through the tree manually using the exported text rules. Print the sample's features and which leaf node it ends up at.

---

## Expected Outputs

```text
TASK 1 — Train the decision tree
Training accuracy: 0.844
Test accuracy:     0.858

TASK 2 — Tree rules (first 40 lines)
|--- connection_rate <= 49.37
|   |--- unique_dest_ports <= 8.50
|   |   |--- bytes_sent <= 9834.48
|   |   |   |--- duration_seconds <= 64.76
|   |   |   |   |--- class: 0
|   |   |   |--- duration_seconds >  64.76
...
|--- connection_rate >  49.37
...
Root split: |--- connection_rate <= 49.37

TASK 3 — Tree visualisation
Tree visualisation created.
```

The root split means: a connection rate above 49 per second sends the sample to the side where almost everything is DoS (347 of 373 training rows). The lab shows the full printed tree.

---

## Common Mistakes

| Mistake                                               | Consequence                                          | Fix                                      |
|:------------------------------------------------------|:-----------------------------------------------------|:-----------------------------------------|
| Not setting `max_depth`                               | Tree becomes enormous and unreadable                 | Use `max_depth=4` for visualisation      |
| Using `plot_tree` without a figure size               | Tiny, unreadable figure                              | Set `figsize=(20, 10)`                   |
| Reading feature importance from node appearance alone | Misleading                                           | Use `.feature_importances_` (Exercise 3) |
| Confusing "class" in a node with "prediction"         | Node class is the majority class, not always correct | Only leaf nodes give final predictions   |

---

## Where next

- **Do the lab:** [Lab 2: Train and Read the Tree](handson.md)
- **Solution script:** [solution_train_and_read_the_tree.py](solution_train_and_read_the_tree.py)
- **Next exercise:** [Feature Importance](../3_feature_importance/lecture.md)
- **Lesson index:** [Lesson 1.4: Decision Trees](../README.md)
