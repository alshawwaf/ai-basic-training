# Lab — Exercise 1: Why Raw Logs Fail

> Follow each step in order. Write the code into your script file as you go. By the final step you will have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `01_why_raw_logs_fail.py` in this folder.

---

## Step 2: Add the imports

Add these imports to the top of your file:

```python
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
```

---

## Step 3: Generate the raw log DataFrame

Add this block. It builds a synthetic firewall log with string columns, mixed types, and a duration suffix — exactly the kind of data that breaks sklearn. All four labs of this lesson use these same 2,000 connections, and the `action` column depends on how each connection behaves.

```python
np.random.seed(42)
n = 2000
timestamps = pd.date_range('2024-01-15 08:00', periods=n, freq='45min')
off_hours = (timestamps.hour < 9) | (timestamps.hour > 17) | (timestamps.dayofweek > 4)
# Some connections are hostile, and a larger share of them arrive off hours
hostile = np.random.rand(n) < np.where(off_hours, 0.35, 0.15)

def pick(values, p_normal, p_hostile):
    return np.where(hostile, np.random.choice(values, n, p=p_hostile),
                             np.random.choice(values, n, p=p_normal))

protocols = pick(['TCP', 'UDP', 'ICMP'], [0.88, 0.08, 0.04], [0.25, 0.40, 0.35])
dst_ports = pick([80, 443, 22, 3389, 8080, 53], [0.30, 0.40, 0.05, 0.03, 0.10, 0.12],
                                                [0.10, 0.15, 0.25, 0.25, 0.10, 0.15])
durations = np.random.exponential(2, n).round(2)
# Hostile traffic moves faster and sends more than it receives
bytes_sent = (60 + durations * np.random.lognormal(np.where(hostile, 8.7, 8.0), 0.8)).astype(int)
bytes_received = (bytes_sent * np.random.lognormal(np.where(hostile, -0.4, 0.4), 0.8)).astype(int)
packets = 1 + np.random.poisson(durations * np.random.lognormal(np.where(hostile, 2.8, 2.0), 0.6))
# The firewall blocks hostile traffic and gets 5% of its decisions wrong
actions = np.where(hostile ^ (np.random.rand(n) < 0.05), 'BLOCK', 'ALLOW')

src_ips = [f"192.168.{np.random.randint(0,5)}.{np.random.randint(1,254)}"
              if np.random.rand() < 0.7 else
              f"{np.random.randint(1,223)}.{np.random.randint(0,255)}.{np.random.randint(0,255)}.{np.random.randint(1,254)}"
              for _ in range(n)]
dst_ips = [f"{np.random.randint(1,223)}.{np.random.randint(0,255)}.0.{np.random.randint(1,254)}"
              for _ in range(n)]

raw_df = pd.DataFrame({
    'timestamp': timestamps.astype(str),
    'src_ip': src_ips,
    'dst_ip': dst_ips,
    'src_port': np.random.randint(1024, 65535, n),
    'dst_port': dst_ports,
    'protocol': protocols,
    'bytes_sent': bytes_sent,
    'bytes_received': bytes_received,
    'packets': packets,
    'duration_str': [f"{d}s" for d in durations],
    'action': actions
})
```

---

## Step 4: Task 1: Display the raw log

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — Raw log inspection")
print("=" * 60)

print("First 5 rows:")
print(raw_df.head().to_string())
print("\nColumn dtypes:")
print(raw_df.dtypes)

# Usable directly: src_port, dst_port, bytes_sent, bytes_received, packets
# Need transformation: timestamp, src_ip, dst_ip, protocol, duration_str, action
```

Run your file. You should see:

```text
TASK 1 — Raw log inspection

First 5 rows:
             timestamp         src_ip        dst_ip  src_port  dst_port protocol  bytes_sent  bytes_received  packets duration_str action
0  2024-01-15 08:00:00  192.168.1.191  138.230.0.50     53815        22      TCP        1758             615        7        0.94s  ALLOW
1  2024-01-15 08:45:00   1.202.132.90  148.27.0.142     48137       443      TCP        2962            1934        2        0.81s  BLOCK
2  2024-01-15 09:30:00  192.168.3.133    76.7.0.249     55940        80      TCP        2225           23400        3        0.39s  ALLOW
3  2024-01-15 10:15:00  192.168.3.211     135.4.0.1     11661        53      TCP        3162            7681       17        1.87s  ALLOW
4  2024-01-15 11:00:00   192.168.3.44  111.72.0.236     44183       443      TCP        7244           50099        8        1.29s  ALLOW

