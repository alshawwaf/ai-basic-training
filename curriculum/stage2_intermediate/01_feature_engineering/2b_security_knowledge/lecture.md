# Security Knowledge

You know that a connection to port 3389 deserves a second look and one to port 443 usually does not. The model sees two numbers. If you write what you know into a column, the model can use it from the first row on. This is the part of the work where a security engineer is ahead of a data scientist.

## A port number is a name

To a linear model, 3389 is a little more than 3,000 steps above 443, and each step counts the same. No such scale exists. In the lab, the raw port number has a correlation of only 0.11 with BLOCK.

Now replace each port with a score from 1 (routine) to 5 (often attacked). The column has the same source, but its order means something, and the correlation rises to 0.44. No other numeric column in this lesson follows BLOCK as closely.

| Port | Service | Score | Why | Blocked in the lab |
|:--|:--|--:|:--|--:|
| 80, 443 | HTTP, HTTPS | 1 | Normal web traffic | 18% |
| 53, 8080 | DNS, web proxy | 2 | Tunnels, admin pages | 35% |
| 22 | SSH | 3 | Useful and often attacked | 65% |
| 21 | FTP | 4 | Password in clear text | not in the log |
| 3389 | RDP | 5 | Full remote control | 79% |

The last column was not used to set the scores. It confirms them: the share of blocked connections rises with every step. Ports outside the table get a 3 below 1024 and a 1 above.

```python
port_risk_map = {80: 1, 443: 1, 53: 2, 8080: 2, 22: 3, 21: 4, 3389: 5}
```

## The score is your judgement, so write it down

Nobody measured that RDP is exactly five times as risky as HTTPS. The score is an opinion with an order, and that is fine as long as three things are true:

- The order is right: a higher score means more risk to you.
- The table fits the network. In a company that runs SSH all day, a 3 for port 22 may be too high.
- You set the scores from experience, not from the labels of the test data. Copying the labels into the score is leakage again.

Keep the table in one place, with a short reason for each entry. When the network changes, someone can then correct it.

## Time is knowledge too

A timestamp is a long piece of text that no two rows share. The hour is better, but as a plain number it fails: in the lab, `hour_of_day` has a correlation of almost exactly 0 with BLOCK. Both early morning and late evening are risky, and a straight line cannot describe that. Hour 23 and hour 0 also sit at opposite ends of the scale, although they are neighbours.

What you know is simpler: is anybody at work? `is_business_hours` is 1 from Monday to Friday, 09:00 to 17:59, and 0 otherwise. In the lab the firewall blocks 20% of the connections in working hours and 37% outside them.

The picture shows how the 2,000 connections divide, and that traffic outside working hours is also faster on average.

<div class="lecture-visual"><img src="/static/lecture_assets/fe_business_hours.png" alt="Two bar charts. Connections: 540 in business hours and 1,460 off hours. Average bytes per second: 4,700 in business hours and 5,520 off hours."><div class="vis-caption">Off hours fill most of a week, so they hold more connections. The higher speed comes from the larger share of hostile traffic in this generated log.</div></div>

Check the time zone before you build such a flag. Many devices log in UTC, and an office in Tel Aviv or New York then starts work at the "wrong" hour.

> **Security angle:** Every fixed rule can be avoided. An attacker who moves RDP to port 50000 gets a score of 1, and command-and-control traffic often hides on 443. A port score is a good first hint and a poor only witness. Combine it with behaviour, and with application identification from the firewall, which looks at the traffic and not at the port.

<!-- -->

> **Takeaway:** A small lookup table that holds your experience can beat every raw column in the log. In the lab it lifts the port from 0.11 to 0.44.
