# Build and Train a CNN

The Dense network of the first lab misreads 9 of 100 digits. Can a network with filters do better on the same 6,000 images? It can: about 3 of 100. This step puts the pieces together and shows where the gain comes from, and what it costs.

## Two halves with two jobs

A CNN for images has two parts. The first finds features, with two rounds of filter and pooling. The second decides, with the Dense layers you know. The picture shows both, with the shape of the data below every layer.

<div class="lecture-visual"><img src="/static/lecture_assets/cnn_full_architecture.png" alt="Upper row, feature extractor: input 28 by 28 by 1, Conv2D 32, pooling, Conv2D 64, pooling 5 by 5 by 64. Lower row, classifier head: Flatten 1600, Dense 128, Dense 10."><div class="vis-caption">The network of the lab. Height and width shrink from 28 to 5 while the number of maps grows from 1 to 64: less "where", more "what".</div></div>

The second round of filters does not see the image. It reads the 32 maps of the first round, so it works with combinations of edges. One value after its pooling depends on a region of 10 × 10 pixels, a good part of a digit. That is how small filters build up to curves and loops.

`Flatten` then lays the 64 maps of 5 × 5 into one list of 1,600 numbers. Flattening did harm in the first step, because it threw the arrangement away before anything had looked at it. Here it comes after the filters have done their work.

## Where the parameters sit

Weight sharing makes the filters cheap, yet the whole CNN has more parameters than the Dense network. The table shows why.

| Layer | Parameters | Share |
|:--|--:|--:|
| `Conv2D(32)` | 320 | 0.1% |
| `Conv2D(64)` | 18,496 | 8.2% |
| `Dense(128)` | 204,928 | 91.1% |
| `Dense(10)` | 1,290 | 0.6% |
| Total | 225,034 | 100% |

The Dense layer after `Flatten` connects 1,600 values with 128 neurons, and that costs nine tenths of the total. So the CNN is not better because it is smaller. It is better because its few filter weights use the arrangement of the pixels.

A third convolutional layer proves the point. It shrinks the maps to 3 × 3, so `Flatten` delivers only 576 values and the total drops to 130,890. The accuracy stays about the same, 0.967 against 0.969.

## What training shows

The lab trains for five epochs. The curves tell you two things: how fast the network learns and whether it learns by heart.

<div class="lecture-visual"><img src="/static/lecture_assets/cnn_training_curves.png" alt="Loss and accuracy over 5 epochs. The training loss falls from 1.0 to below 0.1, the validation loss from 0.3 to 0.1. Both accuracies end near 0.97."><div class="vis-caption">Most of the learning happens in the first two epochs. After that the curves flatten, and training and validation stay close, so there is no sign of overfitting yet.</div></div>

The final test score is 0.969 against 0.907. Six points sound small. Look at the errors instead: they fall from about 9% to about 3%, so two thirds of the mistakes are gone.

The CNN also costs more. It multiplies its filters at hundreds of positions, so each epoch takes longer than one of the Dense network. With all 60,000 images it reaches about 0.99.

One mistake teaches a lot here. If you forget `Flatten`, Keras still builds the model, because a Dense layer accepts a grid and works on its last axis only. The output is then a 5 × 5 grid of answers instead of one, and training stops with a shape error. Read the shape column of `summary()` before you train.

> **Security angle:** Turn points of accuracy into cases before you judge them. Suppose a classifier sorts 10,000 files a day. At 9% errors, 900 land in the wrong pile; at 3%, 300. The better model saves an analyst 600 corrections every day. If it sorts 20 files a day, the simpler model may be the better buy.

<!-- -->

> **Takeaway:** Filters find the features, Dense layers make the decision. On the same data the CNN makes a third of the mistakes, because it uses where the pixels are.
