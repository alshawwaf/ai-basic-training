# Lab — Exercise 2: Numeric Feature Extraction

> Follow each step in order. Write the code into your script file as you go. By the final step you will have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `02_numeric_feature_extraction.py` in this folder.

---

## Step 2: Add the imports

Add these imports to the top of your file:

```python
import numpy as np
import pandas as pd
```

---

## Step 3: Generate the raw log and create feat_df

Add this data-generation block. Do not modify it — all tasks build on top of it.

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
feat_df = pd.DataFrame()
```

---

## Step 4: Task 1: Parse duration and compute bytes_per_second

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — Parse duration, compute bytes_per_second")
print("=" * 60)

feat_df['duration'] = raw_df['duration_str'].str.replace('s', '').astype(float)
feat_df['bytes_per_second'] = np.where(
    feat_df['duration'] > 0,
    raw_df['bytes_sent'] / feat_df['duration'],
    0
)
sample = raw_df[['duration_str', 'bytes_sent']].copy()
sample['duration_parsed'] = feat_df['duration']
sample['bytes_per_second'] = feat_df['bytes_per_second']
print(sample.head().to_string(index=False))
print("\nbytes_per_second stats:")
print(feat_df['bytes_per_second'].describe().round(1))
```

Run your file. You should see:

```text
TASK 1 — Parse duration, compute bytes_per_second

duration_str  bytes_sent  duration_parsed  bytes_per_second
       0.94s        1758             0.94       1870.212766
...
bytes_per_second stats:
...
mean      5298.5
...
max      89626.8
...
```

---

## Step 5: Task 2: Derive packet_rate and bytes_ratio

```python
print("\n" + "=" * 60)
print("TASK 2 — packet_rate and bytes_ratio")
print("=" * 60)

feat_df['packet_rate'] = np.where(
    feat_df['duration'] > 0,
    raw_df['packets'] / feat_df['duration'],
    0
)
feat_df['bytes_ratio'] = raw_df['bytes_sent'] / (raw_df['bytes_received'] + 1)
print("packet_rate stats:")
print(feat_df['packet_rate'].describe().round(2))
print("\nbytes_ratio stats (sent / received):")
print(feat_df['bytes_ratio'].describe().round(2))

# packet_rate — high values (>50) may indicate SYN flood
# bytes_ratio — high values (>10) may indicate data exfiltration
```

```text
TASK 2 — packet_rate and bytes_ratio

packet_rate stats:
...
mean       15.65
...
max       200.00
...
bytes_ratio stats (sent / received):
...
mean        1.25
...
max        14.22
...
```

---

## Step 6: Task 3: Create port_risk_score

```python
print("\n" + "=" * 60)
print("TASK 3 — Port risk score")
print("=" * 60)

port_risk_map = {80: 1, 443: 1, 53: 2, 8080: 2, 22: 3, 21: 4, 3389: 5}
# Ports outside the map: 3 below 1024, otherwise 1, as in the lecture's table
feat_df['port_risk_score'] = raw_df['dst_port'].apply(lambda p: port_risk_map.get(p, 3 if p < 1024 else 1))
print("port_risk_score distribution:")
for score, count in feat_df['port_risk_score'].value_counts().sort_index().items():
    print(f" Risk={score}: {count:3d} connections")
```

```text
TASK 3 — Port risk score

port_risk_score distribution:
 Risk=1: 1174 connections
 Risk=2: 419 connections
 Risk=3: 223 connections
 Risk=5: 184 connections
```

---

## Step 7: Task 4 (BONUS) — Extract timestamp features

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Timestamp features")
print("=" * 60)

dt = pd.to_datetime(raw_df['timestamp'])
feat_df['hour_of_day'] = dt.dt.hour
feat_df['day_of_week'] = dt.dt.dayofweek
feat_df['is_biz_hours'] = ((feat_df['hour_of_day'].between(9, 17)) &
                            (feat_df['day_of_week'] <= 4)).astype(int)
biz = feat_df[feat_df['is_biz_hours']==1]['bytes_per_second'].mean()
off_hrs = feat_df[feat_df['is_biz_hours']==0]['bytes_per_second'].mean()
print(f"Mean bytes/sec during business hours: {biz:.0f}")
print(f"Mean bytes/sec off hours: {off_hrs:.0f}")
print(f"(Higher off-hours activity may indicate malicious behaviour)")

# Which columns move with the label? Raw fields first, then derived ones
is_block = (raw_df['action'] == 'BLOCK').astype(int)
print("\nCorrelation with BLOCK:")
for col in ['bytes_sent', 'bytes_received', 'packets', 'dst_port']:
    print(f" raw     {col:18s} {raw_df[col].corr(is_block):.2f}")
for col in ['bytes_per_second', 'packet_rate', 'bytes_ratio', 'port_risk_score']:
    print(f" derived {col:18s} {feat_df[col].corr(is_block):.2f}")

print("\n--- Exercise 2 complete. Move to 03_categorical_encoding.py ---")
```

```text
TASK 4 (BONUS) — Timestamp features

Mean bytes/sec during business hours: 4700
Mean bytes/sec off hours: 5520
(Higher off-hours activity may indicate malicious behaviour)

Correlation with BLOCK:
 raw     bytes_sent         0.17
 raw     bytes_received     -0.04
 raw     packets            0.24
 raw     dst_port           0.11
 derived bytes_per_second   0.32
 derived packet_rate        0.30
 derived bytes_ratio        0.35
 derived port_risk_score    0.44
```

A correlation runs from -1 to 1, and 0 means no straight-line link with the label. Every derived feature scores higher than every raw field in the list. `dst_port` reaches 0.11 as a plain number and 0.44 once you turn it into a risk score: same column, plus what you know about ports.

---

## Your completed script

At this point your file contains all the working code. Compare it with the solution file [solution_numeric_feature_extraction.py](solution_numeric_feature_extraction.py) to check your work.

The solution builds the same 2,000-row log and uses the same formulas for `duration`, `bytes_per_second`, `packet_rate`, `bytes_ratio` and `port_risk_score`, so its means, maximums and correlations match yours.

---

## Where next

- **Read the lecture:** [Exercise 2: Numeric Feature Extraction](lecture.md)
- **Solution script:** [solution_numeric_feature_extraction.py](solution_numeric_feature_extraction.py)
- **Next exercise:** [Categorical Encoding](../3_categorical_encoding/lecture.md)
- **Lesson index:** [Lesson 2.1: Feature Engineering](../README.md)
