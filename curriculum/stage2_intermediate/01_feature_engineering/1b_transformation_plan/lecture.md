# Transformation Plan

Before you write any code, decide for each column of the log what should happen to it. Four decisions cover all eleven columns: use it, parse it, translate it, or drop it. The plan takes ten minutes and prevents the two costly mistakes, losing a signal and giving away the answer.

## Four decisions for eleven columns

For each column, ask two questions. Is it a number? And does a larger value mean more of something?

| Decision | When | Columns in the lab |
|:--|:--|:--|
| Use | A number, and more means more | `bytes_sent`, `bytes_received`, `packets` |
| Parse | A number is hidden in the text | `duration_str`, `timestamp` |
| Translate | A name, also one written in digits | `protocol`, `dst_port`, `src_ip`, `dst_ip` |
| Drop | It is the answer, or it carries no signal | `action`, often `src_port` |

The picture shows the plan as a map from each raw column to its new form. Follow `dst_port`: it is a number already, and it still gets translated.

<div class="lecture-visual"><img src="/static/lecture_assets/fe_transformation_plan.png" alt="Map of the raw columns to their transformation: timestamp to hour, day and business hours; src_ip and dst_ip to a private flag; dst_port to a risk score; protocol to one-hot columns; byte and packet counts unchanged; duration_str to a decimal number; action dropped."><div class="vis-caption">The plan for the lab's log. <code>src_port</code> is missing here on purpose: a client picks it almost at random, so it rarely says anything.</div></div>

## One row before and after

This is the first connection of the log after the plan has been carried out. In the raw log it is a line of text and numbers. Afterwards every value is a number with a clear meaning.

| New feature | Value | Made from |
|:--|--:|:--|
| `is_business_hours` | 0 | `timestamp`, Monday 08:00 |
| `src_is_private` | 1 | `src_ip`, 192.168.1.191 |
| `port_risk_score` | 3 | `dst_port`, 22 (SSH) |
| `proto_TCP` | 1 | `protocol`, TCP |
| `bytes_per_second` | 1,870 | 1,758 bytes in 0.94 s |
| `bytes_ratio` | 2.85 | 1,758 sent, 615 received |

An IP address needs the most thought. As text it is useless to a model. Turned into one large integer it is worse, because the model would then compare addresses by size. What carries meaning are properties of the address: is it private (RFC 1918), which subnet does it belong to, is it on a list of known bad hosts?

## Keep the answer out of the features

`action` says ALLOW or BLOCK, and that is what the model has to predict. If it stays among the features, the model copies it and scores 100%. On live traffic the column does not exist yet, and the model is worthless. This is called **data leakage**: the training data holds something you will not have at the moment of the decision.

The obvious case is easy to spot. The dangerous ones look like normal fields. A real firewall log also records the name of the rule that matched, the threat severity, or the reason why the session ended. All of them are filled in together with the verdict or after it.

> **Tip:** For each column ask: "Would I know this value at the moment the model has to decide?" If the answer is no, drop the column.

A test score that looks too good is the usual sign. When a first model on real logs reaches 99%, look for leakage before you celebrate.

> **Security angle:** A plan like this also works as a question list in a proof of concept. Which fields does the detection use? Are they known before the verdict? What happens when a field is empty or renamed after an upgrade? A vendor or an in-house team that cannot answer these three has not finished its feature work.

<!-- -->

> **Takeaway:** Decide for every column before you code: use, parse, translate or drop. And never keep a field that is only known after the verdict.
