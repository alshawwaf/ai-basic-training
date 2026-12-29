# Categorical Encoding

> Back to [Lesson 2.1: Feature Engineering](../README.md)

---

## What You Will Learn

- The difference between `LabelEncoder` and `OneHotEncoder`
- Why one-hot encoding is usually preferred for nominal categories
- What the "dummy variable trap" is and how to avoid it
- How to use `pd.get_dummies()` as a quick alternative

---

## Concept: LabelEncoder vs OneHotEncoder

**LabelEncoder** assigns an integer to each category:

```text
ICMP → 0, TCP → 1, UDP → 2
```

**Problem:** This implies an ordering (UDP > TCP > ICMP) and a distance (ICMP to UDP is "2 apart") that doesn't exist. A linear model will try to learn coefficients that treat 0, 1, 2 as a scale — leading to incorrect behaviour.

**OneHotEncoder** creates one binary column per category. The single `protocol` column expands into one column per category:

| Original `protocol` | `proto_TCP` | `proto_UDP` | `proto_ICMP` |
|:--------------------|:------------|:-----------:|:------------:|
| TCP                 | **1**       |      0      |      0       |
| UDP                 | 0           |    **1**    |      0       |
| ICMP                | 0           |      0      |    **1**     |
| TCP                 | **1**       |      0      |      0       |

One column becomes three. Each protocol now lives in its own dimension, with no implied ordering or distance between them.

Now there is no implied ordering. Each protocol is independent.

