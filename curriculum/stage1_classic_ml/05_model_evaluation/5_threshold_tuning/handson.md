# Threshold Tuning

You print what every threshold gives you, find the right one for two opposite goals, and turn the result into a report for a manager. Work from top to bottom in one file, `05_threshold_tuning.py`.

## Rebuild the data and the model

```python
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import precision_score, recall_score, f1_score
```

The events are the same as in the lab The Baseline to Beat. If you have that file, copy its data part.

```python
np.random.seed(42)
n_benign, n_attack = 9_500, 500
# features: connection rate, bytes, number of ports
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
y = np.array([0]*n_benign + [1]*n_attack)   # 0 = benign, 1 = attack
y[:10] = 1     # 10 benign events with the wrong label "attack"
y[-10:] = 0    # 10 attacks with the wrong label "benign"
idx = np.random.permutation(len(y))         # shuffle the rows
X, y = X[idx], y[idx]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
```

```python
scaler  = StandardScaler()
X_tr_sc = scaler.fit_transform(X_train)
X_te_sc = scaler.transform(X_test)
model   = LogisticRegression(max_iter=1000, random_state=42)
model.fit(X_tr_sc, y_train)
probs   = model.predict_proba(X_te_sc)[:, 1]   # P(attack) for each test event
```

## Print the whole table

```python
print("=" * 60)
print("TASK 1 — Full precision-recall-threshold table")
print("=" * 60)
results = []
for t in np.arange(0.05, 0.95, 0.05):
    y_pred = (probs >= t).astype(int)
    results.append({'threshold': t,
                    'precision': precision_score(y_test, y_pred, zero_division=0),
                    'recall': recall_score(y_test, y_pred),
                    'f1': f1_score(y_test, y_pred, zero_division=0),
                    'alerts': int(y_pred.sum())})
results_df = pd.DataFrame(results)
best_f1_idx = results_df['f1'].idxmax()
print(f"{'Thresh':>6} {'Precision':>9} {'Recall':>7} {'F1':>7} {'Alerts':>7}")
print("-" * 45)
for i, row in results_df.iterrows():
    marker = " ← max F1" if i == best_f1_idx else ""
    print(f"{row['threshold']:>6.2f} {row['precision']:>9.3f} "
          f"{row['recall']:>7.3f} {row['f1']:>7.3f} "
          f"{int(row['alerts']):>7}{marker}")
```

You get 18 rows. These are five of them:

```text
Thresh Precision  Recall      F1  Alerts
---------------------------------------------
  0.05     0.475   0.950   0.633     200
  0.20     0.717   0.860   0.782     120
  0.50     0.928   0.770   0.842      83 ← max F1
  0.70     0.947   0.720   0.818      76
  0.90     0.984   0.600   0.745      61
```

From top to bottom precision climbs, recall falls and the queue shrinks from 200 to 61 alerts. The mark for the best F1 is only a hint. F1 does not know what a missed attack costs your customer.

## Goal A: miss at most 5 in 100

Start high and go down. The first threshold that reaches the goal has the fewest false alarms. The test set has 2,000 events, so times 5 gives a day of 10,000.

```python
print("\n" + "=" * 60)
print("TASK 2 — Scenario A: Catch all attacks (recall >= 0.95)")
print("=" * 60)
def show(t, p, r, alerts):
    print(f"Threshold:         {t:.2f}")
    print(f"Precision:         {p:.3f}")
    print(f"Recall:            {r:.3f}")
    print(f"Test alerts:       {alerts} / {len(y_test)}")
    print(f"Estimated daily alerts: {alerts * 5}")

goal_a = None                      # stays None if no threshold is good enough
for t in np.arange(0.9, 0.0, -0.01):
    y_pred = (probs >= t).astype(int)
    r = recall_score(y_test, y_pred)
    if r >= 0.95:
        p = precision_score(y_test, y_pred, zero_division=0)
        goal_a = (t, p, r)
        show(t, p, r, int(y_pred.sum()))
        break
```

```text
Threshold:         0.05
Precision:         0.475
Recall:            0.950
Test alerts:       200 / 2000
Estimated daily alerts: 1000
```

## Goal B: 95 of 100 alerts are real

Now start low and go up. The first hit catches the most attacks, because every higher threshold can only lose some.

```python
print("\n" + "=" * 60)
print("TASK 3 — Scenario B: Trusted alerts only (precision >= 0.95)")
print("=" * 60)
goal_b = None
for t in np.arange(0.0, 0.95, 0.01):
    y_pred = (probs >= t).astype(int)
    p = precision_score(y_test, y_pred, zero_division=0)
    if p >= 0.95:
        r = recall_score(y_test, y_pred)
        goal_b = (t, p, r)
        show(t, p, r, int(y_pred.sum()))
        break
```

```text
Threshold:         0.79
Precision:         0.957
Recall:            0.670
Test alerts:       70 / 2000
Estimated daily alerts: 350
```

With another random seed your numbers will move. On 9 of 62 seeds we tried, no threshold reached goal A, and on 2 of 62 none reached goal B. That is why the code allows for `None`. In a project you then lower the goal, for example to 0.90.

## Bonus: write the report

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Stakeholder report")
print("=" * 60)
daily_attacks = 500        # 5% of 10,000 events
mins_per_alert = 5
for label, goal in [("Scenario A (Catch All)", goal_a),
                    ("Scenario B (Trusted Alerts)", goal_b)]:
    if goal is None:
        print(f"\n{label}: no threshold reached the target.")
        continue
    t, p, r = goal
    caught = round(r * daily_attacks)
    alerts = round(caught / p)
    print(f"\n{label} (threshold={t:.2f}):")
    print(f"  Attacks caught per day:     {caught} / {daily_attacks}")
    print(f"  Attacks missed per day:     {daily_attacks - caught}")
    print(f"  False alarms per day:       {alerts - caught}")
    print(f"  Total analyst reviews/day:  {alerts}")
    print(f"  Estimated analyst time:     {alerts*mins_per_alert/60:.1f} hours/day")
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

From B to A you catch 140 more attacks a day and pay with 510 more false alarms and 54 hours of review.

## Try it yourself

Say that a missed attack costs as much as 10 false alarms. Loop over the thresholds from 0.01 to 0.99, add up `10 * missed + false_alarms`, and print the cheapest one. You should find 0.08.

The solution file reaches the same results. It writes the lines of `show` out twice instead of using a function.
