# Pixels Are Numbers

You look at a handwritten 7 and recognise it at once. A model cannot look. It receives 64 numbers in a row and has to find the 7 in them. This lecture follows one image from paper to that row, and shows what gets lost on the way.

## Where the numbers come from

The digits were written by hand on paper forms and scanned as black and white images of 32 by 32 dots. Each image was then cut into blocks of 4 by 4 dots. For each block, someone counted how many of its 16 dots were black. That count is the value of one pixel: 0 is empty paper, 16 is full ink.

So a pixel here is a measurement, like bytes per second or failed logins per hour. Someone decided what to count and how coarsely. The result is an image of 8 by 8 values, small enough to print on one screen and still readable for most people.

## From a grid to one row

The model takes one more step away from the picture. It reads the grid row by row and puts all 64 values behind each other. The figure shows the same 0 three times: as an image, as a grid and as the flat row.

<div class="lecture-visual">
  <img src="/static/lecture_assets/model_sees_pipeline.png" alt="A handwritten 0 as an image, the same digit as an 8 by 8 grid of numbers, and one flat row of 64 numbers below">
  <div class="vis-caption">The first image of the dataset in three forms. Only the bottom one, the flat row of 64 numbers, reaches the model.</div>
</div>

Each place in the row has a fixed name, from `pixel_0` to `pixel_63`. Two short sums lead back to the grid, counting rows and columns from 0:

```python
row = 52 // 8   # whole-number division: 6
col = 52 % 8    # remainder: 4
```

`pixel_52` therefore sits in row 6, column 4, near the bottom and right of the centre. You will meet it again, because it turns out to be the pixel with the strongest link to the digit.

<div class="lecture-visual">
  <img src="/static/lecture_assets/model_sees_index_grid.png" alt="An 8 by 8 grid in which each cell shows its place in the flat row, from 0 to 63, with cell 52 marked">
  <div class="vis-caption">The place of each pixel in the flat row. Neighbours on the left and right stay together. The pixel below is eight places further on.</div>
</div>

## What gets lost in the row

In the flat row, up, down, left and right are gone. The model does not know that `pixel_52` and `pixel_60` touch. We tested this: we shuffled the 64 columns, in the same way for all images, and trained again. The model scored 96%, as before. To you the shuffled images would be noise.

The model relies on something else instead: each column must always mean the same thing. We took digits it had never seen and moved each one a single pixel to the right. You would hardly notice. The model fell from 96% to 43% correct, because every value now stood in the wrong column.

> **Note:** Small random changes do far less harm. We gave one pixel per image a random new value. Fewer than 2 in 100 answers changed, because the model weighs all 64 numbers together.

The lesson Convolutional Neural Networks shows a kind of model that does look at neighbours.

## When a column changes its meaning

> **Security angle:** A log source gets an update and now writes one extra field at the front. No line is missing and no error appears, but every value has moved one column. The model reads the port as the byte count and the byte count as the duration. That is the shifted digit again. When a detection model turns bad overnight, check the parser before you blame the model.

<!-- keeps the two boxes apart -->

> **Takeaway:** To a model everything is a row of numbers with a fixed order. It does not know what the numbers mean, so somebody has to make sure that each column keeps its meaning.