| Encoding         | Use when                                                                            |
|:-----------------|:------------------------------------------------------------------------------------|
| LabelEncoder     | Target variable (y), not features; or tree-based models (which don't use distances) |
| OneHotEncoder    | Linear models, neural networks, any model that uses distances                       |
| Ordinal encoding | Categories have a natural order (low/medium/high)                                   |

<div class="lecture-visual">
  <img src="/static/lecture_assets/fe_label_vs_onehot.png" alt="Side-by-side panels. Left panel 'LabelEncoder' in red shows a two-column table with protocol on the left and protocol_label on the right: TCP encoded as 1, UDP as 2, ICMP as 0. Italic caption beneath: model thinks TCP is halfway between ICMP and UDP. Right panel 'OneHotEncoder' in green shows a four-column table (protocol, proto_ICMP, proto_TCP, proto_UDP) where every row has exactly one cell highlighted in green. Italic caption beneath: each protocol gets its own flag column, no implied distance.">
  <div class="vis-caption">Same five protocol values, two encodings. LabelEncoder forces a fake order; OneHotEncoder gives each category its own dimension.</div>
</div>

> **Want to go deeper?** [One-hot encoding (Wikipedia)](https://en.wikipedia.org/wiki/One-hot)

---

## Concept: The Dummy Variable Trap

With one-hot encoding, the three protocol columns sum to exactly 1 for every row (`TCP + UDP + ICMP = 1`). This causes **perfect multicollinearity** in linear models — the model cannot distinguish the individual effect of each protocol.

The fix: drop one column (`drop='first'`). With two columns (TCP, UDP), the third (ICMP) is implied when both are 0.

**With `drop='first'` (ICMP dropped as the reference category)**

| Original `protocol` | `proto_TCP` | `proto_UDP` |                     What both 0s mean                     |
|:--------------------|:-----------:|:-----------:|:---------------------------------------------------------:|
| TCP                 |    **1**    |      0      |                             —                             |
| UDP                 |      0      |    **1**    |                             —                             |
| ICMP                |      0      |      0      | row falls back to the dropped reference → ICMP is implied |

<div class="lecture-visual">
  <img src="/static/lecture_assets/fe_dummy_trap.png" alt="Two side-by-side encoding tables. Left table 'Naive one-hot (3 columns)' shows proto_ICMP, proto_TCP, proto_UDP for three rows TCP/UDP/ICMP, with the ICMP row's proto_ICMP cell highlighted in red to show the redundancy. A green arrow labelled 'drop reference' points to the right table 'drop=first (2 columns)' which now has only proto_TCP and proto_UDP, where the ICMP row has 0 in both columns. Caption: if proto_TCP=0 and proto_UDP=0 the row must be ICMP.">
  <div class="vis-caption">The third column carries no new information. Dropping it removes perfect collinearity without losing any signal: ICMP becomes the implicit reference category.</div>
</div>

```python
# sklearn
ohe = OneHotEncoder(drop='first', sparse_output=False)

# pandas
pd.get_dummies(df['protocol'], drop_first=True)
```

**When does it matter?** For tree-based models (decision trees, random forests) it does not matter — they split on individual features and are not affected by multicollinearity. For a linear model without regularisation, drop one column. scikit-learn's `LogisticRegression` is regularised by default, so it also works with all three.

---

## Concept: Handling High-Cardinality Categoricals

`src_ip` might have thousands of unique values. One-hot encoding 1000 IPs creates 1000 columns, most of which have very few 1s. This is impractical. Instead:

- Keep only the top-N most frequent values as separate columns
- Group rare values into an "other" category
- Extract meaningful sub-features (subnet, is_private, etc.)

---

## What Each Task Asks You to Do

### Task 1: LabelEncoder on Protocol

Apply `LabelEncoder` to `raw_df['protocol']`. Print the mapping (class_ → integer). Explain in a comment why this would be problematic for a logistic regression.

### Task 2: OneHotEncoder on Protocol

Apply `OneHotEncoder(sparse_output=False, drop='first')` to `raw_df[['protocol']]`. Print the resulting column names and one encoded row per protocol.

### Task 3: pd.get_dummies Comparison

Use `pd.get_dummies(raw_df['protocol'], prefix='proto', drop_first=True)`. Verify it produces the same result as OneHotEncoder. Print one row per protocol.

### Task 4 (BONUS) — Encoding Comparison Demo

Fit a LogisticRegression with LabelEncoded protocol vs OneHotEncoded protocol. Compare test accuracy, and compare both with always answering ALLOW. See how much the encoding choice changes the score.

<div class="lecture-visual">
  <img src="/static/lecture_assets/fe_encoding_accuracy.png" alt="Bar chart with two bars on a test accuracy axis. Left bar in red labelled LabelEncoded reaches 0.755, right bar in green labelled OneHotEncoded reaches 0.807. A dashed grey line at 0.693 marks the score of always answering ALLOW. Title 'Same model, same features, only the encoding differs'. Caption beneath: difference in accuracy +0.052, one-hot wins for linear models.">
  <div class="vis-caption">The lab's own numbers. Only the encoding of <code>protocol</code> changes, and logistic regression gains about 5 points. Always answering ALLOW scores 0.693.</div>
</div>

---

## Expected Outputs

These lines come from a run of the solution script. `...` marks lines left out.

```text
TASK 1 — LabelEncoder on protocol

LabelEncoder mapping:
  ICMP -> 0
  TCP -> 1
  UDP -> 2

Problem: treats TCP (1) as halfway between ICMP (0) and UDP (2) — meaningless!
A logistic regression would learn a coefficient for this number,
implying 'distance' between protocols that does not exist.

TASK 2 — OneHotEncoder on protocol (drop first)

Feature names: ['protocol_TCP', 'protocol_UDP']
Dropped reference category: ICMP

One encoded row per protocol:
    protocol_TCP  protocol_UDP
0            1.0           0.0
6            0.0           1.0
19           0.0           0.0

TASK 3 — pd.get_dummies comparison

pd.get_dummies result (one row per protocol):
    proto_TCP  proto_UDP
0        True      False
6       False       True
19      False      False

Values match OneHotEncoder: True

TASK 4 (BONUS) — Encoding comparison demo

  LabelEncoded         accuracy: 0.755
  OneHotEncoded        accuracy: 0.807
  Always ALLOW         accuracy: 0.693

  Difference: +0.052  (OHE is better)
...
```

One-hot encoding scores about 5 points higher on the same rows. In this log the firewall blocks mostly ICMP (code 0) and UDP (code 2) and lets most TCP (code 1) through. One slope over 0, 1, 2 cannot describe that; two separate columns can.

---

## Common Mistakes

| Mistake                                               | Consequence                                  | Fix                                      |
|:------------------------------------------------------|:---------------------------------------------|:-----------------------------------------|
| Using LabelEncoder on features for linear models      | Implied numerical ordering corrupts training | Use OneHotEncoder for nominal features   |
| Forgetting `drop='first'`                             | Dummy variable trap — multicollinearity      | Drop one in unregularised linear models  |
| Fitting the encoder on test data                      | Data leakage                                 | Fit encoder on train set, transform both |
| Calling `get_dummies` on train and test separately    | Columns can differ, then `predict` fails     | `OneHotEncoder(handle_unknown='ignore')` |

---

## Where next

- **Do the lab:** [Lab 3: Categorical Encoding](handson.md)
- **Solution script:** [solution_categorical_encoding.py](solution_categorical_encoding.py)
- **Next exercise:** [Scaling and Validation](../4_scaling_and_validation/lecture.md)
- **Lesson index:** [Lesson 2.1: Feature Engineering](../README.md)
