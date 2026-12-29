# Feature Engineering for URL Phishing Detection

> Back to [Lesson 1.3: Logistic Regression](../README.md)

---

## What You Will Learn

- Why specific URL features are predictive of phishing
- How to generate and inspect a realistic synthetic phishing dataset
- How to explore feature distributions to understand your data
- How to check for class imbalance before modelling

---

## Concept: Why These URL Features Matter

> **Want to go deeper?** [Phishing — Wikipedia](https://en.wikipedia.org/wiki/Phishing)

Phishing URLs share structural patterns that differ measurably from legitimate ones. Security researchers have identified the following as highly discriminative:

| Feature          | Why phishing URLs score higher                                                                                      |
|:-----------------|:--------------------------------------------------------------------------------------------------------------------|
| `url_length`     | Phishing URLs often pad with random characters to obscure the real domain                                           |
| `num_dots`       | Subdomains like `login.bank.com.phish.evil.com` inflate dot count                                                   |
| `has_at_symbol`  | `https://bank.com@evil.com/login` opens `evil.com`: the browser treats everything before `@` as a user name          |
| `uses_https`     | Counter-intuitive: many phishing sites now use HTTPS; absence is suspicious but presence is not proof of legitimacy |
| `num_subdomains` | Deep subdomain nesting (`a.b.c.d.evil.com`) is a phishing indicator                                                 |
| `has_ip_address` | `http://203.0.113.5/login` instead of a domain name — often malicious                                               |
| `num_hyphens`    | `secure-login-paypal.com` — hyphens used to mimic legitimate domains                                                |
| `path_length`    | Long paths often contain encoded redirect parameters                                                                |

These features are **binary** (0/1) or **integer counts** — all numeric, so sklearn can use them directly without encoding.

**From a raw URL to a feature vector**

Input URL: `http://203.0.113.5/secure-login-paypal@evil.com/redirect?token=abc123`

| Feature          | Extraction rule                            | Value for this URL |
|:-----------------|:-------------------------------------------|-------------------:|
| `url_length`     | `len(url)`                                 |                 69 |
| `num_dots`       | count of `.`                               |                  4 |
| `has_at_symbol`  | `1` if `@` present else `0`                |                  1 |
| `uses_https`     | `1` if URL starts with `https://` else `0` |                  0 |
| `num_subdomains` | dots in the host minus 1                   |                  2 |
| `has_ip_address` | `1` if host is an IP literal               |                  1 |
| `num_hyphens`    | count of `-`                               |                  2 |
| `path_length`    | `len(parsed.path)`                         |                 38 |

The model never sees the URL string — it sees the row `[69, 4, 1, 0, 2, 1, 2, 38]`. Every later step (training, prediction, importance) operates on these eight numbers.

---

## Concept: Synthetic Datasets

We cannot ship real phishing URLs as training data, so we generate a synthetic dataset with realistic statistical properties:

- Phishing features are sampled from distributions with higher means (only `uses_https` is lower)
- Legitimate features are sampled from distributions with lower means (only `uses_https` is higher)
- Some overlap is intentional: not all long URLs are phishing, not all short URLs are legitimate

The dataset has **1,000 rows** and **8 features** plus a `is_phishing` label (0/1).

---

## Concept: Class Balance

Before modelling, always check the ratio of positive to negative examples:

```python
df['is_phishing'].value_counts()
```

If one class is much rarer (e.g., 5% positive), the model can achieve high accuracy by predicting "legitimate" for everything. This is the **accuracy trap** — explored more deeply in Lesson 1.5.

For this dataset we use a 50/50 split so the model is not tempted to cheat. In practice, phishing datasets are often imbalanced.

<div class="lecture-visual">
  <img src="/static/lecture_assets/logreg_class_balance.png" alt="Bar chart of the synthetic phishing dataset showing two equal cyan and red bars labelled legitimate and phishing, both at 500 rows">
  <div class="vis-caption">Real <code>df['is_phishing'].value_counts()</code> on the lab dataset. Exactly 500 / 500 — the model cannot get a high score by always predicting one class.</div>
</div>

---

## Concept: Feature Distribution Analysis

Plotting the distribution of each feature split by class reveals which features discriminate well:

- **Well-separated distributions** → strong predictive power
- **Overlapping distributions** → weaker predictor, but possibly useful in combination
- **Binary features** → use bar charts or proportion tables

A quick technique: `df.groupby('is_phishing').mean()` shows the average feature value for each class — a table that immediately reveals which features differ most between phishing and legitimate.

**Feature distributions — well-separated vs overlapping**

| Feature      | Where legitimate URLs cluster | Where phishing URLs cluster                   | Verdict                                           |
|:-------------|:------------------------------|:----------------------------------------------|:--------------------------------------------------|
| `url_length` | shorter (most at 35–65 chars) | longer (most at 55–105 chars)                 | **strongest here** — the peaks differ, the edges overlap |
| `uses_https` | mostly `1` (82%)              | mostly `1` (63%)                              | **weak** — both classes are mostly `1`            |

A feature is useful when the two class distributions sit in **different places**. When the peaks overlap heavily, no single threshold can separate the classes — the feature can still help in combination with others, but on its own it carries little signal.

<div class="lecture-visual">
  <img src="/static/lecture_assets/logreg_feature_distributions.png" alt="Four small histograms in a 2x2 grid showing url_length, num_dots, num_subdomains, and path_length. Each panel overlays the legitimate distribution in cyan with the phishing distribution in red. The phishing bars sit further right in every panel, most clearly for url_length and path_length, and all four panels overlap">
  <div class="vis-caption">Real per-feature histograms split by class. Cyan = legitimate, red = phishing. The peaks differ, but every feature overlaps, so no single one can separate the classes. The model has to combine them.</div>
</div>

---

## What Each Task Asks You to Do

### Task 1: Generate and Inspect the Dataset

Create the synthetic dataset using the provided seed. Print its shape, the class balance, and the first 5 rows. Confirm there are no missing values.

### Task 2: Compare Feature Means by Class

Compute `df.groupby('is_phishing').mean()` and print the result. Identify which 3 features show the largest difference between phishing and legitimate samples.

### Task 3: Plot Feature Distributions

Choose 4 numeric features (e.g., url_length, num_dots, num_subdomains, path_length). Plot side-by-side histograms for phishing vs legitimate. Do the distributions overlap or are they well-separated?

### Task 4 (BONUS) — Correlation Analysis

Compute `df.corr()['is_phishing'].sort_values(ascending=False)`. Print the top 4 features most positively correlated with phishing and comment on whether this matches your expectations.

---

## Expected Outputs

```text
TASK 1 — Dataset inspection
Shape: (1000, 9)

Class balance:
is_phishing
1    500
0    500
Name: count, dtype: int64

Missing values: 0

TASK 2 — Feature means by class
is_phishing          0       1
url_length      49.610  79.834
num_dots         2.092   3.658
has_at_symbol    0.060   0.164
uses_https       0.820   0.628
num_subdomains   0.776   1.874
has_ip_address   0.016   0.124
num_hyphens      0.420   1.412
path_length     16.972  34.168

Top 3 most discriminative features:
url_length     30.224
path_length    17.196
num_dots        1.566
dtype: float64

TASK 3 — Feature distribution plots
Distribution plots created.

TASK 4 (BONUS) — Feature-label correlations
url_length        0.603146
path_length       0.520324
num_hyphens       0.463948
num_dots          0.446927
num_subdomains    0.426444
has_ip_address    0.211643
has_at_symbol     0.164888
uses_https       -0.214757
Name: is_phishing, dtype: float64
```

The raw differences in task 2 favour features with large values. The correlations in task 4 are on one scale, so use them to compare features.

---

## Common Mistakes

| Mistake                                            | Consequence                                   | Fix                                                                                       |
|:---------------------------------------------------|:----------------------------------------------|:------------------------------------------------------------------------------------------|
| Forgetting `np.random.seed()`                      | Different dataset each run                    | Set seed before data generation                                                           |
| Treating binary columns as continuous for plotting | A box plot can hide the difference: for `has_at_symbol` both classes give a flat box at 0. Histograms look weird for 0/1 | Use `value_counts()` or bar plots for binary features                                     |
| Ignoring class imbalance                           | Model performance metrics are misleading      | Always print `value_counts()`                                                             |
| Using the full dataset stats before splitting      | Feature leakage downstream                    | Split first, then analyse (or use EDA only for exploration, not for feature construction) |

---

## Where next

- **Do the lab:** [Lab 2: Feature Engineering for URL Phishing Detection](handson.md)
- **Solution script:** [solution_feature_engineering_urls.py](solution_feature_engineering_urls.py)
- **Next exercise:** [Train and Evaluate the Phishing Classifier](../3_train_and_evaluate/lecture.md)
- **Lesson index:** [Lesson 1.3: Logistic Regression](../README.md)
