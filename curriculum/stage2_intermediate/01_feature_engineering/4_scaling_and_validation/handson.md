# Lab: The Scaling Problem

You put the features of the earlier labs into one table, scale it, and measure what the features and the scaling are worth. You need about 25 minutes and the file `firewall_log.py` from the lab The Raw Log.

## Step 1: Rebuild the features

Create `04_scaling_and_validation.py` next to `firewall_log.py`. These lines repeat what you built in the two labs before.

```python
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MinMaxScaler, StandardScaler
from firewall_log import raw_df as df

seconds = df['duration_str'].str.rstrip('s').astype(float)
df['duration'] = seconds.clip(0.01)
df['bytes_per_second'] = df['bytes_sent'] / df['duration']
df['packet_rate'] = df['packets'] / df['duration']
df['bytes_ratio'] = df['bytes_sent'] / (df['bytes_received'] + 1)
port_risk_map = {80: 1, 443: 1, 53: 2, 8080: 2, 22: 3, 21: 4, 3389: 5}
df['port_risk_score'] = df['dst_port'].apply(
    lambda p: port_risk_map.get(p, 3 if p < 1024 else 1))
proto = pd.get_dummies(df['protocol'], prefix='proto', drop_first=True)
y = (df['action'] == 'BLOCK').astype(int)
```

## Step 2: Assemble and check the table (Task 1)

```python
features = ['bytes_per_second', 'packet_rate', 'bytes_ratio', 'port_risk_score']
X = pd.concat([df[features], proto.astype(int)], axis=1)
print("Shape:", X.shape)
print("Missing values:", X.isnull().sum().sum())
print(X.describe().round(2).to_string())
```

```text
Shape: (2000, 6)
Missing values: 0
```

Look at the rows `min` and `max` below these lines. The speed runs from 276.68 to 89,626.79, the port score from 1 to 5. That difference is the reason for the next step.

## Step 3: Scale without looking at the test data (Task 2)

```python
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42)
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)   # transform only

for i, col in enumerate(X.columns):
    values = X_train_scaled[:, i]
    print(f"{col:<18} mean {abs(values.mean()):.2f}  std {values.std():.2f}")
```

Every line ends in `mean 0.00  std 1.00`. The test columns come out close to 0 and 1 but not exactly there, and that is correct: they were measured with the scale of the training data.

> **Warning:** Never write `scaler.fit_transform(X_test)`. No error appears, but the test data gets its own scale and no longer fits the model.

## Step 4: Add one extreme value (Task 3)

Row 0 gets 5,000,000 bytes per second. Watch what happens to all other rows.

```python
bps = X_train[['bytes_per_second']].copy()
with_outlier = bps.copy()
with_outlier.iloc[0] = 5_000_000

for sc in [StandardScaler(), MinMaxScaler()]:
    print(type(sc).__name__)
    for label, data in [('as it is', bps), ('outlier', with_outlier)]:
        scaled = sc.fit_transform(data)
        rest = scaled[1:]
        print(f"  {label:<8} other rows {rest.min():.3f} to {rest.max():.3f},"
              f" row 0 at {scaled[0, 0]:.3f}")
```

```text
StandardScaler
  as it is other rows -0.939 to 15.606, row 0 at 0.300
  outlier  other rows -0.066 to 0.650, row 0 at 39.950
MinMaxScaler
  as it is other rows 0.000 to 1.000, row 0 at 0.075
  outlier  other rows 0.000 to 0.018, row 0 at 1.000
```

Both scalers squeeze the normal rows. Only `StandardScaler` leaves the outlier visibly far away.

## Step 5: Pipeline and comparison (bonus, Task 4)

A pipeline applies the scaling rule for you. First compare it on engineered and on raw columns:

```python
def scaled(model):
    return Pipeline([('scaler', StandardScaler()), ('model', model)])

pipeline = scaled(LogisticRegression(max_iter=1000)).fit(X_train, y_train)
print(f"Engineered:   {pipeline.score(X_test, y_test):.3f}")

raw = df[['bytes_sent', 'bytes_received', 'packets', 'duration', 'dst_port']]
pipeline.fit(raw.loc[X_train.index], y_train)
print(f"Raw columns:  {pipeline.score(raw.loc[X_test.index], y_test):.3f}")
print(f"Always ALLOW: {(y_test == 0).mean():.3f}")
```

```text
Engineered:   0.868
Raw columns:  0.760
Always ALLOW: 0.693
```

Then train two models with and without the scaler:

```python
for model in [LogisticRegression(max_iter=1000), KNeighborsClassifier()]:
    plain = model.fit(X_train, y_train).score(X_test, y_test)
    with_scaler = scaled(model).fit(X_train, y_train).score(X_test, y_test)
    print(f"{type(model).__name__:<20} {plain:.3f} {with_scaler:.3f}")
```

```text
LogisticRegression   0.865 0.868
KNeighborsClassifier 0.677 0.863
```

KNN compares distances, so the unscaled speed drowns the other five columns and the score falls below "always ALLOW". Logistic regression hardly moves.

## Check your work

The solution uses the same six columns and the same split, so all scores match yours. It also prints the training accuracy (0.860) and the median of the normal rows.
