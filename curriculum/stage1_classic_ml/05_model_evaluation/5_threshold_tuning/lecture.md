# Threshold Tuning

The model is trained and compared. One number is still open: from which score on does an event become an alert? The default is 0.5, but nobody chose it for your customer. The right value follows from three things the model does not know: what a missed attack costs, what a false alarm costs, and how many alerts the team can read.

## The same model, two different products

The lesson Logistic Regression showed what the threshold does. Here you use it to meet a goal. Two customers buy the same model from the lab. The first wants to miss as little as possible. The second wants alerts that are almost always real.

- **Catch all attacks:** at least 95 of 100 attacks must be caught. Of all thresholds that reach this, take the highest, because it raises the fewest false alarms. The lab finds 0.05.
- **Trusted alerts:** at least 95 of 100 alerts must be real. Of all thresholds that reach this, take the lowest, because it catches the most attacks. The lab finds 0.79.

<div class="lecture-visual"><img src="/static/lecture_assets/me_scenario_compare.png" alt="Two bar charts for the 2,000 test events. At threshold 0.05: 200 alerts, 95 attacks caught, 105 false alarms, 5 missed. At threshold 0.79: 70 alerts, 67 caught, 3 false alarms, 33 missed."><div class="vis-caption">Counts on the 2,000 test events of the lab. The first setting misses 5 attacks, and more than half of its alerts are false. The second is almost always right and misses 33.</div></div>

Both settings are correct. They answer different questions.

## Put the choice into one table

A customer cannot decide between 0.05 and 0.79. A customer can decide between workloads. So translate each threshold into a day of work. This table scales the lab to 10,000 events a day with 500 attacks, at five minutes for each alert:

| Threshold | Alerts a day | Attacks caught | False alarms | Hours of review |
|--:|--:|--:|--:|--:|
| 0.05 | 1,000 | 475 | 525 | 83.3 |
| 0.20 | 600 | 430 | 170 | 50.0 |
| 0.30 | 515 | 415 | 100 | 42.9 |
| 0.50 | 415 | 385 | 30 | 34.6 |
| 0.70 | 380 | 360 | 20 | 31.7 |
| 0.90 | 305 | 300 | 5 | 25.4 |

Read the steps, not only the rows. From 0.50 to 0.30 you catch 30 more attacks for 70 more false alarms. From 0.20 to 0.05 you catch 45 more, and that costs 355 more false alarms. The last attacks are the expensive ones.

## Let the cost decide

If you can say how much worse a miss is than a false alarm, the threshold follows from a sum: missed attacks times that factor, plus false alarms. The cheapest threshold is the lowest sum. On the test data of the lab:

- A miss costs the same as a false alarm: about 0.46.
- A miss costs as much as 10 false alarms: about 0.08.
- A miss costs as much as 50 false alarms: about 0.02.

Nobody knows the factor exactly, and you do not need it exactly. The question alone moves the talk from "is the model good?" to "what hurts you more?". A maximum F1 does not ask it. In the table of the lab F1 is highest at 0.50, and that is the best choice only if both mistakes cost you about the same.

## Two mistakes to avoid

**Choosing on the test data.** The lab picks the threshold and reports the result on the same 2,000 events. That is short, but slightly too kind to the model. In a project, choose the threshold on a separate validation set and measure it once on data nobody has touched.

**Setting it once.** Traffic changes and attackers adapt, so the scores drift. Write down the threshold, the reason and the date. Check it again when the number of alerts moves without a cause you know.

> **Security angle:** Do not say "recall 0.95 at threshold 0.05" to a customer. Say: "At this setting we report 95 of 100 attacks, and your team gets about 1,000 alerts a day, half of them false. At the stricter one you get 350, nearly all real, but one attack in three passes this check." Then ask who reads the alerts. With three analysts, 83 hours of review a day is not an option. Automatic triage may make it one.

<!-- keeps the two boxes apart -->

> **Takeaway:** The threshold is a business decision. You bring the table of what each setting catches and costs; the customer chooses the row.
