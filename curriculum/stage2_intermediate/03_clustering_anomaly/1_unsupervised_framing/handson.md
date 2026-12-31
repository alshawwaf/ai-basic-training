# Lab: Learning Without Labels

You build the traffic data for all four labs, then look at it twice: first as an analyst without labels, then with the labels as a check. You need about 25 minutes, and one folder for all files of this lesson.

## Step 1: Write the data generator

Create `traffic_data.py`. This function makes the rows of one kind of traffic. `add` and `shrink` are used for attacks: they push a feature away from normal by a random amount, so some attacks are loud and some are quiet.

```python
import numpy as np
import pandas as pd

def make(n, name, label, rate, sent, received, ports, seconds,
         failed=0.5, low=(100, 1), add={}, shrink=()):
    def push():
        return np.random.uniform(0, 1, n)
    def normal(key, mean, sd, least):
        values = np.random.normal(mean, sd, n).clip(least, None)
        if key in add:
            values = values + add[key] * push()
        return values * (1 - 0.9 * push()) if key in shrink else values
    def count(key, mean):
        return np.random.poisson(mean + add[key] * push() if key in add else mean, n)
    return pd.DataFrame({
        'connection_rate': normal('rate', *rate, 1),
        'bytes_sent': normal('sent', *sent, low[0]),
        'bytes_received': normal('received', *received, low[0]),
        'unique_dest_ports': count('ports', ports).clip(1, None),
        'duration_seconds': normal('seconds', *seconds, low[1]),
        'failed_connections': count('failed', failed),
        'true_label': label, 'true_class': name})
```

## Step 2: Generate the traffic

Add this below it. Four normal behaviours give 2,910 rows, three attacks give 90. Pairs such as `(12, 3)` are the average and the spread.

```python
np.random.seed(42)
scan_up = {'rate': 15, 'ports': 10, 'failed': 3}
scan_down = ('sent', 'received', 'seconds')
df_full = pd.concat([
    make(900, 'web', 0, (12, 3), (8000, 2500), (40000, 9000), 4, (40, 15)),
    make(800, 'dns', 0, (35, 7), (900, 300), (2000, 700), 1, (2, 1), low=(40, 0.1)),
    make(650, 'remote_admin', 0, (4, 1.5), (12000, 4000), (15000, 5000), 2,
         (260, 60), failed=0.7, low=(100, 10)),
    make(560, 'file_transfer', 0, (5, 2), (65000, 14000), (6000, 2000), 2,
         (110, 30), low=(100, 5)),
    make(30, 'port_scan', 1, (12, 3), (8000, 2500), (40000, 9000), 4, (40, 15),
         add=scan_up, shrink=scan_down),
    make(30, 'exfil', 2, (5, 2), (65000, 14000), (6000, 2000), 2, (110, 30),
         low=(100, 5), add={'sent': 160000, 'seconds': 400}),
    make(30, 'DoS', 3, (35, 7), (900, 300), (2000, 700), 1, (2, 1),
         low=(40, 0.1), add={'rate': 100, 'failed': 3}, shrink=('received',)),
], ignore_index=True).sample(frac=1, random_state=42)

FEATURES = ['connection_rate', 'bytes_sent', 'bytes_received',
            'unique_dest_ports', 'duration_seconds', 'failed_connections']
X = df_full[FEATURES]                          # what the model may see
true_labels = df_full['true_label'].values     # 0 is normal, for checking only
true_classes = df_full['true_class'].values
```

## Step 3: Look at the unlabelled data (Task 1)

Create `01_unsupervised_framing.py` in the same folder.

```python
import matplotlib.pyplot as plt
from traffic_data import FEATURES, X, true_classes

print("Shape:", X.shape)
print("Columns:", list(X.columns))
print(X.describe().round(1).to_string())
```

```text
Shape: (3000, 6)
```

Look at the row `max` in the table: 228556.4 for `bytes_sent`, but 486.7 for `duration_seconds`. The next lab has to deal with that. No column says which rows are attacks.

## Step 4: Search for attacks by eye (Task 2)

```python
fig, axes = plt.subplots(2, 3, figsize=(12, 7))
for ax, col in zip(axes.flat, FEATURES):
    ax.hist(X[col], bins=40, color='steelblue')
    ax.set_title(col)
plt.tight_layout()
plt.show()
```

`connection_rate` and `bytes_sent` show several humps, so there is more than one kind of traffic. The attacks are lost in the thin tails. No single histogram shows you where they begin.

## Step 5: Reveal the labels (Task 3)

Now colour each point by its true class. This is a check for you, not an input for a model.

```python
colours = {'web': 'steelblue', 'dns': 'purple', 'remote_admin': 'grey',
           'file_transfer': 'brown', 'port_scan': 'black', 'exfil': 'green',
           'DoS': 'red'}
for name, colour in colours.items():
    rows = X[true_classes == name]
    size = 30 if len(rows) == 30 else 8        # attacks are drawn larger
    plt.scatter(rows['connection_rate'], rows['bytes_sent'],
                s=size, alpha=0.5, color=colour, label=name)
plt.xlabel('connection_rate')
plt.ylabel('bytes_sent')
plt.yscale('log')
plt.legend()
plt.show()
```

## Step 6: Describe what you see (bonus, Task 4)

Write three comments into your script: where do the DoS, exfiltration and port scan points lie, and which normal group is closest to each? Compare with this:

- **DoS:** a trail to the right of DNS, up to a rate of about 130.
- **Exfiltration:** above file transfer, up to about 230,000 bytes.
- **Port scan:** between web and DNS, many of them inside the web group.

## Check your work

The solution spells out every column of the data instead of using `make()`, and it saves its plots as pictures. Its rows and numbers are the same as yours.
