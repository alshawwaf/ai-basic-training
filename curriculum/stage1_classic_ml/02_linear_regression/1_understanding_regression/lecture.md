# Understanding Regression

A web server answers in 300 milliseconds. Is that normal, or is somebody attacking it? You can only tell if you know what to expect at the current load. Regression gives you that expectation: it predicts a number from other numbers you already have.

## Is the answer a number or a label?

When a model learns from known answers, its task belongs to one of two groups. The answer you want decides which. If the answer is a number on a scale, it is **regression**. If it is one of a few labels, it is **classification**.

| Security question | Type | The answer |
|:--|:--|:--|
| How fast should this server respond? | Regression | 145 ms |
| How many bytes will leave this host tonight? | Regression | 2.3 million |
| Is this URL phishing? | Classification | yes or no |
| Is this login fraudulent? | Classification | yes or no |

Ask what a wrong answer looks like. A prediction of 145 ms against a real 148 ms is a small miss, and a prediction of 20 ms is a large one. In regression every error has a size. In classification an email is in the right bucket or in the wrong one. The picture shows both kinds of error side by side.

<div class="lecture-visual">
  <img src="/static/lecture_assets/regression_vs_classification.png" alt="Left: a number line from 0 to 300 ms with a predicted and an actual value 2.8 ms apart. Right: two boxes labelled benign and attack, with a prediction landing in one of them">
  <div class="vis-caption">On the left the miss has a size: 2.8 ms, in the same unit as the answer. On the right there is only the correct box and the wrong box.</div>
</div>

## The data of this lesson

You work with 500 measurements of one web server. Each row holds two numbers: the requests per second at that moment, and the average response time in milliseconds. The first is the **feature**, the input the model may look at. The second is the **target**, the value it learns to predict.

The data is synthetic. A formula made it: 1.8 ms for each request per second, plus 30 ms, plus random noise. That is useful for learning, because you know the truth and can check how close the model gets. The load stays between 5 and 200 requests per second, where a healthy server slows down evenly.

## Look before you model

A model accepts bad data without complaint, so five quick checks come first. Data people call this exploratory data analysis (EDA).

1. **Shape.** Are all 500 rows there?
2. **Types.** Are the numbers stored as numbers, or as text?
3. **Missing values.** Is any cell empty?
4. **Summary.** Do the minimum, mean and maximum make sense? A response time of -5 ms does not.
5. **Scatter plot.** Do the points follow a straight line?

The last check decides whether this lesson's model fits at all. Below, response time climbs evenly from about 40 ms on the left to about 390 ms on the right. You could draw the line with a ruler.

<div class="lecture-visual">
  <img src="/static/lecture_assets/lr_scatter_raw.png" alt="Scatter plot of 500 points with requests per second on the x-axis and response time on the y-axis; the cloud rises evenly from left to right">
  <div class="vis-caption">All 500 rows of the lab data. The cloud is narrow and straight, so a straight line is a reasonable model.</div>
</div>

Other clouds send you elsewhere. A curve needs a model that can bend. A cloud without any direction means that the feature says nothing about the target. A few points far from the rest need a closer look: a broken sensor, or an incident that must not become part of "normal".

> **Warning:** A line is only valid for the range you measured. A real server slows down evenly up to a point, then queues fill and response times shoot up. This data ends at 200 requests per second, so it says nothing about 2,000.

<!-- keeps the two boxes apart -->

> **Security angle:** Many attacks do not trip a fixed limit. A response time of 300 ms is normal for this server at 150 requests per second and very strange at 20. A fixed alarm at 400 ms would miss the second case completely. A regression baseline compares each measurement with what the current load explains. The gap can point to a denial-of-service flood, a cryptominer that takes the CPU, or a backup job at the wrong hour.

<!-- keeps the two boxes apart -->

> **Takeaway:** If the answer is a number and it matters how far off you are, use regression. Always look at the scatter plot first, because the model will not tell you that a line was the wrong idea.
