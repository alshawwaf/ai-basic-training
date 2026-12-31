# Linear Regression

Linear regression predicts a number by fitting a straight line. In this lesson the line learns how the response time of a web server grows with its traffic. Then it becomes a security baseline: a response that is far slower than the line expects raises an alarm.

## What you build

You start with 500 measurements of requests per second and response time. The data is synthetic, so you know the formula behind it and can check what the model finds. After five steps you have a detector that catches 34 of 50 simulated attacks without a false alarm on 100 normal measurements.

| Step | What it covers | Files |
|:--|:--|:--|
| Understanding Regression | Number or label, and how to inspect the data | [Lecture](1_understanding_regression/lecture.md), [lab](1_understanding_regression/handson.md), [solution](1_understanding_regression/solution_understanding_regression.py) |
| What Is a Model? | Two numbers you set by hand | [Lecture](0_interactive_intro/lecture.md), [lab](0_interactive_intro/handson.md), [script](0_interactive_intro/explore_model_knobs.py) |
| Train / Test Split | Hidden rows, overfitting and leaks | [Lecture](2_train_test_split/lecture.md), [lab](2_train_test_split/handson.md), [solution](2_train_test_split/solution_train_test_split.py) |
| Fit and Predict | Slope, intercept and predictions | [Lecture](3_fit_and_predict/lecture.md), [lab](3_fit_and_predict/handson.md), [solution](3_fit_and_predict/solution_fit_and_predict.py) |
| Evaluate and Detect | RMSE, R² and the alarm line | [Lecture](4_evaluate_regression/lecture.md), [lab](4_evaluate_regression/handson.md), [solution](4_evaluate_regression/solution_evaluate_regression.py) |

## Run a solution

Run the scripts from the main folder of the project, the one that holds `curriculum`:

```bash
cd curriculum/stage1_classic_ml/02_linear_regression
python 1_understanding_regression/solution_understanding_regression.py
```

## Try a wider range

After the last lab, change `np.random.uniform(5, 200, n)` to `np.random.uniform(5, 2000, n)` and run your script again. The test R² rises from 0.979 to 0.9998, but the RMSE stays at 15.3 ms. The model did not get better. The response times now cover a range about ten times wider, so the same noise is a smaller share of it.

> **Note:** A straight line only describes straight relationships. Real servers slow down evenly at first and then very suddenly. Decision trees, and later neural networks, can follow such a bend.

The lesson before this one is [What is Machine Learning?](../01_what_is_ml/README.md). The next one, [Logistic Regression](../03_logistic_regression/README.md), turns the line into a yes or no answer.
