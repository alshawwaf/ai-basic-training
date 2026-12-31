# Pixel Importance

A log source offers 300 fields, and you have an afternoon. Which fields do you look at first? A quick answer is to check which ones move together with the label. That figure is called correlation. It is a good first filter and a poor judge, and this lecture shows both sides.

## Does the pixel move with the label?

A **correlation** compares two columns. It is near +1 when both rise together, near -1 when one rises as the other falls, and near 0 when no straight line connects them. For a ranking the sign does not matter, so we drop it.

```python
df.corr()["target"].abs().sort_values(ascending=False)
```

The heat map puts the 64 results back on the grid. Most strong cells sit in the middle columns, where the pen moves. The left edge is close to zero, because hardly anyone writes there.

<div class="lecture-visual">
  <img src="/static/lecture_assets/model_sees_correlation.png" alt="Left: heat map of the correlation of each pixel with the label, strongest in row 6, column 4 with 0.39. Right: a digit 3 with pixels 27, 35 and 52 marked">
  <div class="vis-caption">Correlation of each pixel with the digit, without the sign. The three strongest are marked on a real 3: <code>pixel_52</code> with 0.39, then 27 and 35.</div>
</div>

Even the winner reaches only 0.39. A model that sees nothing but `pixel_52` names 17% of the digits correctly, not much better than guessing at 10%. No single pixel does the job. The strength lies in the combination.

## Where correlation goes blind

Look at `pixel_43`. Its correlation is 0.01, so it stands near the end of the list. Now look at its average ink for four digits:

| Digit | 2 | 3 | 4 | 9 |
|:--|--:|--:|--:|--:|
| Average of `pixel_43` | 11.9 | 1.0 | 12.4 | 0.6 |

This pixel separates a 4 from a 9 very well. Correlation misses it, because the value goes up and down as the digits count from 0 to 9. A straight line finds no trend in that.

There is also a deeper problem. A 9 is not "more" than a 4. The label is a name, not an amount, and correlation treats it as an amount.

## What happens if you trust the ranking

We trained the same model on the pixels above a limit, and then on the ones below it:

| Pixels used | Number | Correct on unseen images |
|:--|--:|--:|
| All | 64 | 96% |
| Correlation of 0.15 or more | 17 | 85% |
| Correlation below 0.15 | 47 | 93% |
| Correlation of 0.20 or more | 8 | 69% |

The rejected pixels beat the chosen ones. Many weak clues that differ from each other are worth more than a few strong ones. So a high value is a reason to look, and a low value is no reason to delete.

Use the ranking to decide where to start. Then train with and without a field and compare. Later lessons ask the trained model itself which features it used, which is a fairer judge than this quick look.

## When a field looks too good

> **Security angle:** Rank the fields of a log this way and one of them may score 0.98. Do not celebrate yet. Real attacks are rarely that easy to spot. More often the field knows the answer, such as a rule ID written after the detection. And a field that attackers can change at no cost, such as the user agent, will not stay strong for long.

<!-- keeps the two boxes apart -->

> **Takeaway:** Correlation tells you where to look first. Whether a feature matters is decided by a test with it and without it.
