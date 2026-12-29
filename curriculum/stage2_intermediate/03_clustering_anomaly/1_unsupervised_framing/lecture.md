# Unsupervised Framing

> Back to [Lesson 2.3: k-Means Clustering (Unsupervised Learning)](../README.md)

---

## What You Will Learn

- Why labels are often unavailable in security monitoring
- What clustering discovers (behavioural groups without predefined labels)
- Why normal behaviour clusters naturally into dense groups
- Why most attacks appear as outliers far from any cluster centre, and why quiet ones do not

---

## Concept: The Unsupervised Setting

In supervised learning (Lessons 1.2–2.2), every training sample has a label. In the real world:

- Security analysts cannot label every network connection
- New attack types have no historical labels
- Zero-day exploits have no signature and no labelled examples yet

Unsupervised learning finds structure without labels. K-Means groups samples by similarity. The insight: normal traffic is **repetitive and predictable** — same devices, same services, same ports, day after day. This repetition creates dense clusters. Attacks are **unusual** — different traffic patterns, unexpected ports, abnormal volumes — and most appear far from the dense normal clusters. A quiet attack that copies normal traffic stays close to them, so distance alone never catches everything.

<div class="lecture-visual">
  <img src="/static/lecture_assets/cluster_no_labels.png" alt="Scatter plot of 3000 connections in 2D PCA space, all points coloured grey. No legend, no class labels. A small note in the corner reads 'No colours. No classes. Just shape.'">
  <div class="vis-caption">What an analyst actually sees on day one: 3,000 connections and zero labels. No prebuilt categories to lean on, just the shape of the data.</div>
</div>

<div class="lecture-visual">
  <img src="/static/lecture_assets/cluster_truth_revealed.png" alt="The same PCA scatter as the previous figure, now coloured by the hidden true class. Four dense clouds of small points are the normal behaviours: web 900, dns 800, remote_admin 650 and file_transfer 560. Larger outlined points are the attacks, 30 each: orange port_scan, green exfil and red DoS. Many attacks lie outside the clouds and some lie inside them.">
  <div class="vis-caption">Truth revealed: the dense parts of the grey cloud are four normal behaviours. The 90 attacks (3%) are scattered around them, and the quiet ones sit inside. PCA keeps only two of the six dimensions, so remote admin and file transfer overlap in this picture.</div>
</div>

