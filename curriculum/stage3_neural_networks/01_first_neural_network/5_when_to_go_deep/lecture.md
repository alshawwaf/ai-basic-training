# When to Go Deep

A customer asks: "Do you use deep learning?" The better question is whether the data needs it. Networks shine where nobody can write down good features, such as images, text and raw bytes. For tables of numbers, simpler models are often as good and much cheaper.

## What a network does for you

A classic model works on features that a person chose: failed logins per hour, bytes out, port risk. A deep network can build its own features. Its first layers combine raw values into small patterns, and later layers combine those into larger ones.

That pays off when the single input value says nothing. One pixel, one byte or one letter carries no meaning; the pattern around it does. In a log table, each column already means something, because an engineer designed it. There is less left to discover.

| Your data | Try first | Why |
|:--|:--|:--|
| Log and flow tables | Logistic regression, random forest, boosted trees | The columns are features already |
| Files as raw bytes, images | Convolutional network | The pattern matters, not the single byte |
| Text: mails, reports, code | Pretrained language model | It already knows the language |
| A few hundred labelled rows | The simplest model that works | A large model would memorise them |

## Two checks with real numbers

First the data of this lesson. We trained a random forest with 200 trees and no tuning on the same rows. Its AUC was 0.909, against 0.910 for the network. On this and six more data sets from the same generator, the network was clearly ahead three times, the forest twice, and two were level.

A larger study points the same way. Grinsztajn and colleagues compared models on 45 public tables in 2022 and found tree-based models still ahead of deep networks at around 10,000 rows, before counting their speed ([paper](https://arxiv.org/abs/2207.08815)).

Malware is the harder test, because raw files look like a perfect case for deep learning. The EMBER benchmark of 2018 used 600,000 labelled Windows files for training and 200,000 for the test ([paper](https://arxiv.org/abs/1804.04637)):

| EMBER 2018 | Boosted trees on chosen features | MalConv network on raw bytes |
|:--|--:|--:|
| AUC | 0.9991 | 0.9982 |
| Found at 0.1% false alarms | 93.0% | 92.2% |
| Training time | 3 hours on a laptop | 10 days on two GPUs |

The trees also needed 20 hours to compute their features, and people had to invent these features first. That is the trade in one table: a network replaces the expert's feature work with data and computing time. This was one early network, so take it as a lesson about baselines and not as the last word on malware.

## When the network is worth it

Go deep when at least one of these holds:

- The input is text, image, sound or raw bytes, and nobody can list good features.
- Simple models have stopped improving, although you have more labelled data to offer.
- A pretrained network exists for your kind of data, so that you only adapt it (transfer learning).

Data size alone is no reason. More rows let a network use its capacity, yet a table with a million rows may still suit boosted trees best. Test both on the same split.

## Security angle: what to say when a customer asks

"Is it deep learning?" often means "is it modern?". Bring the talk back to the job. Alert scoring and user behaviour analysis mostly run on tables, where a tree model that explains its top reasons can serve the analyst better. Phishing text, malicious scripts and unknown files are where networks earn their cost.

Three questions show whether a claim is sound. What does the model see: chosen features or raw content? Which simple model was it compared with, and at what false alarm rate? How is it retrained when attackers change? A vendor who can answer these has done the work, whatever the model is called.

> **Takeaway:** Depth is for data without obvious features. On tables, start with a simple model and let the network prove that it earns its place.
