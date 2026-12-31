# Train and Read the Tree

An alert says "port scan". The analyst asks why. Many models can only answer with a score; a decision tree answers with a sentence. Training takes two lines of code. The skill worth learning here is reading the result, box by box.

## Two lines train the model

Look at the three settings. Everything else follows from the data:

```python
model = DecisionTreeClassifier(
    max_depth=4,       # at most four questions in a row
    criterion="gini",  # how a cut is scored; this is the default
    random_state=42,   # the same tree on every run
)
model.fit(X_train, y_train)
```

`max_depth=4` keeps the tree small enough to read. The last step of this lesson, Depth and Overfitting, shows that it also protects against memorising. The features need no scaling, unlike in the lesson Logistic Regression: a tree only asks whether a value is above a limit, so units do not matter.

In the lab this tree gets 84.4% of the training connections and 85.8% of the test connections right. A logistic regression on the same rows reaches 88.5%. You choose the tree here for its readable rules, not for its score.

## What one box tells you

`plot_tree(model)` draws the tree. Every box holds the same lines. This is the first box, the **root**, of the lab's tree:

| Line in the box | Meaning |
|:--|:--|
| `connection_rate <= 49.372` | the question; yes goes left, no goes right |
| `gini = 0.75` | how mixed the group is before the cut |
| `samples = 1600` | training connections that arrived here |
| `value = [388, 393, 412, 407]` | their classes: benign, port_scan, exfil, DoS |
| `class = exfil` | the most common class |

The last line misleads beginners. All four classes are almost equally common at the root, so "exfil" says next to nothing. Only the class of a **leaf** is a verdict.

<div class="lecture-visual"><img src="/static/lecture_assets/dt_tree_depth4.png" alt="The lab tree with four levels of questions. The root asks whether connection_rate is at most 49.37. Below it follow questions about ports, bytes and duration, and twelve leaves."><div class="vis-caption">The lab tree, redrawn with less text. Each box shows its question and its number of rows; the coloured leaves show their class instead. Follow one connection down: the groups get smaller and purer.</div></div>

Follow the no side of the root: 373 of the 1,600 connections go there, and 347 of them are DoS. One question has isolated most of the floods.

## From boxes to rules

`export_text(model)` prints the same tree as text, which is easier to search and to copy. Each path from the root to a leaf is one rule. Here is a path from the lab, written as a sentence:

> If a source opens at most 49 connections per second, touches 10 or more destination ports, and the connection lasts at most 38 seconds, it is a port scan.

Of the 305 training connections in that leaf, 287 are port scans. That is 94%, and the model reports this share as its probability. A leaf with few connections deserves less trust: one leaf of this tree rests on a single row.

A tree can only cut one feature at a time. On a map of two features, every border is therefore a straight horizontal or vertical line:

<div class="lecture-visual"><img src="/static/lecture_assets/dt_decision_regions.png" alt="Map of connection_rate and bytes_sent, divided into coloured rectangles by a tree, with the training connections as points on top."><div class="vis-caption">The fields of a tree that sees only two features. With two features the classes still mix, which is why the lab tree also uses ports and duration.</div></div>

## What a readable rule does not promise

A rule you can read is not automatically a rule that is right. This one describes the training data, with its overlaps and its wrong labels. Limits such as 49.37 look exact, but another sample of the same traffic would move them a little. Test a rule on recent traffic of the customer before it blocks anything.

> **Security angle:** What the analyst can read, an attacker can work around. The tree calls a transfer data theft mainly when it sends more than 9,834 bytes. Someone who splits the loot into short transfers of 8,000 bytes lands in the benign leaf. ATT&CK lists this as T1030, Data Transfer Size Limits. So use the path to explain an alert and to draft a rule, and keep the exact limits private.

<!-- -->

> **Takeaway:** A decision tree can show its reasoning for every verdict, line by line. That makes it easy to check, easy to explain, and just as easy to dodge once the limits are known.
