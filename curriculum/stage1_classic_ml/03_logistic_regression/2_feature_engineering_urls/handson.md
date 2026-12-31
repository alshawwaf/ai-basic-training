# Feature Engineering for URLs

You generate 1,000 URLs as rows of numbers and find out which features separate the two classes. Work from top to bottom in one file, `02_feature_engineering_urls.py`.

## Generate the URLs

The first half of the function draws legitimate URLs. The numbers in it are chances and averages: 5% have an @ sign, 82% use HTTPS.

`normal` draws lengths around an average, and `clip` cuts off impossible values. `poisson` draws small whole numbers, which suits counts such as dots or hyphens. A comparison like `rand(...) < 0.05` gives a 1 in about 5% of the rows.

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

np.random.seed(42)   # same data on every run
def make_urls(n_legit, n_phish):
    legit = pd.DataFrame({
        'url_length':     np.random.normal(50, 15, n_legit).clip(10, 100).astype(int),
        'num_dots':       np.random.poisson(2.1, n_legit),
        'has_at_symbol':  (np.random.rand(n_legit) < 0.05).astype(int),
        'uses_https':     (np.random.rand(n_legit) < 0.82).astype(int),
        'num_subdomains': np.random.poisson(0.8, n_legit),
        'has_ip_address': (np.random.rand(n_legit) < 0.02).astype(int),
        'num_hyphens':    np.random.poisson(0.4, n_legit),
        'path_length':    np.random.normal(18, 10, n_legit).clip(0, 60).astype(int),
        'is_phishing':    0
    })
```

The second half belongs to the same function, so keep the indentation. Phishing URLs are longer on average and use HTTPS less often.

```python
    phish = pd.DataFrame({
        'url_length':     np.random.normal(80, 25, n_phish).clip(30, 250).astype(int),
        'num_dots':       np.random.poisson(3.8, n_phish),
        'has_at_symbol':  (np.random.rand(n_phish) < 0.20).astype(int),
        'uses_https':     (np.random.rand(n_phish) < 0.61).astype(int),
        'num_subdomains': np.random.poisson(1.8, n_phish),
        'has_ip_address': (np.random.rand(n_phish) < 0.12).astype(int),
        'num_hyphens':    np.random.poisson(1.4, n_phish),
        'path_length':    np.random.normal(35, 18, n_phish).clip(0, 150).astype(int),
        'is_phishing':    1
    })
    both = pd.concat([legit, phish], ignore_index=True)
    return both.sample(frac=1, random_state=42)   # shuffle the rows

df = make_urls(500, 500)
FEATURES = ['url_length', 'num_dots', 'has_at_symbol', 'uses_https',
            'num_subdomains', 'has_ip_address', 'num_hyphens', 'path_length']
```

## Look at the data first

Check size, class balance and gaps before you trust any later number.

```python
print("=" * 60)
print("TASK 1 — Dataset inspection")
print("=" * 60)
print(f"Shape: {df.shape}")
print("\nClass balance:")
print(df['is_phishing'].value_counts())
print(f"\nFirst 5 rows:\n{df.head()}")
print(f"\nMissing values: {df.isnull().sum().sum()}")
```

You should see 1,000 rows and 9 columns, 500 URLs in each class, and no missing values.

## Compare the averages

```python
print("\n" + "=" * 60)
print("TASK 2 — Feature means by class")
print("=" * 60)
means = df.groupby('is_phishing')[FEATURES].mean()
print(means.T.to_string())   # .T turns the table: one row per feature
diff = (means.loc[1] - means.loc[0]).abs().sort_values(ascending=False)
print("\nTop 3 most discriminative features:")
print(diff.head(3))
```

```text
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
```

> **Warning:** This ranking favours features with large values. A length can differ by 30, a yes or no feature by 1 at most. The bonus task compares them fairly.

## Draw the distributions

```python
print("\n" + "=" * 60)
print("TASK 3 — Feature distribution plots")
print("=" * 60)
print("Distribution plots created.")
fig, axes = plt.subplots(2, 2, figsize=(10, 8))
plot_features = ['url_length', 'num_dots', 'num_subdomains', 'path_length']
for ax, feat in zip(axes.flat, plot_features):
    df[df['is_phishing'] == 0][feat].hist(ax=ax, bins=20, alpha=0.5,
                                          color='steelblue', label='Legitimate')
    df[df['is_phishing'] == 1][feat].hist(ax=ax, bins=20, alpha=0.5,
                                          color='red', label='Phishing')
    ax.set_title(feat)
    ax.legend()
plt.tight_layout()
plt.show()
```

In all four plots the phishing values lie further right, and in all four the classes overlap.

## Bonus: rank the features fairly

A correlation runs from -1 to 1 for every feature, whatever its unit.

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Feature-label correlations")
print("=" * 60)
corr = df[FEATURES + ['is_phishing']].corr()
correlations = corr['is_phishing'].drop('is_phishing')
print(correlations.sort_values(ascending=False))
```

```text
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

Now `num_hyphens` stands ahead of `num_dots`. `uses_https` is negative because HTTPS is less common among the phishing URLs.

## Try it yourself

Which URLs would fool a filter that only looks at length? Print the legitimate URLs with more than 75 characters, and then the phishing URLs with fewer than 45. Look at their other columns: which of them could still give the short ones away?

Then compare your file with the solution. It prints the same numbers.
