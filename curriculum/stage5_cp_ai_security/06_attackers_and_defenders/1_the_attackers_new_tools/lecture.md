# The Attacker's New Tools

"Can AI hack us now?" is often the first question a CISO asks. The honest answer has two halves. Attackers with a model write better, sound real and work faster. They still need a way in and a way out, and that is where your controls stand.

## Phishing lost its tells

Bad grammar used to give a phishing mail away. A model writes clean text in any language and adds what it finds about the target online. In a [study with 101 people](https://arxiv.org/abs/2412.00586), mails written and sent by a model did as well as those of human experts.

<div class="lecture-visual"><img src="/static/lecture_assets/ad_click_rates.png" alt="Bar chart of the share of people who clicked. Ordinary phishing 12 percent, human experts 54 percent, AI alone 54 percent, AI with a human 56 percent."><div class="vis-caption">Share of the participants who clicked the link. The model did not beat the experts. It matched them without their working hours. Source: Heiding and others, 2024.</div></div>

That is the pattern behind most of this lesson: old quality, new price. Your phishing classifier from the lesson Logistic Regression still works, because it looked at the address of the link and not at the spelling.

## Voices and faces can be copied

Three well documented cases, as the police and the press reported them:

| Case | What happened | Loss |
|:--|:--|:--|
| **Hong Kong, January 2024** | A finance employee joined a video meeting. [Police said](https://hongkongfp.com/2024/02/05/multinational-loses-hk200-million-to-deepfake-video-conference-scam-hong-kong-police-say/) everybody else in it was fake | About HK$200 million in 15 transfers |
| **Italy, February 2025** | The cloned voice of the defence minister asked business leaders [for urgent help](https://cyprus-mail.com/2025/02/12/italian-police-freeze-cash-from-ai-voice-scam-that-targeted-business-leaders) | Nearly €1 million, found and frozen by police |
| **Ferrari, July 2024** | A cloned voice of the CEO called a manager, who [asked about a book](https://fortune.com/2024/07/27/ferrari-deepfake-attempt-scammer-security-question-ceo-benedetto-vigna-cybersecurity-ai/) | None. The caller hung up |

The engineering firm Arup later [said it was the victim](https://scmp.com/news/hong-kong/law-and-crime/article/3263151/uk-multinational-arup-confirmed-victim-hk200-million-deepfake-scam-used-digital-version-cfo-dupe) in Hong Kong. It also said that [no internal system was compromised](https://www.enr.com/articles/58676-arup-identified-as-deepfake-phishing-scheme-victim). Nobody broke in. Somebody was asked to pay.

Keep the proportion. For 2025 the FBI counted [22,364 complaints that mention AI](https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf), with losses of $893 million. In business email compromise, about $30 million of $3.05 billion was reported as AI-related, or 1%. The FBI adds that many victims may not notice the AI.

## Malware, flaws and agents

Only a few reports show what models do inside an attack:

- **Malware:** Check Point Research traced the Linux framework VoidLink to [one developer with an AI coding tool](https://research.checkpoint.com/2026/ai-threat-landscape-digest-january-february-2026/). It had over 88,000 lines, and the first working version took about a week.
- **Flaws:** In May 2026 Google reported the first zero-day that it believes [was developed with AI](https://cloud.google.com/blog/topics/threat-intelligence/ai-vulnerability-exploitation-initial-access). It bypassed a second factor, and it still needed a valid password.
- **Agents:** In September 2025 a group that Anthropic links to China used [an agent against about 30 organisations](https://www.anthropic.com/news/disrupting-AI-espionage). The model did 80 to 90% of the work, and a few attacks succeeded. People still chose the targets and approved the key steps.

The agent also invented results, such as passwords that did not work. In November 2026 Google described [a server that found and exploited flaws without a person](https://cloud.google.com/blog/topics/threat-intelligence/agentic-threat-activity-crosses-a-significant-threshold). That finding rests on one exposed machine.

## What did not change

The British NCSC expects AI to improve known techniques [rather than create new ones](https://www.ncsc.gov.uk/report/impact-ai-cyber-threat-now-2027). Google's November report says the same about entry: stolen passwords and unpatched systems.

<div class="lecture-visual"><img src="/static/lecture_assets/ad_attack_path.png" alt="Five stages of an attack from left to right: research, entry, movement, collection and exit. Above each stands what AI speeds up, below each the control that still stops it."><div class="vis-caption">Above the path, what a model speeds up. Below it, the control that still applies. A drawing that sums up the reports named in this lecture, not a measurement.</div></div>

What shrinks is your time. In Google's November report, a working exploit for one flaw existed within a day of its disclosure. A monthly patch round is slow against that.

> **Security angle:** Translate the headline into a control. "AI wrote the exploit" means: how fast does IPS get a protection, and how fast do you patch? "An agent moved through the network" means: segmentation, and an alert on login attempts at machine speed. Agents are fast and noisy, and noise is something a sensor can see.

<!-- -->

> **Takeaway:** AI made the attacker's work cheaper and faster, not different in kind. Each case above still passed a door that somebody could have closed.
