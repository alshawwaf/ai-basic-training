# Conv2D and MaxPooling

How do you find a pattern when you do not know where it will appear? A content inspection engine moves a short signature along the traffic until it matches. A convolutional layer does the same on an image, with one difference: nobody writes its signatures. It learns them.

## One small filter, used everywhere

A **filter** is a small grid of weights, usually 3 × 3. It lies on one corner of the image, multiplies its nine weights by the nine pixels below it and adds up the products. A bias is added, and the result is one number. Then the filter moves on by one pixel and repeats this until it has covered the image.

The results form a new grid, the **feature map**. A high value means: here is what I look for. The picture shows three positions of one filter. In the violet window the sum is:

8 + 2 × 5 + 6 − 3 − 2 × 9 − 4 = −1

<div class="lecture-visual"><img src="/static/lecture_assets/cnn_filter_slide.png" alt="A 6 by 6 grid of numbers with three outlined 3 by 3 windows, a 3 by 3 filter with the rows 1 0 -1, 2 0 -2, 1 0 -1, and the 4 by 4 output map. The matching output cells hold -1, -5 and 5."><div class="vis-caption">Three of the 16 positions, each with its result in the same colour. This filter compares the left side with the right side, so it reacts to vertical edges. The bias is 0 here.</div></div>

Between the layers of the lab stands ReLU, which turns negative results into 0. Only matches travel on.

The filter keeps its nine weights at every position. This is **weight sharing**, and it has two effects. A pattern learned in one place is found in every place. And the layer stays small: 32 filters need 32 × 9 weights and 32 biases, 320 numbers in all. A Dense layer with 32 neurons on the same image needs 25,120.

At the start of training the filters hold random numbers. Training shapes them, by the same loop you know from your first network. Some of them become detectors for edges, although nobody told the network what an edge is.

## Pooling keeps the strongest answer

After the filter comes **max pooling**. It cuts each feature map into blocks of 2 × 2 and keeps only the largest value of each block, as the picture shows.

<div class="lecture-visual"><img src="/static/lecture_assets/cnn_max_pooling.png" alt="A 4 by 4 grid in four coloured blocks of 2 by 2, and a 2 by 2 result with the largest value of each block: 3, 4, 2 and 3."><div class="vis-caption">Four values in, one value out. Pooling has no weights and learns nothing. It asks one question: did the filter find something in this block?</div></div>

The map shrinks to a quarter, so later layers have less to calculate. The exact position within a block is lost on purpose. A stroke that moves by one pixel often lands in the same block and gives the same result, and this is a part of the tolerance you saw for shifted digits.

## Work out the shapes before you build

You can predict the size of every layer with two rules. A filter of width *k* makes the image *k* − 1 smaller, because it may not hang over the edge. Pooling halves the size and rounds down.

<div class="lecture-visual"><img src="/static/lecture_assets/cnn_shape_trace.png" alt="Five boxes from left to right: input 28 by 28 by 1, Conv2D with 32 filters 26 by 26 by 32, pooling 13 by 13 by 32, Conv2D with 64 filters 11 by 11 by 64, pooling 5 by 5 by 64."><div class="vis-caption">Two blocks of filter and pooling. The third number is the number of maps: a convolution sets it to its number of filters, and pooling leaves it alone.</div></div>

A larger filter sees more at once but costs more. A 5 × 5 filter has 25 weights instead of 9, so 32 of them need 832 parameters, and the map shrinks to 24 × 24. In practice two layers of 3 × 3 are often preferred to one of 5 × 5: they see the same area with 18 weights instead of 25.

> **Security angle:** The same layer exists for sequences. `Conv1D` slides along one direction, so it can read the bytes of a packet or the characters of a URL. A pattern that starts at byte 40 today and at byte 900 tomorrow triggers the same filter. What it cannot do is look inside encryption: random bytes hold no pattern for any filter.

<!-- -->

> **Takeaway:** A convolutional layer is a set of small learned signatures that are tried at every position. Pooling keeps the strongest match and forgets the exact place.
