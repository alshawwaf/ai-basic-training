# Lab -- Exercise 5: Threshold Tuning for Your Use Case

> Follow each step in order. Write the code into your script file as you go. By the final step you will have a complete, runnable Python script.

---

## Step 1: Create your script file

Create a new file called `05_threshold_tuning.py` in this folder.

---

## Step 2: Add the imports

Add these imports to the top of your file:

```python
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import precision_score, recall_score, f1_score
```

---

## Step 3: Set up the dataset

This code creates the data for this exercise. Attack traffic overlaps with benign traffic, and 20 of the 10,000 labels are wrong, as in real alert data. All five labs of this lesson use the same data. Add the code after the imports:

```python
np.random.seed(42)
n_benign, n_attack = 9_500, 500
benign_data = np.column_stack([
    np.random.normal(10, 3, n_benign),
    np.random.normal(5000, 1500, n_benign),
    np.random.poisson(3, n_benign)
])
attack_data = np.column_stack([
    np.random.normal(18, 6, n_attack),
    np.random.normal(2800, 1200, n_attack),
    np.random.poisson(8, n_attack)
])
X = np.vstack([benign_data, attack_data])
y = np.array([0]*n_benign + [1]*n_attack)
# 20 labels are wrong, as in real alert data: 10 benign events logged as attack, 10 attacks as benign
y[:10] = 1
y[-10:] = 0
idx = np.random.permutation(len(y))
X, y = X[idx], y[idx]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
scaler  = StandardScaler()
X_tr_sc = scaler.fit_transform(X_train)
X_te_sc = scaler.transform(X_test)
model   = LogisticRegression(max_iter=1000, random_state=42)
model.fit(X_tr_sc, y_train)
probs   = model.predict_proba(X_te_sc)[:, 1]   # P(attack) for each test sample
```

---

## Step 4: Build the Full Precision-Recall-Threshold Table

For each threshold in np.arange(0.05, 0.95, 0.05): - Compute precision, recall, F1, and number of alerts (y_pred.sum()) Print as a formatted table. Mark the row with the highest F1.

Add this to your file:

```python
print("=" * 60)
print("TASK 1 — Full precision-recall-threshold table")
print("=" * 60)
thresholds = np.arange(0.05, 0.95, 0.05)
results = []
for t in thresholds:
    y_pred = (probs >= t).astype(int)
    p = precision_score(y_test, y_pred, zero_division=0)
    r = recall_score(y_test, y_pred)
    f = f1_score(y_test, y_pred, zero_division=0)
    alerts = int(y_pred.sum())
    results.append({'threshold': t, 'precision': p, 'recall': r, 'f1': f, 'alerts': alerts})
results_df = pd.DataFrame(results)
best_f1_idx = results_df['f1'].idxmax()
print(f"{'Thresh':>6} {'Precision':>9} {'Recall':>7} {'F1':>7} {'Alerts':>7}")
print("-" * 45)
for i, row in results_df.iterrows():
    marker = " ← max F1" if i == best_f1_idx else ""
    print(f"{row['threshold']:>6.2f} {row['precision']:>9.3f} {row['recall']:>7.3f} "
          f"{row['f1']:>7.3f} {int(row['alerts']):>7}{marker}")
```

Run your file. You should see:

```text
Thresh Precision  Recall      F1  Alerts
---------------------------------------------
  0.05     0.475   0.950   0.633     200
  0.10     0.617   0.920   0.739     149
  0.15     0.677   0.880   0.765     130
  0.20     0.717   0.860   0.782     120
  0.25     0.785   0.840   0.812     107
  0.30     0.806   0.830   0.818     103
  0.35     0.827   0.810   0.818      98
  0.40     0.859   0.790   0.823      92
  0.45     0.907   0.780   0.839      86
  0.50     0.928   0.770   0.842      83 ← max F1
  0.55     0.927   0.760   0.835      82
  0.60     0.938   0.760   0.840      81
  0.65     0.936   0.730   0.820      78
  0.70     0.947   0.720   0.818      76
  0.75     0.945   0.690   0.798      73
  0.80     0.955   0.640   0.766      67
  0.85     0.969   0.630   0.764      65
  0.90     0.984   0.600   0.745      61
```

Read the table from top to bottom. Precision climbs from 0.475 to 0.984, recall falls from 0.950 to 0.600, and the number of alerts drops from 200 to 61. Small steps back in precision, such as 0.947 to 0.945, are normal: one alert more or less changes the ratio.

---

## Step 5: Scenario A: Maximum Coverage (Recall >= 0.95)

Scan down from 0.90 and stop at the HIGHEST threshold where recall >= 0.95. Print the threshold, precision, recall, and the daily alert count (scale: test has 2000 samples; assume 10,000 events/day → multiply by 5).

```python
print("\n" + "=" * 60)
print("TASK 2 — Scenario A: Catch all attacks (recall >= 0.95)")
print("=" * 60)
scenario_a_thresh = scenario_a_p = scenario_a_r = None   # stay None if no threshold reaches the target
for t in np.arange(0.9, 0.0, -0.01):
    y_pred = (probs >= t).astype(int)
    r = recall_score(y_test, y_pred)
    if r >= 0.95:
        p = precision_score(y_test, y_pred, zero_division=0)
        alerts_test  = int(y_pred.sum())
        alerts_daily = alerts_test * 5   # scale to 10,000 events/day
        print(f"Threshold:         {t:.2f}")
        print(f"Recall:            {r:.3f}")
        print(f"Precision:         {p:.3f}")
        print(f"Test alerts:       {alerts_test} / {len(y_test)}")
        print(f"Estimated daily alerts: {alerts_daily}")
        scenario_a_thresh = t
        scenario_a_p, scenario_a_r = p, r
        break
if scenario_a_thresh is None:
    print("No threshold reaches a recall of 0.95 on this data. Lower the target, for example to 0.90.")
```

