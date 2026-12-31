# The Baseline to Beat

A detector scores 98.6% accuracy. Is that good? You cannot say until you know what a model gets for doing nothing. The lesson What is Machine Learning? showed the trap: always answer "benign", and you are right most of the time. Here you turn that useless model into a tool, the baseline that every real model has to beat.

## The free score depends on the traffic

A model that always names the most common class is right as often as that class appears. So the rarer the attacks, the higher the score it gets for free. These are five data sets and the accuracy you reach on them without looking at a single event:

| Data set | Share of attacks | Accuracy for doing nothing |
|:--|--:|--:|
| Credit card payments (fraud) | 0.17% | 99.83% |
| The data of this lab | 5.0% | 95.0% |
| SMS messages (spam) | 13.4% | 86.6% |
| Network flows, CICIDS2017 | 19.7% | 80.3% |
| URLs, PhiUSIIL (phishing) | 42.8% | 57.2% |

The same "90% accurate" is a real achievement on the URLs and worse than nothing on the card payments. Live traffic usually holds far fewer attacks than such a collection, so in production the free score sits even closer to 100%.

<div class="lecture-visual"><img src="/static/lecture_assets/me_imbalance_bar.png" alt="Bar chart of the 10,000 events in the lab: 9,500 benign and 500 attacks. A note says that a model that always says benign already scores 95% accuracy."><div class="vis-caption">The data of all five labs in this lesson: 10,000 simulated network events, of which 500 are attacks. The tall bar alone is worth 95% accuracy.</div></div>

## Let scikit-learn build the baseline

You do not have to write the useless model yourself. `DummyClassifier` ignores the features and only counts the classes in the training data. With `most_frequent` it always answers with the larger one:

```python
dummy = DummyClassifier(strategy='most_frequent')
dummy.fit(X_train, y_train)
print(dummy.score(X_test, y_test))   # 0.95, and no attack found
```

Train it first, before any real model. It takes a second, and it gives you the number that everything else is compared with. It also tests your report: if the dummy looks good in it, the report shows the wrong figures.

## What the trained model adds

In the lab you train a logistic regression on the same data and put both models side by side. The picture shows two bars for each model. Compare the accuracy bars first, then the bars for recall, the share of real attacks that were caught.

<div class="lecture-visual"><img src="/static/lecture_assets/me_dummy_vs_lr.png" alt="Two groups of bars. DummyClassifier: accuracy 0.95, attack recall 0.00. LogisticRegression: accuracy 0.99, attack recall 0.77."><div class="vis-caption">Results on the 2,000 test events of the lab. Accuracy puts the two models 3.6 points apart. Recall shows that one is a detector and the other is not.</div></div>

Accuracy says 0.950 against 0.986, almost a draw. Recall says 0 against 77 of 100 attacks. The accuracy of the trained model also hides something else: 23 attacks still get through.

## When the better model scores worse

Now move the trained model to a network where attacks are rarer. Assume it keeps its habits: it catches 77% of the attacks and raises 6 false alarms per 1,900 benign events. At one attack in 1,000 events its accuracy is 99.66%. The model that does nothing reaches 99.90%.

The useful model loses. Below about four attacks in 1,000 events, its few false alarms cost more accuracy points than its catches earn. Anyone who picks by accuracy would switch the detection off. That is why the attack class needs its own figures, and the rest of this lesson builds them.

> **Security angle:** A data sheet says "99.9% accurate" and a customer is impressed. Ask how many of the test events were attacks. If it was one in 1,000, doing nothing scores the same. Then ask for two counts from the same test: attacks caught, and false alarms. A vendor who measured properly has both at hand. If only the accuracy is available, nobody has shown yet that the product detects anything.

<!-- keeps the two boxes apart -->

> **Takeaway:** An accuracy means nothing without the score of a model that does nothing. Put that baseline beside every result, and count the attacks separately.
