# Lab: Choosing K

You run K-Means for every K from 2 to 10, compare two scores, and defend your choice. You need about 20 minutes and the file `traffic_data.py` from the lab Learning Without Labels.

## Step 1: Measure the inertia (Task 1)

Create `03_choosing_k.py` next to `traffic_data.py`.

```python
import matplotlib.pyplot as plt
import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_samples, silhouette_score
from sklearn.preprocessing import StandardScaler
from traffic_data import X

X_scaled = StandardScaler().fit_transform(X)
k_values = list(range(2, 11))
models = [KMeans(n_clusters=k, random_state=42, n_init=10).fit(X_scaled)
          for k in k_values]
inertias = [m.inertia_ for m in models]
for k, value in zip(k_values, inertias):
    print(f"K={k:<3} inertia {value:8.1f}")
```

```text
K=2   inertia  12980.1
K=3   inertia   8776.3
K=4   inertia   6773.1
K=5   inertia   6021.3
K=6   inertia   5299.5
K=7   inertia   4764.6
K=8   inertia   4431.6
K=9   inertia   4021.4
K=10  inertia   3714.4
```

From 3 to 4 groups you gain about 2,000, from 4 to 5 only 752. The bend is at K=4.

Compare inertia only within one data set. It grows with the number of rows and depends on the scaling, so 6,773 is neither good nor bad on its own.

## Step 2: Measure the silhouette (Task 2)

The score compares pairs of connections, so 3,000 rows mean millions of pairs. A sample of 1,000 is faster and precise enough.

```python
scores = [silhouette_score(X_scaled, m.labels_, sample_size=1000, random_state=42)
          for m in models]
for k, value in zip(k_values, scores):
    print(f"K={k:<3} silhouette {value:.4f}")
best_k = k_values[np.argmax(scores)]
print("Highest silhouette at K =", best_k)
```

```text
K=2   silhouette 0.3020
K=3   silhouette 0.4214
K=4   silhouette 0.4660
K=5   silhouette 0.4613
K=6   silhouette 0.4152
K=7   silhouette 0.3933
K=8   silhouette 0.3781
K=9   silhouette 0.4034
K=10  silhouette 0.3764
Highest silhouette at K = 4
```

Note the small rise at K=9. A later peak can come from one tight little group, so never read only the last values.

## Step 3: Draw both curves

```python
fig, (left, right) = plt.subplots(1, 2, figsize=(12, 4))
left.plot(k_values, inertias, 'o-')
left.set_title('Inertia: look for the bend')
right.plot(k_values, scores, 's-')
right.set_title('Silhouette: look for the peak')
plt.show()
```

## Step 4: Decide and give your reasons (Task 3)

K=5 is only 0.005 behind, so the score alone is a weak argument. Look at the average connection of the fifth group:

```python
for m in (models[2], models[3]):               # K=4 and K=5
    print(X.groupby(m.labels_).mean().round(1).to_string())
print("Chosen K: 4")
```

In the second table, one group stands out by 2.5 failed connections on average. The others have 0.4 or 0.5. That is a side effect of failures, not a fifth behaviour. Write your reason as a comment: bend, peak, and four behaviours you can name.

## Step 5: Look inside the score (bonus, Task 4)

A silhouette diagram draws one bar for each connection, sorted within its cluster.

```python
sample = np.random.choice(len(X_scaled), 500, replace=False)
labels = models[2].labels_[sample]
values = silhouette_samples(X_scaled[sample], labels)

start = 0
for c in range(4):
    bars = np.sort(values[labels == c])
    plt.barh(range(start, start + len(bars)), bars, height=1.0, label=f'Cluster {c}')
    start += len(bars)
plt.axvline(values.mean(), color='black', linestyle='--')
plt.xlabel('Silhouette')
plt.legend()
plt.show()
```

Short bars are connections close to another cluster. A bar to the left of zero would mean the wrong cluster. With K=4 there should be hardly any.

## Check your work

The solution prints the same two tables and also chooses K=4. It trains the models twice, once for each score, and saves its plots as pictures.
