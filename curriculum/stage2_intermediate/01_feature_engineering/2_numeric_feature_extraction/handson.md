# Lab: Parse Hidden Numbers

You turn text and raw counts into features that describe behaviour, add your knowledge of ports and working hours, and measure what each column is worth. You need about 20 minutes and the file `firewall_log.py` from the lab The Raw Log.

## Step 1: Parse the duration (Task 1)

Create `02_numeric_feature_extraction.py` next to `firewall_log.py`. Cut the `s` off, convert to a number, then divide the bytes by the seconds.

```python
import numpy as np
import pandas as pd
from firewall_log import raw_df

raw_df['duration'] = raw_df['duration_str'].str.rstrip('s').astype(float)
raw_df['bytes_per_second'] = np.where(
    raw_df['duration'] > 0, raw_df['bytes_sent'] / raw_df['duration'], 0)

bps = raw_df['bytes_per_second']
print(raw_df[['duration_str', 'duration', 'bytes_per_second']].head(3))
print(f"mean {bps.mean():.1f}, max {bps.max():.1f}, min {bps.min():.1f}")
```

```text
mean 5298.5, max 89626.8, min 0.0
```

`np.where` matters here: four connections lasted 0.0 seconds. Replace it with a plain division and the maximum becomes `inf`, which would stop a model later on. With `np.where` these four rows get 0, and that is the minimum you see.

## Step 2: Rate and direction (Task 2)

```python
raw_df['packet_rate'] = np.where(
    raw_df['duration'] > 0, raw_df['packets'] / raw_df['duration'], 0)
raw_df['bytes_ratio'] = raw_df['bytes_sent'] / (raw_df['bytes_received'] + 1)

for col in ['packet_rate', 'bytes_ratio']:
    print(f"{col}: mean {raw_df[col].mean():.2f}, max {raw_df[col].max():.2f}")
print(raw_df.nlargest(3, 'packet_rate')[['packets', 'duration', 'packet_rate']])
```

```text
packet_rate: mean 15.65, max 200.00
bytes_ratio: mean 1.25, max 14.22
```

Look at the three rows below these lines. 200 packets per second sounds like a flood, but each row has two packets in 0.01 seconds. Always read the rows behind a maximum.

## Step 3: Score the ports (Task 3)

The dictionary holds what you know about each port. Every other port gets 3 below 1024 and 1 above.

```python
port_risk_map = {80: 1, 443: 1, 53: 2, 8080: 2, 22: 3, 21: 4, 3389: 5}

def port_to_risk(port):
    return port_risk_map.get(port, 3 if port < 1024 else 1)

raw_df['port_risk_score'] = raw_df['dst_port'].apply(port_to_risk)
print(raw_df['port_risk_score'].value_counts().sort_index())
```

```text
1    1174
2     419
3     223
5     184
```

Score 4 is missing because nobody uses FTP in this log.

## Step 4: Working hours (bonus, Task 4)

`dayofweek` counts from 0 for Monday, so 5 and 6 are the weekend.

```python
ts = pd.to_datetime(raw_df['timestamp'])
raw_df['hour_of_day'] = ts.dt.hour
raw_df['day_of_week'] = ts.dt.dayofweek
raw_df['is_business_hours'] = (
    raw_df['hour_of_day'].between(9, 17) & (raw_df['day_of_week'] < 5)
).astype(int)

print(raw_df['is_business_hours'].value_counts())
print(raw_df.groupby('is_business_hours')['bytes_per_second'].mean().round(1))
```

You get 540 connections in working hours and 1,460 outside them. Their average speeds are 4,700.0 and 5,519.8 bytes per second.

## Step 5: What is each column worth?

Compare the raw columns with the ones you made. A value near 0 means that the column does not move with the label.

```python
is_block = (raw_df['action'] == 'BLOCK').astype(int)
raw_cols = ['bytes_sent', 'bytes_received', 'packets', 'dst_port']
new_cols = ['bytes_per_second', 'packet_rate', 'bytes_ratio', 'port_risk_score']
for col in raw_cols + new_cols:
    print(f"{col:<18} {raw_df[col].corr(is_block):.2f}")
```

```text
bytes_sent         0.17
bytes_received     -0.04
packets            0.24
dst_port           0.11
bytes_per_second   0.32
packet_rate        0.30
bytes_ratio        0.35
port_risk_score    0.44
```

All four new columns beat all four raw ones. The port shows it best: the same column rises from 0.11 to 0.44 once it carries what you know.

## Check your work

The solution uses the same formulas, so its means, maximums and correlations match yours. It prints a little more text around them.
