# The Raw Log

You export two months of firewall logs and want a model that predicts which connections the firewall blocks. The first attempt fails within a second. A log is written for people to read, and a model can only calculate. This lesson closes that gap.

## What one log row holds

The lab uses a log of 2,000 connections with eleven columns. It is generated, so every number in this lesson can be repeated, but the columns are the ones you know from a firewall log. (One shortcut: ICMP rows carry a port here too.) The first row shows a client that talks to port 22 over TCP for 0.94 seconds. The firewall allowed it.

The picture shows the first four rows. Look at the type under each column name: that decides what happens next.

<div class="lecture-visual"><img src="/static/lecture_assets/fe_raw_log_dtypes.png" alt="Four rows of the firewall log with the type of each column. dst_port and bytes_sent are numbers. duration_str is text that holds a number. timestamp, src_ip and protocol are text."><div class="vis-caption">Six of the eleven columns. Ports and byte counts are numbers already, the duration is a number with a unit behind it, and the rest is text.</div></div>

The eleven columns fall into four groups:

| Group | Columns | What a model can do with them |
|:--|:--|:--|
| Numbers | `src_port`, `dst_port`, `bytes_sent`, `bytes_received`, `packets` | Read them as they are |
| Numbers inside text | `duration_str`, `timestamp` | Nothing, until you take the number out |
| Names | `src_ip`, `dst_ip`, `protocol` | Nothing, until you translate them |
| The answer | `action` | It is what the model must predict |

Only five of eleven columns are usable on the first day. The six others carry much of what an analyst looks at: who, when, how long and over which protocol.

## Why the model stops

Every scikit-learn model wants the same input: a table in which each row is one example and each column holds numbers. A column in such a table is called a **feature**. When you call `fit()`, scikit-learn first turns the whole table into decimal numbers. One text value is enough to stop it.

```python
X = raw_df[['bytes_sent', 'bytes_received', 'protocol', 'packets']]
LogisticRegression().fit(X, y)
# ValueError: could not convert string to float: 'TCP'
```

The next picture shows the same call as a path. The three number columns never reach the model, because the text in `protocol` breaks the conversion.

<div class="lecture-visual"><img src="/static/lecture_assets/fe_sklearn_rejects.png" alt="The table raw_df goes into fit of a LogisticRegression, and a ValueError comes out: could not convert string to float, TCP."><div class="vis-caption">One text column stops the whole run. The message names the first value that failed, not the column, so look for the column yourself.</div></div>

The error is useful. It appears before training starts and tells you what to repair. An empty value (`NaN`) stops a logistic regression in the same way.

## A table that runs can still mislead

You could drop the six text columns and train on the five that work. A logistic regression then finds only 32 of the 123 blocked connections in the test data. No error appears, and most of the attacks are missed.

There is a second trap. `dst_port` is a number to pandas, so the model accepts it. Yet port 3389 is not 42 times as much as port 80. A port number is a name written in digits, and the model takes it for a quantity. So a column can have the right type and the wrong meaning.

Turning raw columns into numbers that carry the right meaning is called **feature engineering**. The model does not do it for you.

> **Security angle:** A customer may say "we already have all the logs in our SIEM, so we can add AI to it". Having logs is the start. Ask who turns them into features: which fields are parsed, which are translated, and who checks that a new firewall version still writes `duration` the same way. That work decides how much a detection model sees.

<!-- -->

> **Takeaway:** A model reads numbers, and a log is mostly text and names. Feature engineering is the translation between the two.
