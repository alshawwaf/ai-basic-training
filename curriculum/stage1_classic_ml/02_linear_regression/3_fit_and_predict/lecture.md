# Fit and Predict

You can draw a line through the measurements by hand, and so can your colleague. The two lines will differ. Which one is right? `fit()` settles that with a clear rule: the best line has the smallest total of squared misses. `predict()` then reads answers off that line.

## What fit() looks for

Take any line. For each measurement, note how far it lies above or below that line. This vertical gap is the **residual**: the actual value minus the predicted value. In the picture the residuals are the thin lines between the points and the model.

<div class="lecture-visual">
  <img src="/static/lecture_assets/lr_fit_residuals.png" alt="Thirty data points and the fitted line; a thin vertical line connects each point with the fitted line">
  <div class="vis-caption">The fitted line and 30 of the 400 training rows. Each thin vertical line is one residual, the miss for that row.</div>
</div>

`fit()` squares each residual and adds up the squares. Squaring has two effects. Misses above and below the line cannot cancel each other out. And large misses count far more than small ones: a miss of 40 ms weighs as much as sixteen misses of 10 ms.

Among all possible lines, exactly one has the smallest sum. For a straight line there is a formula that finds it directly, known as [ordinary least squares](https://en.wikipedia.org/wiki/Ordinary_least_squares). Neural networks have no such formula. They have to search step by step, which is one reason why their training takes so much longer.

## What the two numbers say about the server

After the call, the model holds its two numbers. scikit-learn calls them the coefficient and the intercept. They are the weight and the bias from the step "What Is a Model?".

```python
model = LinearRegression()
model.fit(X_train, y_train)
model.coef_[0]      # 1.82, the slope
model.intercept_    # 28.07, the intercept
```

The **slope** is 1.82 ms for each request per second. Ten more requests per second make the server about 18 ms slower, wherever on the line you start. The **intercept** is 28.07 ms: the predicted response time without any traffic.

<div class="lecture-visual">
  <img src="/static/lecture_assets/lr_slope_intercept.png" alt="The fitted line with a dot where it crosses zero load, at 28.1 ms, and a triangle from 100 to 150 requests per second that shows a rise of 90.9 ms">
  <div class="vis-caption">The dot marks the intercept. The triangle shows the slope: 50 more requests per second add 90.9 ms.</div>
</div>

The data was made with a slope of 1.8 and an intercept of 30. The model saw only 400 noisy rows and came close to both. Always say the unit with the number. "The slope is 1.82" means nothing to a customer, but "each extra request costs 1.82 ms" does.

## What predict() does

`predict()` puts a load into the equation and returns the result. It does not look at the training data again. The input needs two pairs of brackets, because scikit-learn expects a table: rows first, then columns.

| Load (requests per second) | Calculation | Prediction |
|--:|:--|--:|
| 50 | 1.818 × 50 + 28.07 | 119.0 ms |
| 100 | 1.818 × 100 + 28.07 | 209.9 ms |
| 150 | 1.818 × 150 + 28.07 | 300.8 ms |

Two limits are easy to forget. The model returns one number and no hint of how sure it is; you measure that in the next step. And it answers for every load you give it. At 2,000 requests per second it calmly predicts 3.7 seconds, although it never saw a load above 200. A real server would probably have stopped answering.

> **Security angle:** A simple model can explain its alarms. When a server answers in 400 ms at 100 requests per second, the message to the analyst can say: "Expected 210 ms at this load, measured 400 ms, so 190 ms are unexplained." The analyst can check each part of that sentence. A score of 0.87 from a model that nobody can read does not give that. In a sales talk this is a fair argument for simple baselines next to deep learning.

<!-- keeps the two boxes apart -->

> **Takeaway:** `fit()` finds the one line with the smallest sum of squared misses. `predict()` puts your value into its equation, whether or not the model has ever seen anything like it.
