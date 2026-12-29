# What is Machine Learning?

Before any model is trained, you look at the data. This lesson uses 1,797 handwritten digits to show what features, labels and samples are, why some features carry no signal, and why a model with high accuracy can still catch nothing.

Machine learning is a branch of computer science where systems **learn patterns from data** instead of being explicitly programmed with rules.

---

## Traditional Programming vs ML

| Traditional              | Machine Learning                       |
|:-------------------------|:---------------------------------------|
| You write rules          | The algorithm finds rules              |
| Input + Rules → Output   | Input + Output → Rules                 |
| Breaks when rules change | Adapts when you retrain it on new data |

A spam filter built with traditional programming needs a human to maintain a list of spam keywords. An ML spam filter learns from thousands of labelled emails and discovers its own patterns — including ones no human would think to check.

---

## The Four Ingredients

Every ML problem has the same four components:

1. **Data** — rows of observations, each described by numbers (features)
2. **Labels** — the answer you want the model to predict (supervised learning)
3. **Algorithm** — the method that finds patterns connecting features to labels
4. **Model** — the bag of tuned numbers the algorithm produces, which you save and use to make predictions

Think of the **algorithm as the recipe and the model as the cake.** The algorithm runs once (during `.fit()`), looks at all the data, and tunes a set of numeric parameters until they describe the patterns it found. Those tuned numbers ARE the model — for the linear regression in Lesson 1.2 they are literally two numbers (`weight` and `bias`); for a logistic regression on the digits below they are 650 numbers (one weight per pixel and digit class, plus one bias per class). After training, the algorithm is done. The numbers are what you save to disk and ship to production.

> Want to physically *be* the algorithm? In Lesson 1.2 you can drag two sliders to set `weight` and `bias` by hand and watch the error grow and shrink — see [`02_linear_regression/0_interactive_intro/explore_model_knobs.py`](../02_linear_regression/0_interactive_intro/explore_model_knobs.py).

In this lesson you'll work with the **digits dataset**: 1,797 handwritten digit images, each stored as an 8x8 grid of pixel intensities (64 features), labelled 0–9.

---

## Why This Matters for Security

Security data follows the same structure:

| ML Concept | Security Equivalent                          |
|:-----------|:---------------------------------------------|
| Sample     | A network flow, log entry, or executable     |
| Feature    | Packet size, entropy, byte frequency, timing |
| Label      | Benign vs malicious                          |
| Model      | Classifier that flags threats automatically  |

The techniques you learn on digits — loading data, checking class balance, finding important features — transfer directly to security datasets.

---

## What You'll Learn

- What ML data looks like (features, labels, samples)
- Why some features are useless and how to find them
- The class imbalance problem and the accuracy trap
- How models see data — flat arrays of numbers, not images
- Why every concept maps to a real security scenario

---

## Exercises

Five short exercises, in order. Read the lecture, do the lab, then compare your script with the solution.

| # | Exercise | What it covers | Read | Do | Check |
|:--|:--|:--|:--|:--|:--|
| 1 | **Loading a Dataset** | How scikit-learn packages a dataset, features and labels, wrapping it in a DataFrame | [Lecture](2_coding_exercises/1_loading_data/lecture.md) | [Lab](2_coding_exercises/1_loading_data/handson.md) | [Solution](2_coding_exercises/1_loading_data/solution_loading_data.py) |
| 2 | **Shape, Statistics, and Missing Values** | Shape, value ranges, summary statistics and missing values | [Lecture](2_coding_exercises/2_statistics/lecture.md) | [Lab](2_coding_exercises/2_statistics/handson.md) | [Solution](2_coding_exercises/2_statistics/solution_statistics.py) |
| 3 | **Class Balance & the Accuracy Trap** | Counting samples per class, and why accuracy fails on rare attacks | [Lecture](2_coding_exercises/3_class_balance/lecture.md) | [Lab](2_coding_exercises/3_class_balance/handson.md) | [Solution](2_coding_exercises/3_class_balance/solution_class_balance.py) |
| 4 | **Visualising Your Data** | Plotting samples and average digits to predict what the model will confuse | [Lecture](2_coding_exercises/4_visualise/lecture.md) | [Lab](2_coding_exercises/4_visualise/handson.md) | [Solution](2_coding_exercises/4_visualise/solution_visualise.py) |
| 5 | **What the Model Actually Sees** | Images as flat rows of numbers, and which pixels carry the signal | [Lecture](2_coding_exercises/5_what_model_sees/lecture.md) | [Lab](2_coding_exercises/5_what_model_sees/handson.md) | [Solution](2_coding_exercises/5_what_model_sees/solution_what_model_sees.py) |

### Run a solution

The scripts sit beside the lectures. Run them from the main folder of the project, the one that holds `curriculum`:

```bash
python curriculum/stage1_classic_ml/01_what_is_ml/2_coding_exercises/1_loading_data/solution_loading_data.py
```

### Interactive track

Nine small scripts with sliders and prompts, and one notebook, for exploring the same ideas before reading about them.

- [Explore First, Read Later](1_interactive_intro/EXPLORE_README.md): the ten explorations and how to run them
- [Challenge Cards](1_interactive_intro/challenge_cards.md): questions with hidden answers for each exploration
- [In the Training Portal](1_interactive_intro/README.md): running the same lesson in the portal

---

## Where next

- **Next lesson:** [Lesson 1.2: Linear Regression](../02_linear_regression/README.md)
- **Stage index:** [Stage 1: Classic ML](../README.md)
