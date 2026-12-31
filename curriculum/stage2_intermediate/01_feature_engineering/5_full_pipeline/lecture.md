# The Full Pipeline

The model scores 0.868 in the lab. Next week it has to judge live connections, one at a time. It only works if every new row goes through exactly the same steps as the training data, in the same order and with the same learned numbers. A pipeline makes sure of that.

## One object instead of loose steps

So far each step was a separate line: scale, train, scale again, predict. A scikit-learn `Pipeline` ties them together. You call `fit` once on the training data, and the object remembers the scale and the weights.

```python
pipeline = Pipeline([
    ('scaler', StandardScaler()),
    ('model', LogisticRegression(max_iter=1000)),
])
pipeline.fit(X_train, y_train)
pipeline.score(X_test, y_test)   # 0.868
```

The picture shows what happens during `fit`. When you call `predict` later, the scaler only applies what it has learned.

<div class="lecture-visual"><img src="/static/lecture_assets/fe_pipeline_flow.png" alt="Training data goes through the scaler, which learns and applies the scale, then through the training of the model. The result is one trained pipeline."><div class="vis-caption">The pipeline of the lab: a scaler and a model in one object. Encoding the protocol can become a third step, with a <code>ColumnTransformer</code>.</div></div>

## Two ways to break a good model

Both mistakes below produce no error message. They happen when the training script and the live system are written separately.

**The scaler is forgotten.** The model learned on scaled numbers and now gets raw ones. Accuracy in the lab falls from 0.868 to 0.308. The model answers BLOCK for every single connection, because all speeds look gigantic to it.

**The scaler learns again.** Someone calls `fit_transform` on the live row. The mean of one row is the row itself, so every feature becomes 0. All connections look the same and get the same verdict.

With a pipeline, you save and load one object, so neither can happen. The same care belongs to the steps before it: parsing the duration, the port table, the business hours. Keep them in one function that training and live system both call.

## Check the table before it trains

A model trains on wrong data without complaint. Five quick looks catch most faults:

| Look at | Question | In the lab |
|:--|:--|:--|
| `X.shape` | Are all rows and columns there? | (2000, 6) |
| `X.dtypes` | Is everything a number? | float and int only |
| `X.isnull().sum()` | Are values missing? | 0 |
| `X.describe()` | Do the smallest and largest values make sense? | speed 277 to 89,627 |
| `y.value_counts()` | How rare is the class you look for? | about a third are BLOCK |

Run the same looks on live data. If a firewall update renames a field or changes a unit, `describe()` shows it on the first day. The model would go on answering, only worse.

## A pipeline ages

The numbers inside the pipeline are a picture of the past. When the company moves to video calls or a new cloud backup, the normal speed changes and old limits no longer fit. This slow change is called **drift**. Compare the averages of live data with those of the training data from time to time, and train again when they move apart.

> **Security angle:** A saved pipeline is a program, not only data. scikit-learn models are usually stored with `joblib` or `pickle`, and loading such a file can run any code hidden in it. Treat a model from the internet like an unknown attachment: load it only from a source you trust, and check its hash.

<!-- -->

> **Takeaway:** A model is only as good as the steps in front of it. Ship the preparation and the model as one object, and watch the data that goes in.