> **Want to go deeper?** [Anomaly detection (Wikipedia)](https://en.wikipedia.org/wiki/Anomaly_detection)

---

## Concept: Why Normal Behaviour Clusters

Imagine monitoring a corporate network:

- Web browsing: port 443, small requests, large downloads, short duration → cluster A
- DNS: small packets, UDP, frequent, port 53 → cluster B
- Remote administration: few connections, moderate bytes, very long sessions → cluster C
- File server uploads: internal IPs, large bytes sent, long duration → cluster D

**Where each behaviour lives in the (`connection_rate`, `bytes_sent`) plane**

| Cluster              | What it represents                         | Typical `connection_rate` | Typical `bytes_sent`   |
|:---------------------|:-------------------------------------------|:--------------------------|:-----------------------|
| **A: web browsing**  | many small interactive HTTP/HTTPS sessions | **moderate** (~12)        | **moderate** (~8,000)  |
| **B: DNS**           | a steady stream of tiny lookups            | **higher** (~35)          | **tiny** (~900)        |
| **C: remote admin**  | a few long SSH or RDP sessions             | **low** (~4)              | **moderate** (~12,000) |
| **D: file transfer** | uploads to a file or backup server         | **low** (~5)              | **high** (~65,000)     |

Each behaviour occupies its **own region** of the feature space, so K-Means can pull them into separate clusters without ever being told what "web" or "DNS" means. A and C are close in this plane. The other features, such as session length, separate them. Anything that lands far from all four regions is the interesting part: the candidate anomaly.

<div class="lecture-visual">
  <img src="/static/lecture_assets/cluster_attack_signatures.png" alt="Three panels, one per attack. Each panel compares an attack, drawn as large coloured dots, with the normal behaviour it starts from, drawn as small grey dots; a dashed line marks the highest normal value. Port scans against web on unique_dest_ports: 4 of 30 are above the line. Exfiltration against file_transfer on bytes_sent: 24 of 30 are above it. DoS against dns on connection_rate: 20 of 30 are above it.">
  <div class="vis-caption">Each attack has its own tell: port scans by destination ports, exfiltration by bytes sent, DoS by connection rate. The dots left of the dashed line are the quiet attacks. One feature alone misses many port scans, so the distance over all six features matters.</div>
</div>

These patterns are stable and reproducible. Any connection that doesn't fit any of these known patterns is worth investigating.

---

## Concept: The Dataset

The dataset has 3000 samples with the true labels hidden (simulating an unlabelled dataset). 2,910 of them (97%) are normal traffic in the four behaviours above. The other 90 (3%) are attacks: 30 port scans, 30 data exfiltrations and 30 DoS connections. Each attack starts from a normal behaviour and pushes some features away from it by a random amount, so some are loud and some hide. The features are the same network traffic features from Lesson 1.4, but this time we pretend we don't know which samples are benign vs attack.

---

## What Each Task Asks You to Do

### Task 1: Load the Dataset (No Labels)

Create the dataset but pretend the labels don't exist. Print the shape of X (features only) and describe it.

### Task 2: Show That "No Labels" Is Realistic

Print the feature distributions. Can you tell from looking at a scatter plot whether any sample is an attack? (Spoiler: not obviously — that's why we need ML.)

### Task 3: Hypothesis: Normal Flows Form Clusters

Plot a 2D scatter of two features (connection_rate vs bytes_sent) coloured by the true label (reveal labels just for this diagnostic, not for training). Visually confirm that normal traffic is dense and that most attacks sit outside it.

### Task 4 (BONUS) — Describe What You Would Look For

Write 3 comments describing where you would expect the outliers if the dataset contains a few DoS attacks, port scans and data exfiltrations alongside normal traffic.

---

## Expected Outputs

```text
TASK 1 — Unlabelled dataset inspection
Shape: (3000, 6)
Columns: ['connection_rate', 'bytes_sent', 'bytes_received', 'unique_dest_ports', 'duration_seconds', 'failed_connections']

TASK 2 — Feature distributions (can you spot attacks?)
Observation: some features show multimodal distributions (e.g., bytes_sent)
suggesting multiple natural groups exist — even without labels.

TASK 3 — Diagnostic scatter (labels revealed for visualisation only)
Diagnostic scatter created.
```

The scatter plot (connection_rate on x, bytes_sent on a log y axis) shows four dense groups of normal traffic, with the attacks scattered around them:

- **DNS:** lower middle, tiny bytes. The DoS points trail away from it to the bottom right, up to a rate of about 130.
- **File transfer:** top left, high bytes. The exfiltration points sit just above it, up to about 230,000 bytes.
- **Web and remote admin:** left, moderate bytes, side by side. The port scan points drift from web down towards DNS.
- **Quiet attacks:** a few points of each attack type lie inside the normal groups.

---

## Common Mistakes

| Mistake                               | Consequence                                                      | Fix                                |
|:--------------------------------------|:-----------------------------------------------------------------|:-----------------------------------|
| Using labels during K-Means training  | No longer unsupervised — defeats the purpose                     | Never pass labels to KMeans.fit()  |
| Expecting perfect separation          | Clusters will overlap with real data                             | Anomaly detection is probabilistic |
| Forgetting to scale before clustering | Large-scale features (bytes_sent) dominate distance calculations | Always scale before K-Means        |

---

## Where next

- **Do the lab:** [Lab 1: Unsupervised Framing](handson.md)
- **Solution script:** [solution_unsupervised_framing.py](solution_unsupervised_framing.py)
- **Next exercise:** [K-Means and Visualisation](../2_kmeans_and_visualisation/lecture.md)
- **Lesson index:** [Lesson 2.3: k-Means Clustering (Unsupervised Learning)](../README.md)
