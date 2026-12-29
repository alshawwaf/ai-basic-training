# Threshold Tuning for Your Use Case

> Back to [Lesson 1.5: Model Evaluation](../README.md)

---

## What You Will Learn

- How changing the decision threshold shifts precision and recall simultaneously
- How to pick a threshold for two opposite operational goals
- How to summarise the complete precision-recall-threshold tradeoff in a table
- How to communicate threshold decisions to stakeholders

---

## Concept: The Operational Decision

> **Want to go deeper?** [Precision and recall — Wikipedia](https://en.wikipedia.org/wiki/Precision_and_recall)

Once you have selected a model, you still have one more decision: what threshold to use for deployment. This is not a technical question — it is a business question:

> What is the cost of a missed attack vs the cost of a false alarm in your environment?

In a large enterprise SOC with hundreds of analysts, a high false-positive rate might be manageable. In a small team of 3, analyst fatigue quickly leads to analysts ignoring alerts entirely — making even a "good" model useless.

---

## Concept: Two Scenarios

**Scenario A — Maximum Coverage ("Catch All Attacks")**

- Goal: Miss as few attacks as possible
- Accept: Higher false alarm rate
- Choose: Lower threshold (0.05 in the lab)
- Measure: Recall on attack class

**Scenario B — High Fidelity ("Trusted Alerts Only")**

- Goal: When we alert, we want to be right
- Accept: Some attacks may slip through
- Choose: Higher threshold (0.79 in the lab)
- Measure: Precision on attack class

**Sliding the threshold — the operational tradeoff**

|                 | Scenario A — "Catch all attacks" | Scenario B — "Trusted alerts" |
|:----------------|:---------------------------------|:------------------------------|
| Threshold       | low (0.05 in the lab)            | high (0.79 in the lab)        |
| Recall          | **HIGH** (0.950)                 | LOWER (0.670)                 |
| Precision       | LOW (0.475)                      | **HIGH** (0.957)              |
| Alerts per day  | MANY (1,000)                     | FEW (350)                     |
| False negatives | 25 of 500 attacks missed         | 165 of 500 attacks missed     |
| False positives | 525 false alarms a day           | 15 false alarms a day         |

<div class="lecture-visual">
  <img src="/static/lecture_assets/me_scenario_compare.png" alt="Two side-by-side bar charts comparing operating points on the 2,000 test events. Left panel 'Scenario A · catch every attack' at threshold 0.05: 200 total alerts, 95 attacks caught, 105 false alarms, 5 attacks missed. Right panel 'Scenario B · trusted alerts only' at threshold 0.79: 70 total alerts, 67 attacks caught, 3 false alarms, 33 attacks missed">
  <div class="vis-caption">Real lab numbers for the two operating points, counted on the 2,000 test events. The table above scales them by 5 to a day with 10,000 events. Scenario A misses 5 attacks of 100, but more than half of its alerts are false. Scenario B is almost always right and lets a third of the attacks through.</div>
</div>

---

## Concept: Threshold Selection Table

A useful deliverable for stakeholders is a table showing what they get at each threshold. These numbers come from the lab, scaled to 10,000 events a day with 500 attacks, at 5 minutes per alert:

| Threshold | Alerts/day | True attacks caught | False alarms | Analyst hours |
|----------:|-----------:|--------------------:|-------------:|--------------:|
|      0.05 |      1,000 |                 475 |          525 |      83.3 hrs |
|      0.20 |        600 |                 430 |          170 |      50.0 hrs |
|      0.30 |        515 |                 415 |          100 |      42.9 hrs |
|      0.50 |        415 |                 385 |           30 |      34.6 hrs |
|      0.70 |        380 |                 360 |           20 |      31.7 hrs |
|      0.90 |        305 |                 300 |            5 |      25.4 hrs |

This makes the tradeoff concrete: "Do we want 83 hours of review with a 95% catch rate, or 32 hours with a 72% catch rate?"

<div class="lecture-visual">
  <img src="/static/lecture_assets/me_threshold_table.png" alt="Grouped bar chart at six thresholds (0.05, 0.20, 0.30, 0.50, 0.70, 0.90). For each threshold three bars: total alerts (grey), true attacks caught (green) and false alarms (orange). At 0.05 there are 200 alerts, 95 caught and 105 false; at 0.90 there are 61 alerts, 60 caught and 1 false. A red dashed horizontal line marks the 100 actual attacks in the test set">
  <div class="vis-caption">The same thresholds, counted on the 2,000 test events. As the threshold rises, the false alarms (orange) shrink fastest, but the caught attacks (green) shrink too.</div>
</div>

---

## Concept: Communicating to Non-Technical Stakeholders

Instead of saying "recall is 0.95", say:
> "At this threshold, we catch 95 out of every 100 attacks, and generate 5 to 6 false alarms per 100 benign events."

Instead of "precision is 0.93", say:
> "For every 100 alerts we raise, 93 are real attacks and 7 are false alarms."

This translation makes threshold decisions accessible to managers and executives.

---

## What Each Task Asks You to Do

### Task 1: Full Precision-Recall-Threshold Table

For thresholds 0.05 to 0.90 (step 0.05), compute precision, recall, F1, and number of alerts. Print as a table. Mark the row that maximises F1.

### Task 2: Scenario A: Maximum Coverage

Find the threshold that achieves recall >= 0.95 while minimising false positives. Print the threshold and the resulting precision, recall, and daily alert count (assume 10,000 events/day).

### Task 3: Scenario B: High Fidelity

Find the threshold that achieves precision >= 0.95 while maximising recall. Print the threshold and the resulting metrics.

### Task 4 (BONUS) — Stakeholder Report

For both thresholds (Scenario A and B), print a human-readable paragraph describing the operational impact: attacks caught, false alarms, analyst time required (assume 5 min/alert).

---

## Expected Outputs

```text
TASK 1 — Full precision-recall-threshold table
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

TASK 2 — Scenario A: Catch all attacks (recall >= 0.95)
Threshold:         0.05
Recall:            0.950
Precision:         0.475
Test alerts:       200 / 2000
Estimated daily alerts: 1000

TASK 3 — Scenario B: Trusted alerts only (precision >= 0.95)
Threshold:         0.79
Precision:         0.957
Recall:            0.670
Test alerts:       70 / 2000
Estimated daily alerts: 350

TASK 4 (BONUS) — Stakeholder report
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

> **The two goals pull the threshold apart:** The low threshold (0.05) catches 475 of 500 attacks a day, and 525 of its 1,000 alerts are false. The high one (0.79) catches 335, with only 15 false alarms. Neither is wrong. The cost of a missed attack against the cost of a false alarm decides.

---

## Common Mistakes

| Mistake                                         | Consequence                           | Fix                                               |
|:------------------------------------------------|:--------------------------------------|:--------------------------------------------------|
| Picking threshold to maximise accuracy          | Wrong objective for security          | Optimise recall or F1 instead                     |
| Choosing threshold on test data without holdout | Optimistic — overfits the threshold   | Ideally use a validation set for threshold tuning |
| Not documenting the chosen threshold            | Model behaviour unclear in production | Always document threshold with justification      |
| Treating threshold as fixed forever             | Attack patterns change                | Plan for periodic recalibration                   |

---

## Where next

- **Do the lab:** [Lab 5: Threshold Tuning for Your Use Case](handson.md)
- **Solution script:** [solution_threshold_tuning.py](solution_threshold_tuning.py)
- **Stage project:** [phishing_detector.py](../../project/phishing_detector.py)
- **Lesson index:** [Lesson 1.5: Model Evaluation](../README.md)
