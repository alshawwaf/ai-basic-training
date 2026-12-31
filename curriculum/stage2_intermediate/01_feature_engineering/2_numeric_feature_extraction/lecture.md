# Parse Hidden Numbers

One connection sends 50 kilobytes. Is that much? You cannot tell until you know how long it took and how much came back. The duration is in the log, but as the text `0.94s`. So first take the number out of the text, then combine it with its neighbours.

## A number with a unit is text

pandas stores `0.94s` as text, because of the letter at the end. Two short calls repair that: cut the unit off, then convert what is left.

```python
raw_df['duration'] = raw_df['duration_str'].str.rstrip('s').astype(float)
```

This works because every value in the lab ends in `s`. Real exports are less tidy and may mix `850ms`, `0.94s` and `2m`. If you cut the `s` from `850ms`, the rest is `850m`, and the conversion stops with an error. That is the good case. The bad case is a script that removes all letters and turns 850 milliseconds into 850 seconds. For mixed units, `pd.to_timedelta` reads the unit as well.

## Two columns together say more than one

Raw counts depend on how long a connection lasted. Divide them by the duration, or by each other, and you describe how it behaves. The new column is called a **derived feature**. The picture works out three of them for the first row of the log.

<div class="lecture-visual"><img src="/static/lecture_assets/fe_derived_features.png" alt="Three formulas worked out for the first row. bytes_per_second: 1758 / 0.94 = 1,870. packet_rate: 7 / 0.94 = 7.45. bytes_ratio: 1758 / (615 + 1) = 2.85."><div class="vis-caption">Speed, packet rate and direction of the first connection. This client sent almost three times as much as it received.</div></div>

Do these columns help? A **correlation** measures how closely a column follows the label, from -1 to 1, with 0 for no straight-line link. In the lab every derived feature follows BLOCK more closely than the raw counts it is made from.

| Raw column | Link with BLOCK | Derived feature | Link with BLOCK |
|:--|--:|:--|--:|
| `bytes_sent` | 0.17 | `bytes_per_second` | 0.32 |
| `packets` | 0.24 | `packet_rate` | 0.30 |
| `bytes_received` | -0.04 | `bytes_ratio` | 0.35 |

The received bytes alone say almost nothing. Set against the sent bytes they become the best of the three, because the ratio shows the direction of the data.

## Look at the extreme values before you trust them

A division has one weak spot: zero. Four connections in the lab lasted `0.0s`. Dividing by that gives infinity, and the model refuses the table. The first lab with these features sets the result to 0; the last lab counts every duration below 0.01 seconds as 0.01. `bytes_ratio` adds 1 to the received bytes for the same reason.

The highest packet rate in the log is 200 packets per second, which sounds like a flood. Look at the row: two packets in 0.01 seconds. The rate is correct and means nothing. Very short connections produce extreme rates, so print the largest values of every new feature and read the rows behind them.

> **Warning:** A division by zero raises no error in pandas. It writes `inf` into the column, and the crash comes later, in another part of your script.

<!-- -->

> **Security angle:** `bytes_per_second` finds the fast copy, not the patient thief. An attacker who limits an upload to a few kilobytes per second looks slower than a normal download. `bytes_ratio` still shows that data flows outwards, and a sum per source and day shows how much. Use rate, direction and volume together.

<!-- -->

> **Takeaway:** Raw counts say how much. Rates and ratios say how a connection behaves, and behaviour is what separates an attack from daily traffic.
