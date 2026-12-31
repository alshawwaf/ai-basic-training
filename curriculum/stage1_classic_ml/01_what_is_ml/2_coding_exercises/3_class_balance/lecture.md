# Class Balance

Out of a million connections on a normal day, perhaps a handful belong to an attack. A model that learns from this data sees almost only harmless traffic. Before training, count how many examples each class has. That count decides which figures you may trust later.

## Count first

A **class** is one of the possible labels. The digits have ten classes, a phishing filter has two. The two lines below count the samples of each class and divide the largest count by the smallest. The result is the **imbalance ratio**.

```python
counts = df["target"].value_counts()
ratio = counts.max() / counts.min()   # 183 / 174 = 1.05
```

At 1.05 to 1 the digits are as balanced as real data gets. The chart shows ten bars of nearly the same height, so no digit can dominate the training.

<div class="lecture-visual">
  <img src="/static/lecture_assets/class_balance_digits.png" alt="Bar chart with ten bars of almost equal height, between 174 and 183 samples for each digit">
  <div class="vis-caption">Samples for each digit in the dataset. The digit 3 has the most with 183, the digit 8 the fewest with 174.</div>
</div>

## Security data is rarely balanced

Now compare that with a typical detection problem. In the next chart, 9,500 connections are normal and 500 are attacks. That is a ratio of 19 to 1, and still mild for security.

<div class="lecture-visual">
  <img src="/static/lecture_assets/class_balance_security.png" alt="Bar chart with a tall bar for 9,500 normal samples and a very small bar for 500 attacks">
  <div class="vis-caption">An invented example with 95% normal traffic and 5% attacks. The attack class is the one that matters, and it is the one with few examples.</div>
</div>

Public datasets show how wide the range is:

| Public dataset | Samples | Fraud, spam or attacks |
|:--|--:|--:|
| [Credit card payments](https://www.tensorflow.org/tutorials/structured_data/imbalanced_data) | 284,807 | 492 (0.17%) |
| [SMS messages](https://archive.ics.uci.edu/dataset/228/sms+spam+collection) | 5,574 | 747 (13.4%) |
| [Network flows, CICIDS2017](https://arxiv.org/abs/1910.02203) | 2,830,743 | 557,646 (19.7%) |
| [URLs, PhiUSIIL](https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset) | 235,795 | 100,945 (42.8%) |

Read the high shares with care. In CICIDS2017 the attacks were launched on purpose, in a test network, so that there would be enough to learn from. Such a share says nothing about how often attacks happen in live traffic.

## Why few examples hurt twice

First, the model has little to learn from. With nine examples of an attack it sees nine variants, and the tenth looks new. Second, your test becomes unreliable. If only two attacks are in the test data, the share you catch can only be 0%, 50% or 100%. Nobody should decide on a product with such a figure.

## What you can do about it

As a rule of thumb, a ratio up to about 3 to 1 needs no special care. From about 10 to 1 you should plan for it. These are the usual ways, and the first one is the best if you can afford it:

- **Collect more of the rare class:** old incidents, a red team exercise, shared samples
- **Weigh it more:** the setting `class_weight="balanced"` makes a mistake on a rare sample cost more
- **Show it more often:** repeat rare samples or create similar ones, known as oversampling
- **Remove some of the common class:** quick, but you throw real data away
- **Learn only what is normal:** report everything that deviates. This is anomaly detection, which the lesson k-Means Clustering covers

None of them replaces an honest measurement. Change the training data if you must, but test on data with the balance of real life.

## Where the examples come from

> **Security angle:** When a vendor reports a detection rate, ask what share of the test data was malicious. A test with half malware and half clean files is easy to run and shows how well the engine recognises malware. It hides the false alarms. On a network where 1 file in 10,000 is bad, a false alarm rate of 1% means about 100 false alarms for each real hit.

<!-- keeps the two boxes apart -->

> **Takeaway:** Count the classes before you train and before you believe a result. In security the class you care about is nearly always the rare one.