```text
Threshold:         0.05
Recall:            0.950
Precision:         0.475
Test alerts:       200 / 2000
Estimated daily alerts: 1000
```

---

## Step 6: Scenario B: High Fidelity (Precision >= 0.95)

Find the LOWEST threshold where precision >= 0.95. Print the threshold, precision, recall, and daily alert count.

```python
print("\n" + "=" * 60)
print("TASK 3 — Scenario B: Trusted alerts only (precision >= 0.95)")
print("=" * 60)
scenario_b_thresh = scenario_b_p = scenario_b_r = None   # stay None if no threshold reaches the target
for t in np.arange(0.0, 0.95, 0.01):
    y_pred = (probs >= t).astype(int)
    p = precision_score(y_test, y_pred, zero_division=0)
    if p >= 0.95:
        r = recall_score(y_test, y_pred)
        alerts_test  = int(y_pred.sum())
        alerts_daily = alerts_test * 5
        print(f"Threshold:         {t:.2f}")
        print(f"Precision:         {p:.3f}")
        print(f"Recall:            {r:.3f}")
        print(f"Test alerts:       {alerts_test} / {len(y_test)}")
        print(f"Estimated daily alerts: {alerts_daily}")
        scenario_b_thresh = t
        scenario_b_p, scenario_b_r = p, r
        break
if scenario_b_thresh is None:
    print("No threshold reaches a precision of 0.95 on this data. Lower the target, for example to 0.90.")
```

```text
Threshold:         0.79
Precision:         0.957
Recall:            0.670
Test alerts:       70 / 2000
Estimated daily alerts: 350
```

> **The two goals pull the threshold apart:** Scenario A needs a low threshold (0.05) and sends 1,000 alerts a day to the analysts. Scenario B needs a high one (0.79) and sends 350. The price of the quiet queue is recall: it falls from 0.950 to 0.670.

If you change the random seed, your numbers will move, and some draws miss a target. On 9 of 62 seeds no threshold reached a recall of 0.95: a few events labelled as attacks look exactly like benign traffic. On 2 of 62 no threshold reached a precision of 0.95: a few events labelled as benign, most of them attacks with a wrong label, score as high as the clearest attacks. Step 5 or step 6 then tells you so, and step 7 leaves that scenario out. With a target of 0.90 both scenarios found a threshold on all 62 seeds.

---

## Step 7: TASK 4 (BONUS) — Stakeholder Report

For both thresholds, print a human-readable paragraph describing the tradeoff in business terms (attacks per day, false alarms per day, analyst hours at 5 minutes per alert review).

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Stakeholder report")
print("=" * 60)
print("\n--- Exercise 5 complete. Lesson 1.5 workshop done! ---")
print("--- Stage 1 complete! Next: stage2_intermediate/ ---")
daily_attacks = 500    # 5% of 10,000
mins_per_alert = 5
for label, thresh, p, r in [
    ("Scenario A (Catch All)", scenario_a_thresh, scenario_a_p, scenario_a_r),
    ("Scenario B (Trusted Alerts)", scenario_b_thresh, scenario_b_p, scenario_b_r),
]:
    if thresh is None:
        print(f"\n{label}: no threshold reached the target, nothing to report.")
        continue
    caught_per_day     = round(r * daily_attacks)
    missed_per_day     = daily_attacks - caught_per_day
    alerts_per_day     = round(caught_per_day / p) if p > 0 else 0
    false_alarms_day   = alerts_per_day - caught_per_day
    analyst_hours_day  = alerts_per_day * mins_per_alert / 60
    print(f"\n{label} (threshold={thresh:.2f}):")
    print(f"  Attacks caught per day:     {caught_per_day} / {daily_attacks}")
    print(f"  Attacks missed per day:     {missed_per_day}")
    print(f"  False alarms per day:       {false_alarms_day}")
    print(f"  Total analyst reviews/day:  {alerts_per_day}")
    print(f"  Estimated analyst time:     {analyst_hours_day:.1f} hours/day")
```

```text
Scenario A (Catch All) (threshold=0.05):
  Attacks caught per day:     475 / 500
  Attacks missed per day:     25
  False alarms per day:       525
  Total analyst reviews/day:  1000
  Estimated analyst time:     83.3 hours/day

Scenario B (Trusted Alerts) (threshold=0.79):
  Attacks caught per day:     335 / 500
  Attacks missed per day:     165
  False alarms per day:       15
  Total analyst reviews/day:  350
  Estimated analyst time:     29.2 hours/day
```

Going from scenario B to scenario A catches 140 more attacks a day (475 against 335). It costs 510 more false alarms and 54 more hours of review.

---

## Your completed script

At this point your file contains all the working code. Compare it against the matching solution file [solution_threshold_tuning.py](solution_threshold_tuning.py) if anything looks different.

---

## Where next

- **Read the lecture:** [Exercise 5: Threshold Tuning for Your Use Case](lecture.md)
- **Solution script:** [solution_threshold_tuning.py](solution_threshold_tuning.py)
- **Stage project:** [phishing_detector.py](../../project/phishing_detector.py)
- **Lesson index:** [Lesson 1.5: Model Evaluation](../README.md)
