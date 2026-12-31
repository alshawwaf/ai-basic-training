# Lab: The Raw Log

You create the firewall log that all four labs of this lesson use, watch a model reject it, and write the plan that repairs it. You need about 15 minutes.

## Step 1: Create the log

Make a folder for the four labs. In it, create a file `firewall_log.py` with the two blocks below. The first block decides how each connection behaves. About 30% of them are hostile: faster, sending more than they receive, and more often on ports 22 and 3389.

```python
import numpy as np
import pandas as pd

np.random.seed(42)
n = 2000
timestamps = pd.date_range('2024-01-15 08:00', periods=n, freq='45min')
hour, weekday = timestamps.hour, timestamps.dayofweek
off_hours = (hour < 9) | (hour > 17) | (weekday > 4)
hostile = np.random.rand(n) < np.where(off_hours, 0.35, 0.15)

def pick(values, p_normal, p_hostile):
    return np.where(hostile, np.random.choice(values, n, p=p_hostile),
                    np.random.choice(values, n, p=p_normal))

protocols = pick(['TCP', 'UDP', 'ICMP'], [0.88, 0.08, 0.04], [0.25, 0.40, 0.35])
dst_ports = pick([80, 443, 22, 3389, 8080, 53],
                 [0.30, 0.40, 0.05, 0.03, 0.10, 0.12],
                 [0.10, 0.15, 0.25, 0.25, 0.10, 0.15])
durations = np.random.exponential(2, n).round(2)
speed = np.random.lognormal(np.where(hostile, 8.7, 8.0), 0.8)
bytes_sent = (60 + durations * speed).astype(int)
reply = np.random.lognormal(np.where(hostile, -0.4, 0.4), 0.8)
bytes_received = (bytes_sent * reply).astype(int)
```

The second block adds packets, the verdict of the firewall and the addresses. In 5% of the cases the firewall decides wrongly, so no model can reach 100%.

```python
rate = np.random.lognormal(np.where(hostile, 2.8, 2.0), 0.6)
packets = 1 + np.random.poisson(durations * rate)
wrong = np.random.rand(n) < 0.05
actions = np.where(hostile ^ wrong, 'BLOCK', 'ALLOW')

r = np.random.randint
def source_ip():
    if np.random.rand() < 0.7:
        return f"192.168.{r(0, 5)}.{r(1, 254)}"
    return f"{r(1, 223)}.{r(0, 255)}.{r(0, 255)}.{r(1, 254)}"

src_ips = [source_ip() for _ in range(n)]
dst_ips = [f"{r(1, 223)}.{r(0, 255)}.0.{r(1, 254)}" for _ in range(n)]

raw_df = pd.DataFrame({
    'timestamp': timestamps.astype(str), 'src_ip': src_ips, 'dst_ip': dst_ips,
    'src_port': r(1024, 65535, n), 'dst_port': dst_ports,
    'protocol': protocols, 'bytes_sent': bytes_sent,
    'bytes_received': bytes_received, 'packets': packets,
    'duration_str': [f"{d}s" for d in durations], 'action': actions,
})
```

## Step 2: Look at the log (Task 1)

Create `01_why_raw_logs_fail.py` in the same folder. It imports the log from the first file.

```python
import numpy as np
from sklearn.linear_model import LogisticRegression
from firewall_log import raw_df

print(raw_df.head().to_string())
print(raw_df.dtypes)
```

Run it. The first row is a connection from 192.168.1.191 to port 22 that was allowed. Below it you see the type of each column. `object` means text:

```text
timestamp         object
src_ip            object
dst_ip            object
src_port           int32
dst_port           int64
protocol          object
bytes_sent         int64
bytes_received     int64
packets            int32
duration_str      object
action            object
```

## Step 3: Feed it to a model (Task 2)

Add this. The label `y` is 1 where the firewall blocked. The table contains one text column on purpose.

```python
y = (raw_df['action'] == 'BLOCK').astype(int)
raw_features = raw_df[['bytes_sent', 'bytes_received', 'protocol', 'packets']]

try:
    LogisticRegression(max_iter=200).fit(raw_features, y)
except ValueError as e:
    print(f"ValueError: {e}")
```

```text
ValueError: could not convert string to float: 'TCP'
```

Remove `protocol` from the list and run again. No error: the three number columns are accepted. Put it back before you go on.

## Step 4: Write the plan (Task 3)

Let pandas sort the columns by type, then write down what should happen to each one.

```python
numeric = raw_df.select_dtypes(include=[np.number]).columns.tolist()
text = raw_df.select_dtypes(exclude=[np.number]).columns.tolist()
print(f"Numeric ({len(numeric)}): {numeric}")
print(f"Text ({len(text)}): {text}")

plan = {
    'bytes_sent': 'use directly', 'bytes_received': 'use directly',
    'packets': 'use directly', 'src_port': 'use directly or drop',
    'dst_port': 'map to port_risk_score', 'protocol': 'one-hot encode',
    'src_ip': 'extract: is_private, subnet',
    'dst_ip': 'extract: is_private, known-bad list',
    'timestamp': 'extract: hour, weekday, business hours',
    'duration_str': 'strip "s", convert to float',
    'action': 'drop: this is the label',
}
for col, todo in plan.items():
    print(f"{col:<15} {todo}")
```

```text
Numeric (5): ['src_port', 'dst_port', 'bytes_sent', 'bytes_received', 'packets']
Text (6): ['timestamp', 'src_ip', 'dst_ip', 'protocol', 'duration_str', 'action']
```

> **Warning:** `action` must never become a feature. The model would read the answer instead of learning it.

## Step 5: Private or public address (bonus, Task 4)

An address is useless as text, but its range tells you whether the source is inside the network.

```python
def is_private_ip(ip):
    if ip.startswith(('10.', '192.168.')):
        return True
    return ip.startswith('172.') and 16 <= int(ip.split('.')[1]) <= 31

raw_df['src_is_private'] = raw_df['src_ip'].apply(is_private_ip)
print("Private:", raw_df['src_is_private'].sum())
print("Public: ", (~raw_df['src_is_private']).sum())
```

```text
Private: 1413
Public:  587
```

## Check your work

The solution under Compare holds everything in one file, so it repeats the log at the top. Its error message, column lists and address counts are the same as yours.
