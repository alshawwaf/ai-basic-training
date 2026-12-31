# Feature Engineering for URLs

An analyst looks at `http://bank.example@203.0.113.5/verify` and knows at once that something is wrong. A model cannot look. It needs numbers, and somebody has to decide what to count. That work is called feature engineering, and here your security knowledge matters more than the algorithm.

## From an address to eight numbers

A **feature** is one measurable property of the thing you want to classify. In this lesson every URL becomes a row of eight features. Take this address:

`http://bank.example@203.0.113.5/secure-login/verify?token=abc123`

| Feature | How it is counted | Value |
|:--|:--|---:|
| `url_length` | all characters | 64 |
| `num_dots` | dots in the whole address | 4 |
| `has_at_symbol` | 1 if there is an @ | 1 |
| `uses_https` | 1 if it starts with https:// | 0 |
| `num_subdomains` | dots in the host minus one, 0 for an IP address | 0 |
| `has_ip_address` | 1 if the host is an IP address | 1 |
| `num_hyphens` | hyphens in the whole address | 1 |
| `path_length` | characters between host and question mark | 20 |

The model receives `[64, 4, 1, 0, 0, 1, 1, 20]` and nothing else. It never sees the word "bank". Anything you do not count is lost at this point, and no amount of training brings it back.

## Why these eight

Each feature stands for a method that attackers use. In the host part of an address, a browser treats everything before an @ as a user name, so the example above opens 203.0.113.5. Hyphens make a stranger's domain look familiar, as in `secure-login-bank.example`.

Subdomains do the same: `bank.example.login.attacker.example` starts with the name of the bank, but the end of the host decides who owns it. On a narrow phone screen that end may not be visible. Long paths have room for more borrowed words, or for a second address to which the page forwards the visitor.

HTTPS is the odd one out. A padlock says that the connection is encrypted, not that the owner is honest. By the end of 2020, 84% of phishing sites already used TLS, according to PhishLabs in the [APWG report for that quarter](https://docs.apwg.org/reports/apwg_trends_report_q4_2020.pdf). Its absence is a weak warning; its presence proves nothing.

## How to see whether a feature helps

Compare the two classes before you train anything. The lab generates 1,000 URLs, half of them phishing, and calculates the average of each feature per class.

| Feature | Legitimate | Phishing |
|:--|---:|---:|
| `url_length` | 49.6 | 79.8 |
| `path_length` | 17.0 | 34.2 |
| `num_hyphens` | 0.42 | 1.41 |
| `uses_https` | 0.82 | 0.63 |

An average hides the spread, so look at the whole distribution too. In the picture the peaks of both classes sit in different places, and still they overlap everywhere.

<div class="lecture-visual"><img src="/static/lecture_assets/logreg_feature_distributions.png" alt="Four histograms of the lab data: URL length, number of dots, number of subdomains and path length, each for legitimate and phishing URLs. The phishing values lie further right, but all four pairs overlap."><div class="vis-caption">Four features of the 1,000 lab URLs, split by class. Phishing lies further to the right every time, yet no single cut separates the classes.</div></div>

The best cut on `url_length` alone puts 80% of the URLs on the right side. With dots alone it is 69%. All eight features together reach 89.5% on new URLs in the next part of the lesson. Weak hints add up when they do not all fail on the same URL.

## What generated data can and cannot show

The URLs in the lab are numbers drawn at random around chosen averages. That keeps real phishing links out of the training folder, and everybody gets the same result. It also makes the task tidier than reality: each feature is drawn on its own, and exactly half of the URLs are phishing. In real mail, attacks are rare. Check the share of each class first, because it decides how you may read every later result.

> **Security angle:** Attackers read the same articles. Once a filter counts hyphens, they register a short domain without any. So features age, like signatures. Ask of each one: what would it cost the attacker to avoid it? A hyphen costs nothing. A domain with five years of clean history is much harder to get, so domain age is often a stronger feature than the look of the address.

<!-- keeps the two boxes apart -->

> **Takeaway:** A model knows only what you count for it. Choosing what to count is security work, and that is why your knowledge has a place in every AI project.
