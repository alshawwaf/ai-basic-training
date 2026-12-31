# Train and Evaluate

You scale the eight features, train the classifier and count its mistakes on 200 new URLs. Work from top to bottom in one file, `03_train_and_evaluate.py`.

## Bring back the data

This is the generator from the lab Feature Engineering for URLs; copy it from there if you have it.

```python
import warnings
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix

np.random.seed(42)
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

## Split, then scale

Put 200 URLs aside for the test. `stratify=y` keeps the classes equal in both parts. The scaler learns from the training part only. If you call `fit_transform` on the test part, you leak information.

```python
X = df[FEATURES]
y = df['is_phishing']
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)

print("=" * 60)
print("TASK 1 — Feature scaling")
print("=" * 60)
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled  = scaler.transform(X_test)   # transform only, no fit

raw_col    = X_train['url_length']
scaled_col = X_train_scaled[:, 0]           # url_length is the first column
print(f"Raw url_length:    mean={raw_col.mean():.1f}, std={raw_col.std():.1f}")
print(f"Scaled url_length: mean={scaled_col.mean():.2f}, std={scaled_col.std():.2f}")
```

```text
Raw url_length:    mean=64.8, std=25.4
Scaled url_length: mean=0.00, std=1.00
```

## Train and read the weights

```python
print("\n" + "=" * 60)
print("TASK 2 — Model coefficients")
print("=" * 60)
model = LogisticRegression(max_iter=1000, random_state=42)
model.fit(X_train_scaled, y_train)
coef_df = pd.DataFrame({'feature': FEATURES, 'coefficient': model.coef_[0]})
coef_df = coef_df.sort_values('coefficient', key=abs, ascending=False)
print(coef_df.to_string(index=False))
```

```text
       feature  coefficient
    url_length     1.776841
   path_length     1.323493
      num_dots     1.218363
   num_hyphens     1.155400
num_subdomains     0.779025
has_ip_address     0.653351
 has_at_symbol     0.381729
    uses_https    -0.344013
```

A positive weight pushes towards phishing. The features are scaled, so you can compare the sizes: length counts more than four times as much as an @ sign. `uses_https` is negative because HTTPS is more common among the legitimate URLs.

## Count the four outcomes

In the matrix the rows are the truth and the columns are the answers of the model.

```python
print("\n" + "=" * 60)
print("TASK 3 — Evaluation: classification report + confusion matrix")
print("=" * 60)
y_pred = model.predict(X_test_scaled)
print(classification_report(y_test, y_pred,
                            target_names=['legitimate', 'phishing']))
cm = confusion_matrix(y_test, y_pred)
print("\nConfusion matrix:")
print("                Predicted Legit  Predicted Phishing")
print(f"Actual Legit       {cm[0,0]:3d} (TN)         {cm[0,1]:3d} (FP)")
print(f"Actual Phish       {cm[1,0]:3d} (FN)         {cm[1,1]:3d} (TP)")
```

```text
              precision    recall  f1-score   support

  legitimate       0.91      0.88      0.89       100
    phishing       0.88      0.91      0.90       100

    accuracy                           0.90       200
   macro avg       0.90      0.90      0.89       200
weighted avg       0.90      0.90      0.89       200


Confusion matrix:
                Predicted Legit  Predicted Phishing
Actual Legit        88 (TN)          12 (FP)
Actual Phish         9 (FN)          91 (TP)
```

The model catches 91 of 100 phishing URLs, misses 9 and raises 12 false alarms.

## Bonus: train without scaling

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Scaled vs unscaled comparison")
print("=" * 60)
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    model_unscaled = LogisticRegression(max_iter=100, random_state=42)
    model_unscaled.fit(X_train, y_train)
    if w:
        print(f"Warning: {w[-1].message}")
acc_scaled   = model.score(X_test_scaled, y_test)
acc_unscaled = model_unscaled.score(X_test, y_test)
print(f"Scaled model accuracy:   {acc_scaled:.3f}")
print(f"Unscaled model accuracy: {acc_unscaled:.3f}")
```

You see a warning that training did not finish within 100 rounds, then 0.895 for the scaled model and 0.890 for the other. That is one URL of difference, so chance. Scaling pays off in a training that finishes, after 8 rounds, and in weights that you can compare.

## Try it yourself

Find out why the model misses an attack. Take the rows of `X_test` where `y_test` is 1 and `y_pred` is 0, and print them. All nine use HTTPS, none has more than one hyphen, and most are short. To a model that sees only these eight features, they look like honest URLs. Which feature would you add to catch them?

Then compare your file with the solution. It prints the same numbers.