Column dtypes:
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
dtype: object
```

---

## Step 5: Task 2: Try to fit a model on raw data

```python
print("\n" + "=" * 60)
print("TASK 2 — Attempting to fit on raw data (expect an error)")
print("=" * 60)

X_raw = raw_df[['bytes_sent', 'packets', 'protocol', 'src_port']]
y_raw = (raw_df['action'] == 'BLOCK').astype(int)
try:
    model = LogisticRegression()
    model.fit(X_raw, y_raw)
    print("Model fitted successfully (unexpected!)")
except Exception as e:
    print(f"Error type: {type(e).__name__}")
    print(f"Error message: {e}")
    print("\nConclusion: 'protocol' column contains strings — cannot fit model.")
```

```text
TASK 2 — Attempting to fit on raw data (expect an error)

Error type: ValueError
Error message: could not convert string to float: 'TCP'

Conclusion: 'protocol' column contains strings — cannot fit model.
```

---

## Step 6: Task 3: Build a transformation plan

```python
print("\n" + "=" * 60)
print("TASK 3 — Feature transformation plan")
print("=" * 60)

transformation_plan = {
    'timestamp': 'extract hour_of_day and day_of_week',
    'src_ip': 'extract: is_private_ip (boolean), /24 subnet',
    'dst_ip': 'extract: is_private_ip (boolean)',
    'src_port': 'use directly (numeric)',
    'dst_port': 'use directly OR create port_risk_score',
    'protocol': 'one-hot encode (TCP/UDP/ICMP → 3 binary columns)',
    'bytes_sent': 'use directly (numeric)',
    'bytes_received': 'use directly (numeric)',
    'packets': 'use directly (numeric)',
    'duration_str': 'strip "s" suffix and parse as float',
    'action': 'convert to target label (BLOCK=1, ALLOW=0) — not a feature',
}
print(f"{'Column':15s}: {'Transformation'}")
print("-" * 60)
for col, plan in transformation_plan.items():
    print(f"{col:15s}: {plan}")
```

```text
TASK 3 — Feature transformation plan

Column         : Transformation
------------------------------------------------------------
timestamp      : extract hour_of_day and day_of_week
src_ip         : extract: is_private_ip (boolean), /24 subnet
...
action         : convert to target label (BLOCK=1, ALLOW=0) — not a feature
```

---

## Step 7: Task 4 (BONUS) — Private IP detection

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Private IP detection")
print("=" * 60)

def is_private_ip(ip_str):
    parts = ip_str.split('.')
    if parts[0] == '10':
        return True
    if parts[0] == '192' and parts[1] == '168':
        return True
    if parts[0] == '172' and 16 <= int(parts[1]) <= 31:
        return True
    return False

raw_df['src_is_private'] = raw_df['src_ip'].apply(is_private_ip)
counts = raw_df['src_is_private'].value_counts()
print(f"Private source IPs: {counts.get(True, 0):3d} ({counts.get(True,0)/n*100:.0f}%)")
print(f"Public source IPs: {counts.get(False, 0):3d} ({counts.get(False,0)/n*100:.0f}%)")

print("\n--- Exercise 1 complete. Move to 02_numeric_feature_extraction.py ---")
```

```text
TASK 4 (BONUS) — Private IP detection

Private source IPs: 1413 (71%)
Public source IPs: 587 (29%)
```

---

## Your completed script

At this point your file contains all the working code. Compare it with the solution file [solution_why_raw_logs_fail.py](solution_why_raw_logs_fail.py) to check your work.

The solution builds the same 2,000-row log, so the first rows, the error message and the private IP counts match yours. It prints more detail: its Task 3 splits the numeric columns from the text ones before it prints the plan.

---

## Where next

- **Read the lecture:** [Exercise 1: Why Raw Logs Fail](lecture.md)
- **Solution script:** [solution_why_raw_logs_fail.py](solution_why_raw_logs_fail.py)
- **Next exercise:** [Numeric Feature Extraction](../2_numeric_feature_extraction/lecture.md)
- **Lesson index:** [Lesson 2.1: Feature Engineering](../README.md)
