# Architecture Search

How large should the network be? No formula answers that. You try several sizes, score each one on rows it has not trained on, and compare. The lab does this for nine networks, and the most useful result is how little separates the best ones.

## Nine networks, one loop

The size of a network has two directions. Width is the number of units in a layer, depth is the number of hidden layers. The lab takes three widths and three depths and trains every combination. This is a grid search:

```python
for depth in [1, 2, 3]:
    for units in [32, 64, 128]:
        model = build_model(units, depth)
        model.fit(X_train, y_train, epochs=30, batch_size=64, verbose=0)
```

Everything else stays fixed: data, seed, learning rate, epochs. The heat map shows the validation accuracy of all nine, with the number of parameters each one has to learn.

<div class="lecture-visual">
  <img src="/static/lecture_assets/hp_grid_heatmap.png" alt="A 3 by 3 heat map with the depths 1 to 3 as rows and 32, 64 and 128 units as columns. Each cell shows validation accuracy and parameter count. Depth 1: 0.8475, 0.8600, 0.8750. Depth 2: 0.8725, 0.8825, 0.8875. Depth 3: 0.8500, 0.8775, 0.8900. The winner is 128 units with depth 3.">
  <div class="vis-caption">Nine trained networks from the lab. Every row improves from left to right. From one layer to two, every column improves; the third layer adds little or nothing.</div>
</div>

## Read the whole table, not only the winner

The winner has 128 units and three layers: 0.8900 with 35,841 parameters. Two layers of 64 units reach 0.8825 with 5,569. The gap of 0.0075 is 3 of the 400 validation rows. You would pay more than six times the parameters for three rows.

<div class="lecture-visual">
  <img src="/static/lecture_assets/hp_grid_ranking.png" alt="A horizontal bar chart of the nine networks sorted by validation accuracy, from 128 units with depth 3 at 0.8900 down to 32 units with depth 1 at 0.8475. Each bar also shows the parameter count.">
  <div class="vis-caption">The same nine results, sorted. The axis does not start at zero, so the gaps look larger than they are: the top four lie within 0.0125, which is 5 rows.</div>
</div>

A difference that small does not last. We repeated the search on six more data sets from the same generator, and four different networks came first over the seven searches. What stayed the same is the pattern. With 64 units, the average is 0.848 with one layer, 0.878 with two and 0.869 with three.

A practical rule follows. Take the smallest network whose score lies within the noise of the best one. It trains faster, answers faster and has less room to memorise.

## When the grid gets too big

A grid grows by multiplication. Add three learning rates and three batch sizes to this one, and 9 runs become 81. At two minutes each that is 2.7 hours. There are three common ways to search:

| Method | How it picks the next run | Good for |
|:--|:--|:--|
| Grid search | Every combination of the values you list | One or two settings |
| Random search | Random values from the ranges you give | Three or more settings |
| Bayesian search | Learns from earlier runs where to look | Runs that are slow or expensive |

Random search is often better than a grid with the same budget. In a 3 × 3 grid you test only three different learning rates, however many runs you pay for. Nine random runs test nine. Because one or two settings usually matter far more than the rest, those extra values count ([Bergstra and Bengio, 2012](https://www.jmlr.org/papers/v13/bergstra12a.html)). Keras Tuner and Optuna offer all three methods.

> **Warning:** The winner's score is a little too good. The 400 validation rows chose it, so luck on these rows is part of the result. Keep a third set of rows out of the search and score only the winner on it, once.

## Security angle: size is also a running cost

A detector runs on every connection, file or mail, all day. Almost every parameter costs one multiplication for each item it checks. On a gateway or an endpoint, a network that is six times larger needs more memory and adds delay, and 0.0075 more accuracy rarely pays for that.

Ask two questions about any search result. How large was the smallest model that did almost as well? And was the final score measured on data that played no part in the search? An accuracy without the second answer is a best case, not a promise.

> **Takeaway:** Search widely, then choose modestly: the smallest network that scores as well as the best one, checked once on data it has never influenced.
