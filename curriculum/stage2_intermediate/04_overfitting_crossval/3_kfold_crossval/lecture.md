# K-Fold Cross-Validation

You split the data, train a tree, and the test says 0.858. Shuffle the rows again and the same tree may score 0.823 or 0.893. Which number do you tell the customer? None of them alone. Let the model sit several exams and report the average together with the spread.

## Why one split can mislead

A single split picks one random fifth of the rows as the exam. Sometimes this fifth holds mostly clear cases, sometimes many borderline ones. The score moves with it, although you changed nothing about the tree.

We measured this with the data of the lab: 40 shuffles, the same tree of depth 5 each time. The scores of a single split ran from 0.823 to 0.893, seven points apart. The averages of five folds ran only from 0.839 to 0.861. If you compare two models that differ by one point, a single split can easily name the wrong winner.

## How the folds rotate

**K-fold cross-validation** cuts the rows into K equal parts, the folds. Then it trains and scores K times. In each round one fold is the exam and the others are the training data. In the picture, follow the marked cell from row to row.

<div class="lecture-visual">
  <img src="/static/lecture_assets/cv_kfold_diagram.png" alt="Five rows of five cells. In each row one cell is marked TEST and four are marked train. The marked cell moves one place to the right in every row">
  <div class="vis-caption">Five rounds, five models, five scores. The cells marked TEST are the exam of one round, not the sealed test set.</div>
</div>

After five rounds every row has been judged exactly once, always by a model that had not seen it. scikit-learn does all of it in one call:

```python
scores = cross_val_score(
    DecisionTreeClassifier(max_depth=5, random_state=42),
    X_train_all, y_train_all, cv=5, scoring='accuracy')
print(f"{scores.mean():.3f} ± {scores.std():.3f}")   # 0.837 ± 0.015
```

The five models are thrown away afterwards. They were only there to measure. For production you train one final model on all of the training data.

## How to read the result

The second number, the standard deviation, says how far the single scores lie from their mean. The picture compares three ways to measure the same tree.

<div class="lecture-visual">
  <img src="/static/lecture_assets/cv_single_vs_kfold.png" alt="Three bars for the same tree of depth 5: a single split with 0.858, five folds with 0.837 plus or minus 0.015, ten folds with 0.841 plus or minus 0.017. Dots show the score of each fold">
  <div class="vis-caption">The single split landed at 0.858, above all five fold scores. On its own, it would not have told you that it was lucky.</div>
</div>

Read `0.837 ± 0.015` as: about 84% on data like this, and a single exam easily moves by one or two points. If one fold falls far below the others, do not average it away. Look at its rows. They may hold an attack type or a customer site that the model does not understand.

## Five folds or ten?

| | Five folds | Ten folds |
|:--|:--|:--|
| Each model learns from | 80% of the rows | 90% of the rows |
| Rows in one exam (lab) | 320 | 160 |
| Result in the lab | 0.837 ± 0.015 | 0.841 ± 0.017 |
| Models to train | 5 | 10 |

The two means agree. The larger spread of ten folds is not a worse result: a smaller exam gives a noisier score, but there are twice as many to average. Start with five. Use ten when data is scarce and training is cheap.

> **Warning:** Cross-validation replaces the validation set, not the test set. If you use it to choose a setting, keep the test rows out of it.

<!-- -->

> **Security angle:** Plain folds can cheat in security data. If one attack campaign produced 300 similar connections, some land in training and some in the exam, and the model recognises old friends. `GroupKFold` keeps everything from one campaign or host in the same fold. With rare attacks, use stratified folds, which give each fold its share; for classifiers, `cv=5` already does. And for logs over time, `TimeSeriesSplit` always trains on the past and tests on what follows.

<!-- -->

> **Takeaway:** One score is an anecdote. Five scores with their spread are evidence. Ask for the plus-minus whenever somebody quotes an accuracy.
