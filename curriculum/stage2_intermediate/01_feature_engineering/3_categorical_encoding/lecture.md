# Encode Categories

The `protocol` column holds three words: TCP, UDP and ICMP. A model needs numbers, so why not count them 0, 1, 2? Because the model believes the numbers. In the lab that shortcut costs five points of accuracy, and the script runs without any warning.

## Counting the values invents an order

`LabelEncoder` sorts the words by the alphabet and numbers them: ICMP becomes 0, TCP 1, UDP 2. A linear model multiplies this number by one weight. It then has to assume that TCP lies halfway between ICMP and UDP, and that the risk rises or falls evenly along the way.

The log says something else. The firewall blocks 76% of the ICMP connections, 15% of TCP and 66% of UDP. Both ends are risky and the middle is safe. No straight line through 0, 1 and 2 can say that.

The picture sets the two ways of encoding side by side. On the right, every row has exactly one 1.

<div class="lecture-visual"><img src="/static/lecture_assets/fe_label_vs_onehot.png" alt="The same five protocol values encoded twice. LabelEncoder writes TCP as 1, UDP as 2 and ICMP as 0. OneHotEncoder writes three columns with a single 1 in each row."><div class="vis-caption">One column with an invented order on the left. On the right one column per protocol, and no protocol lies between two others.</div></div>

## One column for each value

**One-hot encoding** asks a yes or no question for each value: is it TCP? Is it UDP? Is it ICMP? The model learns a separate weight for each answer. Same rows, same model, only the encoding differs:

<div class="lecture-visual"><img src="/static/lecture_assets/fe_encoding_accuracy.png" alt="Bar chart of test accuracy: 0.755 with label encoding, 0.807 with one-hot encoding. A line at 0.693 marks the score of always answering ALLOW."><div class="vis-caption">Measured in the lab on 400 test rows. The line at 0.693 is what you get by always answering ALLOW, so only the part above it counts.</div></div>

The number of the category is not always wrong. Tree models split at thresholds and can cut out the middle value with two splits, so they cope with it. A real order, such as low, medium and high severity, should even be kept: use `OrdinalEncoder` and give it the order yourself. `LabelEncoder` is meant for the label `y`, as its name says.

## Why one column can go

If a row is neither TCP nor UDP, it must be ICMP. The third column repeats what the first two already say. A plain linear model then has many equally good sets of weights and cannot choose between them. This is known as the **dummy variable trap**.

`drop='first'` removes the first column. ICMP becomes the reference: both remaining columns are 0.

<div class="lecture-visual"><img src="/static/lecture_assets/fe_dummy_trap.png" alt="Three one-hot columns, then two after the ICMP column was dropped. The ICMP row now has a 0 in both columns."><div class="vis-caption">Nothing is lost when one column goes. The weights for TCP and UDP now mean "compared with ICMP".</div></div>

Trees do not need this. scikit-learn's `LogisticRegression` also copes with all three columns, because it keeps its weights small by default.

## Values you have not seen, and values you have too many of

One day a GRE packet arrives, and the encoder has never seen GRE. By default it stops with an error. With `handle_unknown='ignore'` it writes 0 in every column. If you also dropped ICMP, GRE now looks exactly like ICMP. For live traffic, keep all columns.

Too many values are the other limit. One-hot encoding every source address would give you a column per address, most of them nearly empty. Keep the most frequent values, group the rest as "other", or use a property such as "private".

> **Security angle:** Logs are full of codes that look like quantities: event IDs, rule numbers, ICMP types, VLANs. Windows event 4625 (failed logon) is not one more than 4624 (successful logon). When someone shows you a model on such data, ask how these fields were encoded.

<!-- -->

> **Takeaway:** A code is a name, even when it is written in digits. Give each value its own column, unless the order is real.
