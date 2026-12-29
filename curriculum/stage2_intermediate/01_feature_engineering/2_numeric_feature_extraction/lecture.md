# Numeric Feature Extraction

> Back to [Lesson 2.1: Feature Engineering](../README.md)

---

## What You Will Learn

- How to derive `bytes_per_second` and `packet_rate` from raw bytes and duration
- How to create a `port_risk_score` based on security knowledge
- Why derived features often outperform raw fields
- How to validate that derived features make intuitive sense

---

## Concept: Derived Features

Raw numeric fields like `bytes_sent` and `duration` are useful, but their *combination* is often more informative:

| Raw fields | Derived feature | Why it's better |
|:--|:--|:--|
| `bytes_sent`, `duration` | `bytes_per_second` | Normalises volume by time; exfil at 1KB/s for 10 hours looks very different from 10KB in 1 second |
| `packets`, `duration` | `packet_rate` | Identifies SYN floods (very high packet rate, short duration) |
| `bytes_sent`, `bytes_received` | `bytes_ratio` | Asymmetric connections (much more sent than received) suggest upload/exfil |
| `bytes_sent`, `packets` | `bytes_per_packet` | Large bytes/packet = file transfer; small = control traffic |

**From raw fields to derived features**

| Derived feature | Formula | Worked example | Result |
|:--|:--|:--|:--|
| `bytes_per_second` | `bytes_sent / duration` | `14580 / 2.3` | **6339** |
| `packet_rate` | `packets / duration` | `12 / 2.3` | **5.2** |
| `bytes_ratio` | `bytes_sent / (bytes_received + 1)` | `14580 / (820 + 1)` | **17.8** |

The `+1` in `bytes_ratio` is a guard against division by zero when a connection received nothing back.

<div class="lecture-visual">
  <img src="/static/lecture_assets/fe_derived_features.png" alt="Three coloured cards side by side, worked on row 0 of the lab raw_df. Cyan card 'bytes_per_second = bytes_sent / duration': 1758 / 0.94 = 1,870 B/s. Violet card 'packet_rate = packets / duration': 7 / 0.94 = 7.45 packets per second. Orange card 'bytes_ratio = bytes_sent / (bytes_received + 1)': 1758 / (615 + 1) = 2.85. Each card has an italic intuition line beneath: huge spikes flag exfil bursts, very high rate means SYN flood/scan, ratio greater than 1 means more upload than download.">
  <div class="vis-caption">The three derived features computed on the very first row of the lab's <code>raw_df</code>. Each formula is one line of pandas. The value comes from combining two raw columns.</div>
</div>

