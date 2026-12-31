# Batch Size Effects

A network does not read all its training rows before it corrects itself. It reads a portion, corrects, and reads the next. The size of that portion is the batch size. It decides two things: how many corrections you get, and how reliable each one is.

## Many rough corrections or few exact ones

The lab has 1,600 training rows. With a batch size of 32, one epoch gives 50 corrections. With all 1,600 rows in one batch it gives a single one. The lab trains three batch sizes for 30 epochs each and keeps everything else the same:

| Batch size | Corrections in 30 epochs | Training accuracy | Validation accuracy |
|--:|--:|--:|--:|
| 32 | 1,500 | 0.963 | 0.8975 |
| 512 | 120 | 0.847 | 0.8150 |
| 1,600 (full batch) | 30 | 0.761 | 0.7325 |

A small batch is like asking 32 people for directions: quick, and roughly right. The full batch asks everybody and gets the exact direction, but it takes one step where the small batch takes fifty, for the same number of answers.

<div class="lecture-visual">
  <img src="/static/lecture_assets/hp_batch_results.png" alt="Bar chart of the final validation accuracy. Batch size 32 with 1,500 corrections reaches 0.8975, 512 with 120 corrections reaches 0.8150, and the full batch of 1,600 with 30 corrections reaches 0.7325.">
  <div class="vis-caption">Validation accuracy in the lab after 30 epochs. All three networks saw every row 30 times, but the number of corrections is very different.</div>
</div>

## A fair comparison changes the picture

It is tempting to read the table as "large batches are worse". Look at the training accuracy: the large-batch networks do badly on the rows they have trained on, too. They are not finished.

We ran the lab's network again and gave every batch size about 1,500 corrections instead of 30 epochs. The batch of 512 then needs 375 epochs and reaches 0.8775. The full batch needs 1,500 epochs and reaches 0.8700. Most of the gap is gone. In the lab, the batch size hurt because the number of epochs was fixed, not because large batches cannot learn.

> **Note:** When you compare batch sizes, compare the same number of corrections, or let early stopping end each run. With a fixed number of epochs you mostly measure who was allowed to finish.

## Why a little noise can help

Small batches give a rough direction, a slightly different one each time. This noise can be useful. Keskar and colleagues (2017) found that large batches often end in narrow valleys of the loss, and small batches in wide ones. In a narrow valley, a small shift in the data raises the loss steeply. In a wide one it barely matters.

<div class="lecture-visual">
  <img src="/static/lecture_assets/hp_sharp_vs_flat.png" alt="A loss curve with two valleys of about the same depth. Left, a wide valley labelled 'Flat minimum (small-batch training), robust to perturbation'. Right, a very narrow valley labelled 'Sharp minimum (large-batch training), poor generalisation'.">
  <div class="vis-caption">Two valleys of about the same depth. This is a drawing of the idea; how much of the effect it explains in practice is still debated.</div>
</div>

## Choosing a batch size

Start with 32 or 64 for small data sets and go up when training is too slow. A GPU works on many rows at once, so larger batches shorten each epoch until its memory is full. When you raise the batch size, you usually raise the learning rate as well, often by the same factor, because fewer corrections must cover the same distance.

## Security angle: batches without an attack

Attacks are rare. If 1% of your rows are attacks, 72% of all batches of 32 contain none. Those corrections teach the network one thing: everything is benign. With batches of 256 only 8% are empty.

So for rare attacks, a very small batch size can hide the class you care about. Three remedies work: a larger batch, a higher weight for attack rows (`class_weight` in Keras), or repeating attack rows in the training data. Check the result with recall, because accuracy stays high even when every attack is missed.

> **Takeaway:** Batch size trades the number of corrections against the quality of each one. Compare batch sizes after the same number of corrections, not the same number of epochs.
