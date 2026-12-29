# Feature Engineering

A model cannot read a log line. This lesson turns timestamps, addresses, byte counts and protocols into numbers that describe behaviour, then scales and validates them so any scikit-learn model can use them.

---

## Concept: Turning Raw Data into ML-Ready Features

Raw log data looks like this:

```text
2024-01-15 03:42:17 | 192.168.1.5 | 185.23.44.102:443 | 3421 bytes | TCP | 2.3s
```

A machine learning model can't learn from strings and timestamps. You need to **extract numerical features** that capture the signal:

```mermaid
flowchart LR
    A["Raw Log Line\ntimestamp, IPs,\nbytes, protocol"] --> B["Feature Engineering"]
    B --> C["Numerical Features\nhour_of_day: 3\nis_after_hours: 1\nbytes_per_sec: 1487\nunique_dests: 12\n..."]
    C --> D["ML Model\n(can now learn)"]

    style A fill:#f0ad4e,color:#000
    style D fill:#5cb85c,color:#fff
```

This transformation is called **feature engineering**, and it's often where the most value comes from in a real ML project.

---

## Types of Features to Extract from Security Logs

Assume you have loaded a week of firewall logs into a pandas DataFrame. Each row is one connection, with columns like `timestamp`, `src_ip`, `dest_ip`, `bytes`, `duration`, `protocol`, and `bytes_uploaded`. Here is how you derive useful features from that raw data:

### Time-based features

Attackers often exfiltrate data or run scans at off-hours. Extract when the connection happened:

```python
df['hour_of_day'] = df['timestamp'].dt.hour
df['is_after_hours'] = df['hour_of_day'].apply(lambda h: 1 if h < 6 or h > 22 else 0)
df['day_of_week'] = df['timestamp'].dt.dayofweek
```

### Aggregation features (per IP, per session)

A single connection looks innocent; the pattern across many connections reveals the attacker. Ask how each IP behaves in aggregate:

```python
# How many unique destinations did this IP contact in the same hour?
hour = df['timestamp'].dt.floor('h')
df['unique_dests_1h'] = df.groupby(['src_ip', hour])['dest_ip'].transform('nunique')
```

### Ratio features

Ratios compress two columns into one signal — bytes-per-second captures transfer speed regardless of connection duration:

```python
df['bytes_per_second'] = df['bytes'] / (df['duration'] + 0.001)
df['upload_ratio'] = df['bytes_uploaded'] / (df['bytes'] + 1)
```

### Categorical encoding

Models need numbers. Convert protocol strings to integers, or use one-hot encoding to avoid implying a false ordering:

```python
df['protocol_encoded'] = df['protocol'].map({'TCP': 0, 'UDP': 1, 'ICMP': 2})

# Or use one-hot encoding:
pd.get_dummies(df['protocol'], prefix='proto')
```

### Statistical features (per entity)

How unusual is this connection compared to this IP's own history? A z-score tells you how many standard deviations away from the norm it sits:

```python
df['bytes_zscore'] = (df['bytes'] - df.groupby('src_ip')['bytes'].transform('mean')) \
                   / (df.groupby('src_ip')['bytes'].transform('std').fillna(0) + 1)
```

---

## The Golden Rule

> **Every feature you add is a hypothesis about what makes an attack different from normal traffic.**

Be deliberate. Ask: *why would this feature help distinguish attacks from benign connections?*

Random feature addition can hurt model performance (curse of dimensionality).

---

## Feature Selection

After engineering features, you may have too many. Use these techniques to trim:

- **Correlation analysis** — remove features that are nearly identical to each other
- **Feature importance** from a tree model
- **Variance threshold** — drop features that barely vary

---

## What to Notice When You Run It

1. How the raw log data looks vs the engineered feature matrix
2. Which engineered features best separate blocked from allowed traffic. In lab 2, `port_risk_score` correlates with the label at 0.44, against 0.11 for the raw port number
3. How much each step adds to model accuracy. One-hot encoding lifts logistic regression from 0.755 to 0.807 (lab 3), engineered features lift the pipeline from 0.760 to 0.868, and scaling lifts KNN from 0.677 to 0.863 (lab 4)

The labs share one synthetic log of 2,000 connections. Always answering ALLOW scores 0.693 on its test rows, so read every accuracy against that.

---

## Workshop: Feature Engineering: From Raw Logs to ML Features

Raw firewall and NetFlow logs contain strings, IP addresses, timestamps, and protocol codes that sklearn cannot accept. In this workshop you will transform those raw logs into a numerical feature matrix suitable for ML: extracting behavioural metrics, encoding categorical columns, scaling, and validating the result.

Read each lecture, do its lab, then compare your script with the solution.

| # | Exercise | What it covers | Read | Do | Check |
|:--|:--|:--|:--|:--|:--|
| 1 | **Why Raw Logs Fail** | What raw logs look like and why sklearn can't use them | [Lecture](1_why_raw_logs_fail/lecture.md) | [Lab](1_why_raw_logs_fail/handson.md) | [Solution](1_why_raw_logs_fail/solution_why_raw_logs_fail.py) |
| 2 | **Numeric Feature Extraction** | Derive bytes_per_second, packet_rate, duration, port risk scores | [Lecture](2_numeric_feature_extraction/lecture.md) | [Lab](2_numeric_feature_extraction/handson.md) | [Solution](2_numeric_feature_extraction/solution_numeric_feature_extraction.py) |
| 3 | **Categorical Encoding** | One-hot encode protocol, LabelEncoder vs OneHotEncoder, dummy trap | [Lecture](3_categorical_encoding/lecture.md) | [Lab](3_categorical_encoding/handson.md) | [Solution](3_categorical_encoding/solution_categorical_encoding.py) |
| 4 | **Scaling and Validation** | StandardScaler, MinMaxScaler, fit on train only, validate intuition | [Lecture](4_scaling_and_validation/lecture.md) | [Lab](4_scaling_and_validation/handson.md) | [Solution](4_scaling_and_validation/solution_scaling_and_validation.py) |

### Run a solution

Start it in the main folder of the project, the one that holds `curriculum`:

```bash
python curriculum/stage2_intermediate/01_feature_engineering/1_why_raw_logs_fail/solution_why_raw_logs_fail.py
```

---

## Where next

- **Next lesson:** [Lesson 2.2: Random Forests](../02_random_forests/README.md)
- **Stage index:** [Stage 2: Intermediate ML](../README.md)
