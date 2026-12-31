# LLMs vs Classic ML

You have 5,000 labelled firewall logs and a new LLM account. Should the LLM sort the logs? In most cases, no. A small classifier does this job faster, cheaper and usually better. This text shows where the difference comes from and how the two work together.

## Why a classifier answers in microseconds

A trained classifier is a small calculation. A logistic regression for the digit images of stage 1 multiplies 64 pixels with 10 rows of weights: 640 multiplications. A normal processor needs a few microseconds for that, less than the time to send a question over the network.

Such a model has between a handful and a few hundred thousand parameters. It fits on a laptop, costs nothing for each call and gives the same answer every time. You can also ask it for reasons: a decision tree shows its path, and a random forest ranks its features.

## Why an LLM needs seconds

Three things add up:

- **Size.** A model with 70 billion parameters takes about 140 GB of memory at two bytes for each. Practically all of it has to be read for every new token of a dense model.
- **One token at a time.** An answer of 200 tokens needs 200 runs, and they cannot happen at the same time, because each run needs the token before it.
- **Every run is deep.** The token passes through dozens of layers, and at the end the model scores 100,000 to 200,000 possible next tokens.

At 50 tokens per second, a common order of size for hosted models, 200 tokens take four seconds. Compared with 10 microseconds for the classifier, this is about 400,000 times slower.

## What this means for a stream of logs

Take a gateway that writes 10,000 log lines per second. With about 40 tokens for each line, an LLM would have to read 400,000 tokens every second, or 35 billion a day. No budget allows that, and each verdict would come seconds too late to block anything.

So the two are put in a row. A rule or a classifier looks at every line, and only the few that remain go to the LLM:

| Stage | Lines per day | Work on each line |
|:--|--:|:--|
| Gateway writes logs | 864 million | none |
| Classifier or rules | 864 million | Microseconds, on your own hardware |
| LLM explains what is left, here 1 in 100,000 | 8,640 | Seconds, paid by token |

The first stage decides fast. The second one reads, explains and writes: what happened, which hosts are involved, what to check next.

## Which tool for which job

The form of the input decides first, then the speed you need:

| You have | Use | Why |
|:--|:--|:--|
| A table with labels, such as connection logs | Classic ML | Fast, cheap, explainable, usually more accurate |
| Free text, such as reports and tickets | LLM | It can read language without your own training data |
| Every packet or login, in real time | Rules or classic ML | A verdict must come in milliseconds |
| Few cases that need an explanation | LLM | Seconds do not matter here |
| Many events, a few worth a closer look | Both, in a row | The classifier filters, the LLM explains |

One point applies to both. An LLM works without training data of your own, but you still need labelled examples to check it. Without them you cannot say how many attacks it misses.

> **Security angle:** Customers will ask why their next product does not "use an LLM for everything". The false alarms give a good answer. A detector that is wrong in 0.1% of cases creates 864,000 false alarms a day on the stream above. An LLM behind it can explain alarms, but it cannot make up for a weak first stage. So ask first about the detection rate and the false alarms of the part that sees all the traffic.

<!-- keeps the two boxes apart -->

> **Takeaway:** Use classic ML to decide quickly over many structured events, and an LLM to read and explain the few that remain. The strongest designs use both, in that order.
