# Lab: Accuracy Trap

First you calculate the score of a detector that does nothing. Then, as an option, you train a real model that falls into the same trap.

## 1. Set up the scenario

Open `class_balance.py` from the step before, or start a new file. This part needs no data, only the numbers of a small invented network:

```python
normal_count = 950
attack_count = 50
total = normal_count + attack_count
```

## 2. Score the detector that does nothing

The naive model answers "normal" every time. It is right for every normal connection and wrong for every attack.

```python
naive_accuracy = normal_count / total
attack_recall = 0.0
```

Before you go on, say both figures aloud as if a customer had asked for them. Which one would you put on a slide?

## 3. Print both figures

```python
print("\n--- Simulated Security Dataset ---")
print(f"Normal connections : {normal_count:4d}  ({normal_count/total*100:.1f}%)")
print(f"Attack connections : {attack_count:4d}   ({attack_count/total*100:.1f}%)")
print()
print("A naive model (always predicts 'normal'):")
print(f"  Accuracy       : {naive_accuracy*100:.1f}%   <- looks great")
print(f"  Attacks caught :  {attack_recall*100:.1f}%   <- completely useless")
print()
print("This is why accuracy alone is a dangerous metric in security.")

print("\nDone: you counted the classes and saw what accuracy can hide.")
```

```text
--- Simulated Security Dataset ---
Normal connections :  950  (95.0%)
Attack connections :   50   (5.0%)

A naive model (always predicts 'normal'):
  Accuracy       : 95.0%   <- looks great
  Attacks caught :  0.0%   <- completely useless

This is why accuracy alone is a dangerous metric in security.
```

Compare the last two figures. They describe the same detector on the same day. A report that shows only the first one is not wrong, but it leaves out the part the customer pays for.

Now set `attack_count` to 1. Accuracy climbs to 99.9% and the detector is as blind as before. Set it back to 50.

## 4. Optional: watch a real model do it

This part is not in the solution file. It repeats one position of the slider on the Explore page: 85% of the 8s are gone, so 26 remain.

```python
import numpy as np
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, recall_score
from sklearn.model_selection import train_test_split

digits = load_digits()
np.random.seed(42)
eights = np.random.choice(np.where(digits.target == 8)[0], size=26, replace=False)
rows = np.concatenate([eights, np.where(digits.target != 8)[0]])
X = digits.data[rows]
y = (digits.target[rows] == 8).astype(int)   # 1 = an 8, 0 = anything else

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, random_state=42, stratify=y)
model = LogisticRegression(max_iter=200, random_state=42).fit(X_train, y_train)
answers = model.predict(X_test)
print(f"Accuracy: {accuracy_score(y_test, answers):.1%}")   # 98.0%
print(f"Recall  : {recall_score(y_test, answers):.1%}")     # 37.5%
```

The label is now a yes/no question: is this an 8? The model is tested on 30% of the data it has never seen. Only eight images there are an 8, and it finds three. Change `size` to 174 to train with all of them, and recall goes up to 77%. A warning about the number of iterations is harmless. The next two lessons explain training and splitting in detail.

## Compare with the solution

Parts 1 to 3 are the security scenario of the solution file. There it stands between the counts and the bar chart, so the order of your output may differ. The figures are the same.
