# Verify, Do Not Recognise

For years the advice was "train people to spot the fake". Look at the hands, listen for the pause. That race is lost, and you do not need to win it. A payment is safe when the process does not care whether the voice was real.

## Why people lose

A [review of 56 papers](https://doi.org/10.1016/j.chbr.2024.100538) with more than 86,000 participants asked how well people tell fakes from real material. The average was 55.5% right. Guessing gives 50%.

<div class="lecture-visual"><img src="/static/lecture_assets/ad_recognition.png" alt="Accuracy of people for four kinds of material with ranges: voices 62 percent, video 57, pictures 53 and text 52. All four ranges cross the line of guessing at 50 percent."><div class="vis-caption">Dots are averages, bars the 95% range. Every bar crosses the line of a coin toss. Source: Diel and others, 2024.</div></div>

Training and tools raised the result to 65%. That still leaves one wrong answer in three, in a quiet test where people knew that fakes were coming. Your accountant hears the call on a Friday at five, from her boss, with an urgent request.

## Why detectors do not settle it

A detector is a classifier, so everything from the lesson Model Evaluation applies. It learned from yesterday's fakes. On [fakes collected from social media in 2024](https://arxiv.org/abs/2503.02857), open-source detectors lost about half of their score (AUC): 50% for video, 48% for audio, 45% for pictures. Commercial ones did better, but not as well as human forensic experts.

Then comes the arithmetic of rare events. Suppose 5 of 10,000 calls are fake, and a detector finds 90% of them and flags 5% of honest calls. It raises about 500 alarms for 4 or 5 fakes. As a reason to call back, that is useful. As a reason to refuse a customer, it is not.

## Checks that do not need your ears

All good checks share one idea. The attacker chose the channel on which the request arrived, so you confirm on a channel that **you** choose.

<div class="lecture-visual"><img src="/static/lecture_assets/ad_two_channels.png" alt="Above, a request comes from the attacker over a call and the question goes back over the same call to the attacker. Below, the employee takes the number from the company directory and reaches the real director."><div class="vis-caption">Above, the question goes back to whoever is calling. Below, the number comes from your own directory, so the answer comes from the real person.</div></div>

| Check | Stops | Fails when |
|:--|:--|:--|
| **Call back** on the number on file | Cloned voice, fake meeting, stolen mailbox | The number itself was taken over |
| **Second approver**, outside the call | Pressure on one person | Both see only the same forged invoice |
| **Limit or waiting time** for new accounts | The size of the loss | Many small payments |
| **Code word**, agreed in person | Any copy of a voice or face | It is written in a chat or a mail |

Each one fails somewhere, so use two that fail in different places. The FBI recommends [a secret word](https://www.ic3.gov/PSA/2025/PSA251219) for families, and the Ferrari manager invented one on the spot: a question that only the real CEO could answer.

Write the rule down, and let the top sign it. "Nobody will ever be blamed for calling me back" takes away the pressure that every one of these frauds needs.

## The same idea for mail and sign-in

- **Mail:** a [DMARC](https://datatracker.ietf.org/doc/rfc9989/) policy of reject stops strangers from using your exact domain. It does not stop a similar domain or a stolen mailbox. A signed mail proves the key, not the good intention.
- **Sign-in:** a code that a person can read can also be read out. NIST states that [codes typed in by hand are not phishing-resistant](https://pages.nist.gov/800-63-4/sp800-63b/authenticators). A passkey is bound to the name of the real site, so there is nothing to tell a caller.
- **Help desk:** a password reset by phone is the back door of both. Give it the same call back.

> **Security angle:** Ask a customer for the last changed bank account of a supplier: "Who confirmed it, and on which number?" If the number came from the mail that announced the change, the process is open today, with or without AI. This costs you no licence to sell, and it earns the next meeting.

<!-- -->

> **Takeaway:** Do not ask "Is this voice real?" Ask "Would this payment go out if it were not?" The second question has an answer that you control.
