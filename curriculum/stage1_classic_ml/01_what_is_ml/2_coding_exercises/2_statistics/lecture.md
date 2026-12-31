# Useless Pixels

A firewall log can have a hundred fields, and some of them hold the same value in every line. Such a field cannot help anyone decide, neither an analyst nor a model. One number finds these columns in a second: the standard deviation.

## Spread is what a model can learn from

The **standard deviation** (`std`) says how far the values of a column usually lie from their average. If every value is the same, it is 0. A column that never changes looks the same for a 3 and for an 8, so it cannot separate them.

pandas shows the figure for every column with `df.describe()`, next to the average, the smallest and the largest value. Read the row `std` first. In the table below, compare the corner `pixel_0` with `pixel_36` near the centre.

<div class="lecture-visual">
  <img src="/static/lecture_assets/statistics_describe.png" alt="Output of describe for pixel_0, pixel_10, pixel_36, pixel_63 and target, with the row std marked">
  <div class="vis-caption">Output of <code>describe()</code> for five columns. <code>pixel_0</code> has a std of 0: it is empty in all 1,797 images. <code>pixel_36</code> has 5.93.</div>
</div>

## Which pixels are quiet, and what dropping them costs

Three pixels never change: 0, 32 and 39. Nine more have a std below 0.5. Together they are the whole left column and four pixels on the right edge, where hardly anybody writes. The chart shows them as the gaps between the tall bars.

<div class="lecture-visual">
  <img src="/static/lecture_assets/statistics_pixel_std.png" alt="Bar chart of the standard deviation of all 64 pixels, with 12 bars close to zero and 44 bars above 3">
  <div class="vis-caption">Standard deviation of all 64 pixels. 12 lie below 0.5, 8 between 0.5 and 3, and 44 above 3. The highest, <code>pixel_42</code>, reaches 6.54.</div>
</div>

Does the model miss them? We trained it again and again with fewer pixels, each time on 20 different splits of the data:

| Keep pixels with a std of | Pixels left | Correct on unseen images |
|:--|--:|--:|
| Any value | 64 | 96.3% |
| 0.5 or more | 52 | 96.3% |
| 3 or more | 44 | 96.2% |
| 6 or more | 11 | 85.3% |

Twenty pixels go for almost nothing. After that you pay. Choosing which columns to keep is called **feature selection**, and dropping the constant ones is its safest form.

## A quiet column is not always a useless one

Std measures how much a column moves, not whether it moves for the right reason. Take a yes/no field that says "logged in from a new country". If it is true for 1 login in 1,000, its std is only 0.03. A slider set to 0.5 would delete it, and it may be the best clue you have.

The figure also depends on the unit. Byte counts have a huge std and ratios a tiny one, whatever they are worth. Comparing std across columns works here only because all pixels run from 0 to 16. For mixed columns you first bring them to one scale, which the lesson Feature Engineering covers.

## Look for the holes too

Two more checks belong to the same minute. `df.isnull().sum()` counts missing values in each column. The digits have none, real logs nearly always do, and most algorithms stop with an error when they meet one. Then compare the smallest and largest value with what is possible. A port of 70,000 or a duration below 0 points to a broken parser.

If values are missing, you can drop the rows, fill in the median, or add a yes/no column that says "was missing". The third way keeps information that the others throw away.

## Silence can be the signal

> **Security angle:** An endpoint that stops sending its heartbeat leaves a gap in the data. Perhaps the laptop is off. Perhaps somebody has switched off the agent before the attack. If you fill the gap with an average, the model never learns that agents went silent. Ask what a gap means before you repair it.

<!-- keeps the two boxes apart -->

> **Takeaway:** Drop columns that never change, they cost nothing. Before you drop one that rarely changes, ask what it says on the day it does.