> **Want to go deeper?** [Feature engineering (Wikipedia)](https://en.wikipedia.org/wiki/Feature_engineering)

---

## Concept: Port Risk Scores

Instead of using raw port numbers as features (which have no natural numerical ordering — port 443 is not "more" than port 80 in any meaningful ML sense), we encode security knowledge as a risk score:

| Port(s) | Risk | Rationale |
|:--|:--|:--|
| **80, 443** | 1 | Standard HTTP/HTTPS, normal |
| **53** | 2 | DNS, watch for DNS tunnelling |
| **8080** | 2 | Alternate HTTP, proxies and admin panels |
| **22** | 3 | SSH, legitimate but targeted |
| **3389** | 5 | RDP, frequently exploited |
| **21** | 4 | FTP, sends credentials in clear |
| **Ports < 1024 (other)** | 3 | Well-known, potentially dangerous |
| **Ports >= 1024 (other)** | 1 | Registered or ephemeral, low score by default |

**Mapping raw port numbers to a risk score**

| Raw `dst_port` | Mapped risk | Interpretation |
|:--|:--|:--|
| **443** | 1 | standard HTTPS, normal |
| **3389** | 5 | RDP, high-risk, frequently exploited |
| **51234** | 1 | ephemeral port, low score by default |

Port numbers themselves have no meaningful ordering — `3389` is not "more" than `443` in any sense the model can use. The lookup table is how we *inject security knowledge* into the feature space, so the model doesn't have to learn that RDP is risky from scratch.

<div class="lecture-visual">
  <img src="/static/lecture_assets/fe_port_risk_table.png" alt="Lookup table mapping seven common destination ports to a risk score. Header row dst_port, service, risk score, why. Rows: 80 HTTP score 1 cyan badge, 443 HTTPS score 1 cyan, 53 DNS score 2 light cyan, 8080 alternate HTTP score 2 light cyan, 22 SSH score 3 orange, 21 FTP score 4 deep orange, 3389 RDP score 5 red. Each row also includes a one-line rationale.">
  <div class="vis-caption">The lookup table the lab uses. The cyan-to-red badge colour follows the risk: standard web traffic on the safe end, RDP on the dangerous end.</div>
</div>

This embeds domain knowledge into the feature space — the model does not need to learn port semantics from scratch.

---

## Concept: Time-Based Features

Timestamps can be decomposed into:

- `hour_of_day` — attacks often happen at night (off-hours) or during business hours (blend in)
- `day_of_week` — weekend activity from usually-offline machines is suspicious
- `is_business_hours` — binary flag for 09:00–17:59 Monday–Friday

```python
df['hour'] = pd.to_datetime(df['timestamp']).dt.hour
df['day_of_week'] = pd.to_datetime(df['timestamp']).dt.dayofweek
```

<div class="lecture-visual">
  <img src="/static/lecture_assets/fe_business_hours.png" alt="Two-panel bar chart from the lab raw_df. Left panel: 540 connections in business hours (cyan) versus 1,460 off hours (orange). Right panel: mean bytes_per_second for the two windows, 4,700 in business hours and 5,520 off hours.">
  <div class="vis-caption">The same 2,000 connections split by <code>is_business_hours</code>. Off-hours traffic moves about 17% faster on average, because a larger share of it is hostile.</div>
</div>

---

## What Each Task Asks You to Do

### Task 1: Parse Duration and Compute bytes_per_second

Strip the "s" suffix from `duration_str` and convert to float. Derive `bytes_per_second = bytes_sent / duration`. Handle division by zero (set to 0 if duration=0).

### Task 2: Derive packet_rate and bytes_ratio

Compute `packet_rate = packets / duration` and `bytes_ratio = bytes_sent / (bytes_received + 1)` (add 1 to avoid division by zero). Print summary statistics for both.

### Task 3: Create port_risk_score

Map each `dst_port` value to a risk score using the table above. Print the distribution of risk scores.

### Task 4 (BONUS) — Extract Timestamp Features

Parse the `timestamp` column into `hour_of_day`, `day_of_week`, and `is_business_hours`. Print the mean bytes_per_second during business hours vs off-hours. Then print how strongly each raw and derived column correlates with `BLOCK`.

---

## Expected Outputs

These lines come from a run of the solution script. `...` marks lines left out.

```text
TASK 1 — Parse duration and compute bytes_per_second

Sample of duration (raw -> parsed):
  raw: '0.94s'  ->  float: 0.94
  raw: '0.81s'  ->  float: 0.81
  raw: '0.39s'  ->  float: 0.39

bytes_per_second stats:
  mean:  5298.5
  max:   89626.8
  min:   0.0

TASK 2 — Derive packet_rate and bytes_ratio

packet_rate stats:
  mean: 15.65 packets/sec
  max:  200.00  <- suspicious if very high (SYN flood indicator)
  min:  0.00

bytes_ratio stats (sent / received):
  mean: 1.25
  max:  14.22  <- sent much more than received (potential upload/exfil)
  min:  0.0431

TASK 3 — Create port_risk_score

Port risk score distribution:
  port_risk_score=1 (standard HTTP/HTTPS): 1174 connections
  port_risk_score=2 (DNS and 8080): 419 connections
  port_risk_score=3 (SSH/well-known): 223 connections
  port_risk_score=5 (RDP): 184 connections

TASK 4 (BONUS) — Extract timestamp features

Business hours connections: 540
Off-hours connections:      1460

Mean bytes_per_second:
  Business hours: 4700.0
  Off-hours:      5519.8

...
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

Every derived feature correlates with `BLOCK` more strongly than every raw field in the list. The clearest case is the port: 0.11 as a raw number, 0.44 as a risk score.

---

## Common Mistakes

| Mistake                                      | Consequence                          | Fix                                                |
|:---------------------------------------------|:-------------------------------------|:---------------------------------------------------|
| Forgetting to handle zero duration           | `inf` values; scaler and model stop  | Use `np.where(duration > 0, bytes/duration, 0)`    |
| Using raw port numbers as features           | Model treats 443 as "bigger" than 80 | Use port risk scores or one-hot encode top-N ports |
| Including the target (`action`) as a feature | Label leakage                        | Drop target from feature matrix                    |
| Not validating derived features              | Silent bugs                          | Print `.describe()` and check ranges make sense    |

---

## Where next

- **Do the lab:** [Lab 2: Numeric Feature Extraction](handson.md)
- **Solution script:** [solution_numeric_feature_extraction.py](solution_numeric_feature_extraction.py)
- **Next exercise:** [Categorical Encoding](../3_categorical_encoding/lecture.md)
- **Lesson index:** [Lesson 2.1: Feature Engineering](../README.md)
