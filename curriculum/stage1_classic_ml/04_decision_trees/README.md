# Decision Trees

Why was this connection flagged? A decision tree can answer that in one sentence, because it is a flowchart of yes or no questions. In this lesson you train one that separates benign traffic, port scans, data theft and floods. Then you read its rules and stop it from memorising.

## What you build

You work with 2,000 generated connections and six features, such as connections per second and bytes sent. The four kinds of traffic overlap, and about 8% of the rows get a random label. No tree can be perfect here, as on real traffic.

A tree with four levels of questions gets 85.8% of the test connections right. Three of the six features do almost all of the work. At depth 6 the tree reaches its best score, 87.8%. At depth 15 it is nearly perfect on the training data and falls to 81.3% on new traffic.

## The four steps

| Step | You learn | Read | Build | Compare |
|:--|:--|:--|:--|:--|
| How Trees Make Decisions | How a tree chooses its questions | [Lecture](1_how_trees_make_decisions/lecture.md) | [Lab](1_how_trees_make_decisions/handson.md) | [Solution](1_how_trees_make_decisions/solution_how_trees_make_decisions.py) |
| Train and Read the Tree | How to read a trained tree and its rules | [Lecture](2_train_and_read_the_tree/lecture.md) | [Lab](2_train_and_read_the_tree/handson.md) | [Solution](2_train_and_read_the_tree/solution_train_and_read_the_tree.py) |
| Feature Importance | Which features the tree relies on | [Lecture](3_feature_importance/lecture.md) | [Lab](3_feature_importance/handson.md) | [Solution](3_feature_importance/solution_feature_importance.py) |
| Depth and Overfitting | When a tree starts to memorise | [Lecture](4_depth_and_overfitting/lecture.md) | [Lab](4_depth_and_overfitting/handson.md) | [Solution](4_depth_and_overfitting/solution_depth_and_overfitting.py) |

## Run a solution

Start the script in the main folder of the project, the one that holds `curriculum`:

```bash
cd curriculum/stage1_classic_ml/04_decision_trees
python 1_how_trees_make_decisions/solution_how_trees_make_decisions.py
```
