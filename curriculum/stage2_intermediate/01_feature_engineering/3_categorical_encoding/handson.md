# Lab: Encode Categories

You encode the `protocol` column in two ways and let the same model judge them. You need about 15 minutes and the file `firewall_log.py` from the lab The Raw Log.

## Step 1: Load the log

Create `03_categorical_encoding.py` next to `firewall_log.py`. The duration is needed as a number again. `clip(0.01)` lifts the four durations of 0 seconds to 0.01.

```python
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, OneHotEncoder
from firewall_log import raw_df

seconds = raw_df['duration_str'].str.rstrip('s').astype(float)
raw_df['duration'] = seconds.clip(0.01)
y = (raw_df['action'] == 'BLOCK').astype(int)
```

## Step 2: Number the protocols (Task 1)

```python
le = LabelEncoder()
raw_df['protocol_label'] = le.fit_transform(raw_df['protocol'])
for code, name in enumerate(le.classes_):
    print(f"{name} -> {code}")
```

```text
ICMP -> 0
TCP -> 1
UDP -> 2
```

The order comes from the alphabet. A linear model does not know that and treats TCP as the middle between the other two.

## Step 3: One column per protocol (Task 2)

`drop='first'` leaves out the first category, so a row with two zeros means ICMP. The double brackets matter: the encoder wants a table, not a single column.

```python
ohe = OneHotEncoder(sparse_output=False, drop='first')
encoded = ohe.fit_transform(raw_df[['protocol']])
names = ohe.get_feature_names_out(['protocol'])
ohe_df = pd.DataFrame(encoded, columns=names)

print("Dropped:", ohe.categories_[0][0])
print(ohe_df.drop_duplicates())
```

```text
Dropped: ICMP
    protocol_TCP  protocol_UDP
0            1.0           0.0
6            0.0           1.0
19           0.0           0.0
```

## Step 4: The short way in pandas (Task 3)

`get_dummies` does the same in one call. Check that both give the same values.

```python
dummies = pd.get_dummies(raw_df['protocol'], prefix='proto', drop_first=True)
print("Same values:", np.allclose(ohe_df.values, dummies.values.astype(float)))
```

```text
Same values: True
```

> **Warning:** `get_dummies` remembers nothing. If you call it on training and test data separately and one of them has no UDP, the columns differ and `predict` fails. For live data, use `OneHotEncoder`.

## Step 5: Let the model decide (bonus, Task 4)

Train the same logistic regression twice. The other three columns stay the same, only the encoding of the protocol changes.

```python
base = raw_df[['bytes_sent', 'packets', 'duration']]
versions = {
    'LabelEncoded': pd.concat([base, raw_df['protocol_label']], axis=1),
    'OneHotEncoded': pd.concat([base, ohe_df], axis=1),
}
for name, X in versions.items():
    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y, test_size=0.2, random_state=42)
    model = LogisticRegression(max_iter=1000).fit(X_tr, y_tr)
    print(f"{name:<14} {model.score(X_te, y_te):.3f}")
print(f"{'Always ALLOW':<14} {(y_te == 0).mean():.3f}")
```

```text
LabelEncoded   0.755
OneHotEncoded  0.807
Always ALLOW   0.693
```

One-hot encoding gains five points. To see why, print the share of blocked connections for each protocol:

```python
print(y.groupby(raw_df['protocol']).mean().round(2))
```

```text
ICMP    0.76
TCP     0.15
UDP     0.66
```

High, low, high: a single weight on 0, 1, 2 can only rise or fall.

## Check your work

The solution uses the same rows and the same split. Its mapping, its dropped category and its three scores match yours. The last printout, the share per protocol, is extra and only in this guide.
