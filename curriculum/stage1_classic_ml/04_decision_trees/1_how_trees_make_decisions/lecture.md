# How Trees Make Decisions

> Back to [Lesson 1.4: Decision Trees](../README.md)

---

## What You Will Learn

- How a decision tree builds if/else rules from data
- What Gini impurity measures and how it drives splits
- What information gain is and how the tree uses it to choose the best feature to split on
- How to manually apply tree rules to classify a network connection

---

## Concept: The If/Else Tree

> **Want to go deeper?** [Decision tree learning — Wikipedia](https://en.wikipedia.org/wiki/Decision_tree_learning)

A decision tree is a flowchart of yes/no questions. Each internal node asks a question about one feature; each branch is an answer; each leaf is a prediction.

Example for network traffic — read each row as a path of yes/no answers from the root question down to a final prediction:

| `connection_rate > 50`? | `unique_dest_ports > 8`? | `bytes_sent > 10000`? | Prediction    |
|:-----------------------:|:------------------------:|:---------------------:|:--------------|
|           yes           |            —             |           —           | **DoS**       |
|           no            |           yes            |           —           | **port_scan** |
|           no            |            no            |          yes          | **exfil**     |
|           no            |            no            |          no           | **benign**    |

Each row corresponds to one root-to-leaf path in the tree. A real tree may have many more questions, but the structure is the same: each internal node splits the data on one feature, each leaf is a final prediction.

The model learns *which* questions to ask and *which* threshold to use by finding splits that best separate the classes.

---

## Concept: Gini Impurity

Gini impurity measures how "mixed" a node's class distribution is:

```text
Gini = 1 - Σ p²_i
```

Where `p_i` is the proportion of samples belonging to class i.

| Scenario               | Gini | Interpretation           |
|:-----------------------|-----:|:-------------------------|
| All samples are benign |  0.0 | Pure node — perfect      |
| 50% benign, 50% attack |  0.5 | The most for two classes |
| 25% each of 4 classes  | 0.75 | The most for four classes |

The tree always chooses the split that **minimises the weighted average Gini** of the resulting child nodes.

<div class="lecture-visual">
  <img src="/static/lecture_assets/dt_gini_intuition.png" alt="Three side-by-side bar charts showing class composition for different node states. Left: 100 benign only, Gini = 0.000. Middle: 60 benign and 40 DoS, Gini = 0.480. Right: 25 of each of four classes, Gini = 0.750">
  <div class="vis-caption">Three nodes side by side. Each chart shows the class composition; the title prints the Gini value. A pure node has impurity 0; a perfectly mixed 4-class node hits the maximum at 0.75.</div>
</div>

---

## Concept: Information Gain

Information gain measures the improvement in purity from a split:

```text
Gain = Gini(parent) - [weighted average of Gini(left child), Gini(right child)]
```

A high information gain means the split dramatically reduces uncertainty. The tree evaluates every possible feature and every possible threshold, then picks the (feature, threshold) pair with the highest gain.

**Information gain from splitting on `connection_rate <= 50`**

| Node                      | Samples  | Composition       | Gini      | Notes                 |
|:--------------------------|:---------|:------------------|:----------|:----------------------|
| **Parent**                | 100      | 60 benign, 40 DoS | **0.480** | mixed — high impurity |
| Left child (`rate ≤ 50`)  | 60 (60%) | 58 benign, 2 DoS  | 0.064     | almost pure benign    |
| Right child (`rate > 50`) | 40 (40%) | 2 benign, 38 DoS  | 0.095     | almost pure DoS       |

The weighted child impurity is `0.6 × 0.064 + 0.4 × 0.095 = 0.077`, so the **information gain** is `0.480 − 0.077 = 0.403`. Impurity drops from 0.480 to 0.077, which makes this a very good split.

<div class="lecture-visual">
  <img src="/static/lecture_assets/dt_information_gain.png" alt="Three bar charts showing the information gain split. Parent: 60 benign and 40 DoS, Gini=0.480. Left child (rate ≤ 50): 58 benign and 2 DoS, Gini=0.064. Right child (rate > 50): 2 benign and 38 DoS, Gini=0.095. Title: gain = 0.480 - 0.077 = 0.403">
  <div class="vis-caption">The worked example as a picture. Splitting the parent on <code>connection_rate ≤ 50</code> drops the weighted child Gini from 0.480 to 0.077 — an information gain of 0.403.</div>
</div>

**Security intuition:** The feature `connection_rate` splits benign (low rate) from DoS (very high rate) cleanly → high Gini gain. A feature such as the source port (not in this dataset) is spread evenly over all classes → low gain.

---

## Concept: The Network Traffic Dataset

The dataset simulates 4 traffic classes with 6 features:

| Feature | Description |
|:--|:--|
| `connection_rate` | Connections per second from this source |
| `bytes_sent` | Total bytes sent per connection |
| `bytes_received` | Total bytes received |
| `unique_dest_ports` | Number of distinct destination ports contacted |
| `duration_seconds` | How long the connection lasted |
| `failed_connections` | Number of failed (SYN without SYN-ACK) connections |

| Label | Traffic type | Signature |
|:--|:--|:--|
| **0** | benign | Low rate, normal ports, balanced bytes |
| **1** | port_scan | High unique_dest_ports, low bytes, many failures |
| **2** | exfil | High bytes_sent, low ports, long duration |
| **3** | DoS | Very high connection_rate, low bytes, short duration |

These are averages. The classes overlap, and about 8% of the rows get a random label to act as labelling mistakes. That is why the trees in the next exercises reach about 85 to 88% test accuracy, not 100%.

<div class="lecture-visual">
  <img src="/static/lecture_assets/dt_class_scatter.png" alt="Scatter plot of all 2000 connections on log-log axes, connection_rate on the x-axis and bytes_sent on the y-axis, coloured by class. Red DoS points sit on the right, green exfil at the top left, violet port_scan lower in the middle and cyan benign between them. The clouds overlap, and single points of every colour lie inside the other clouds">
  <div class="vis-caption">Real <code>plt.scatter</code> on the lab dataset, coloured by class. Each class has its own area, but the areas overlap, and the random labels put a few points of every colour in the wrong cloud. A tree cuts this space with simple axis-aligned splits.</div>
</div>

---

## What Each Task Asks You to Do

### Task 1: Compute Gini Impurity Manually

Given a node with 40 benign, 30 port_scan, 20 exfil, 10 DoS samples, compute the Gini impurity by hand (using numpy). Then compute it for a "pure" node with 100% benign. Print both.

### Task 2: Compute Information Gain for a Split

A parent node has 60 benign and 40 DoS. A split on `connection_rate > 50` produces:

- Left child (rate ≤ 50): 58 benign, 2 DoS
- Right child (rate > 50): 2 benign, 38 DoS

Compute the information gain of this split manually.

### Task 3: Generate the Dataset and Inspect It

Create the 4-class network traffic dataset. Print shape, class distribution, and mean feature values by class. Identify which features show the biggest difference between classes.

### Task 4 (BONUS) — Classify Manually

Using the round-number rules in step 7 of the lab, classify these three connections manually (work it out on paper first, then let the code check you):

- A: connection_rate=80, unique_dest_ports=25, bytes_sent=1000
- B: connection_rate=20, unique_dest_ports=3, bytes_sent=200
- C: connection_rate=60, unique_dest_ports=5, bytes_sent=150000

---

## Expected Outputs

```text
TASK 1 — Gini impurity calculations
Mixed node: Gini = 0.700
Pure node:  Gini = 0.000

TASK 2 — Information gain for a split
Parent Gini:         0.480
Left child Gini:     0.064  (weight=0.60)
Right child Gini:    0.095  (weight=0.40)
Weighted child Gini: 0.077
Information Gain:    0.403

TASK 3 — Dataset inspection
Shape: (2000, 7)
  benign    : 485 (24.2%)
  port_scan : 491 (24.6%)
  exfil     : 515 (25.8%)
  DoS       : 509 (25.4%)

Feature means by class:
       connection_rate  bytes_sent  bytes_received  unique_dest_ports  duration_seconds  failed_connections
label                                                                                                      
0                 17.0      5115.1          8133.5                4.0              29.3                 1.1
1                 25.8      2565.7          4864.8               13.7              12.6                 4.0
2                 13.0     14145.6          4972.7                3.4              57.7                 0.9
3                 85.2      1868.3          3401.7                3.4               8.2                 3.1

TASK 4 (BONUS) — Manual rule-based classification
Connection A (rate=80, ports=25, bytes=1000): port_scan
Connection B (rate=20, ports=3, bytes=200): benign
Connection C (rate=60, ports=5, bytes=150000): exfil
```

---

## Common Mistakes

| Mistake                                                   | Consequence                               | Fix                                      |
|:----------------------------------------------------------|:------------------------------------------|:-----------------------------------------|
| Computing Gini as Σ p² instead of 1 - Σ p²                | Wrong value                               | Remember Gini = 1 - Σ p²                 |
| Forgetting to weight child Ginis by sample count          | Wrong information gain                    | Weight by n_child / n_parent             |
| Using information gain = parent - children (not weighted) | Incorrect                                 | Use weighted average of child impurities |
| Labelling target as string instead of int                 | Some sklearn functions require int labels | Use integer class codes                  |

---

## Where next

- **Do the lab:** [Lab 1: How Trees Make Decisions](handson.md)
- **Solution script:** [solution_how_trees_make_decisions.py](solution_how_trees_make_decisions.py)
- **Next exercise:** [Train and Read the Tree](../2_train_and_read_the_tree/lecture.md)
- **Lesson index:** [Lesson 1.4: Decision Trees](../README.md)
