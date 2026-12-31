# How Trees Make Decisions

A firewall log holds thousands of connections. Which ones are a port scan, a data theft or a flood? You could write limits by hand, as in a detection rule. A decision tree finds the limits itself: it learns a flowchart of yes or no questions from connections that somebody has already labelled.

## A tree is a list of questions

Each box in the flowchart asks about one feature, for example the number of destination ports. The answer sends the connection left or right to the next box. A box without a question is a **leaf**, and a leaf gives the verdict. Rounded to handy numbers, the main questions of the lab's tree are these:

| Question | If yes | If no |
|:--|:--|:--|
| More than 50 connections per second? | DoS | next question |
| More than 8 destination ports? | port scan | next question |
| More than 10,000 bytes sent? | data theft (exfil) | benign |

You could have written this table. The point is that nobody did. The model picked these features out of six, and it chose the limits. That is what "training" means for a tree: finding which questions to ask, in which order, and where to cut.

## How to measure a mixed group

To choose a question, the tree needs a score for how well it sorts the traffic. A group with only one kind of traffic is **pure**. **Gini impurity** says how far a group is from that:

```text
Gini = 1 - (share of class 1)² - (share of class 2)² - ...
```

If all connections are benign, Gini is 0. With 60 benign and 40 DoS connections it is 1 - 0.36 - 0.16 = 0.48. Two classes in equal shares give 0.5, and four classes in equal shares give 0.75. The picture shows three such groups.

<div class="lecture-visual"><img src="/static/lecture_assets/dt_gini_intuition.png" alt="Three bar charts of class counts. 100 benign connections have a Gini of 0, 60 benign and 40 DoS have 0.48, and 25 connections of each of four classes have 0.75."><div class="vis-caption">Three groups of 100 connections and their Gini. The more evenly the classes share a group, the higher the number; one class alone gives zero.</div></div>

Read it as a chance: pick two connections at random from the group, putting the first one back. Gini is the probability that they belong to different classes.

## How the best cut wins

A question splits one group into two. The tree computes Gini for both sides and takes the average, weighted by their size. The drop from before to after is the **gain** of the question.

Take the group with 60 benign and 40 DoS connections and ask "at most 50 connections per second?" The yes side receives 58 benign and 2 DoS, Gini 0.064. The no side receives 2 benign and 38 DoS, Gini 0.095. Weighted, that is 0.6 × 0.064 + 0.4 × 0.095 = 0.077. The gain is 0.480 - 0.077 = 0.403, a very good cut.

<div class="lecture-visual"><img src="/static/lecture_assets/dt_information_gain.png" alt="Three bar charts. The group before the cut holds 60 benign and 40 DoS connections. After it, one side holds 58 benign and 2 DoS, the other 2 benign and 38 DoS."><div class="vis-caption">The worked example as a picture: one mixed group becomes two nearly pure ones. The counts are invented for easy arithmetic, not taken from the lab data.</div></div>

The tree tries every feature and every possible limit, keeps the cut with the highest gain, and starts again on each side. It never looks ahead: it takes the best next question, not the best whole tree. Books often call the gain **information gain**. Strictly, that name belongs to a related measure, entropy, but the idea is the same.

## What the lab data looks like

The lab generates 2,000 connections of four kinds, about 500 each. Every connection comes with six features:

| Feature | What it holds | Highest for |
|:--|:--|:--|
| `connection_rate` | connections per second from this source | DoS |
| `unique_dest_ports` | different destination ports it contacted | port scan |
| `bytes_sent` | bytes sent | data theft |
| `bytes_received` | bytes received | benign |
| `duration_seconds` | how long the connection lasted | data theft |
| `failed_connections` | attempts without an answer (SYN, no SYN-ACK) | port scan |

These are averages, and the classes overlap. Drawn over two of the features, each kind forms a cloud of its own:

<div class="lecture-visual"><img src="/static/lecture_assets/dt_class_scatter.png" alt="Scatter plot of 2,000 connections, connections per second to the right and bytes sent upwards. The four classes form four clouds that overlap at their edges."><div class="vis-caption">All 2,000 lab connections, both axes on a log scale. The clouds touch and mix, and single points sit in the wrong cloud because some labels are random.</div></div>

The overlap is on purpose, and about 8% of the rows get a random label. Real alert data has such mistakes too. So no tree reaches 100% here: the good ones in this lesson classify 85 to 88% of new connections correctly.

> **Security angle:** A port scan (MITRE ATT&CK T1046) shows up as one source that touches many ports and collects many failed connections. A hand-written rule needs a number for "many". The tree reads it from your labelled traffic, so the limit fits this network. If the labels are wrong or old, the limit is wrong too: ask who labelled the data, and when.

<!-- -->

> **Takeaway:** A decision tree writes its own if-then rules. At every step it asks the one question that leaves the two groups as unmixed as possible.
