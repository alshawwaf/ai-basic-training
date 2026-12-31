# Learning Without Labels

Your customer has two million connection logs from last month and not one of them says "attack". The models of the earlier lessons cannot start: they learn from answers. This lesson turns the question around. It learns what is usual in the network and reports what does not fit.

## Why nobody can give you the labels

A label is the answer next to a row: phishing or not, attack or not. Someone has to write it. For network traffic that fails for three reasons:

- **Volume:** an analyst can judge a few hundred connections a day, not millions.
- **Novelty:** a new kind of attack has no examples yet.
- **Doubt:** many rows look odd, and even experts disagree about them.

Learning with answers is called **supervised**. Learning from the rows alone is **unsupervised**. The picture shows what is left when the labels are gone: 3,000 connections of the lab, all in one colour.

<div class="lecture-visual"><img src="/static/lecture_assets/cluster_no_labels.png" alt="Scatter plot of 3,000 connections in two dimensions, all grey. Three dense clouds are visible, with thin trails of single points around them."><div class="vis-caption">No colours and no names, only shape. You can still see dense clouds and a few points that belong to none of them.</div></div>

## Normal traffic repeats itself

The same devices talk to the same servers with the same protocols, day after day. Repeated behaviour gives rows with similar numbers, and similar rows lie close together. Such a dense region is a **cluster**. The lab has four of them, with these typical values:

| Behaviour | Connections per second | Bytes sent | Session length |
|:--|--:|--:|--:|
| Web browsing | 12 | 8,000 | 40 s |
| DNS | 35 | 900 | 2 s |
| Remote admin (SSH, RDP) | 4 | 12,000 | 260 s |
| File transfer | 5 | 65,000 | 110 s |

Web and remote admin send similar amounts, so one column alone cannot separate them. Session length can. That is why a clustering method looks at all six features of a connection together: rate, bytes sent, bytes received, destination ports, duration and failed connections.

## Attacks leave the crowd, but not all of them

The lab hides 90 attacks among 2,910 normal connections, which is 3%. There are 30 port scans, 30 data exfiltrations and 30 denial-of-service (DoS) connections. Each one starts from a normal behaviour and pushes some features away from it. Some pushes are strong, others hardly visible.

<div class="lecture-visual"><img src="/static/lecture_assets/cluster_attack_signatures.png" alt="Three panels compare each attack with the normal behaviour it starts from. Above the highest normal value are 4 of 30 port scans by destination ports, 24 of 30 exfiltrations by bytes sent and 20 of 30 DoS connections by connection rate."><div class="vis-caption">The dashed line marks the highest normal value. A simple limit on one feature finds most exfiltrations, but only 4 of the 30 port scans.</div></div>

A port scan that touches seven ports is not remarkable, because web sessions do that too. It becomes remarkable when the rate, the failures and the byte counts are also a little off. Distance over all features adds up these small hints. Still, a quiet attack that copies normal traffic on every feature stays inside the crowd, and no method in this lesson will find it.

## What you give up without labels

An unsupervised model has no idea of good and bad. It knows only common and rare. A backup that runs for the first time is rare. So is a new colleague in another time zone. Expect more false alarms than from a supervised model, and expect no name for what was found. "Unusual" is a reason to look, not a verdict.

The lab keeps the true labels in a separate column. You use them at the end, to check the result. The model never sees them.

> **Security angle:** Customers often ask how a product can catch a zero-day without a signature. This is one honest answer: it learns a baseline and reports the difference. The same answer has a limit. An attacker who stays slow and uses normal tools does not differ much, so a baseline works next to prevention and never replaces it.

<!-- keeps the two boxes apart -->

> **Takeaway:** You do not need to know what an attack looks like to notice it. You need to know what normal looks like, and a budget for checking harmless surprises.
