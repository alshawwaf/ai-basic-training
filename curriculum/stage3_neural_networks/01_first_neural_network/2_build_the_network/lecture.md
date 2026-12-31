# Build a Network

You have ten measurements per connection and want one answer: the probability of an attack. How many layers and neurons should sit in between? Your first design decision is the shape of the network. It fixes how many numbers the model can learn, and with that how much it could memorise.

## Layers in a row

In a `Sequential` model the output of one layer is the input of the next. The network of the lab reads ten features, passes them through two hidden layers and ends in one neuron. "Hidden" means that you see neither the input nor the answer there, only values in between.

```python
model = keras.Sequential([
    keras.layers.Dense(64, activation='relu', input_shape=(10,)),
    keras.layers.Dense(32, activation='relu'),
    keras.layers.Dense(1, activation='sigmoid')
])
```

Only the first layer needs `input_shape`, because Keras knows what every later layer receives. The picture shows a smaller network with 4 inputs and 8 hidden neurons. Follow one input: it has a line to every neuron of the next layer. That full wiring is why the layer is called `Dense`.

<div class="lecture-visual">
  <img src="/static/lecture_assets/nn_sequential_wiring.png" alt="Network drawing. Four inputs on the left, eight hidden neurons labelled Dense(8, relu) in the middle, one output neuron labelled Dense(1, sigmoid) on the right. Every input is joined to every hidden neuron and every hidden neuron to the output. Below: 40 parameters plus 9 parameters, 49 in total.">
  <div class="vis-caption">Every line is one weight, and every hidden or output neuron adds one bias. The first layer has 40 parameters, the output layer 9. You build this network in the first lab.</div>
</div>

## Counting what the model can learn

Weights and biases together are the parameters. A `Dense` layer has one weight for each pair of input and neuron, plus one bias for each neuron:

`parameters = inputs × neurons + neurons`

| Layer | Calculation | Parameters |
|:--|:--|--:|
| `Dense(64)` on 10 inputs | 10 × 64 + 64 | 704 |
| `Dense(32)` on 64 inputs | 64 × 32 + 32 | 2,080 |
| `Dense(1)` on 32 inputs | 32 × 1 + 1 | 33 |
| **Whole network** | | **2,817** |

Most parameters sit between the two hidden layers, where wide meets wide. Double both hidden layers to 128 and 64 and the total becomes 9,729, more than three times as many. `model.summary()` prints this table for you.

## How large should it be?

There is no formula for the best size, but there is a sound order of work. Start small, for example with one or two hidden layers of 16 to 64 neurons. Train, and look at the result on data the model has not seen. Add neurons only if the model is weak on its own training data too.

Compare the parameter count with your rows. The lab trains 2,817 parameters on 1,280 rows, so this network already has more parameters than examples. That works, but it means you have to watch for memorising from the first run on. With 256, 128 and 64 neurons it would be 44,033 parameters, or 34 for each row.

The output layer leaves no choice: its size and its activation follow from the question.

| Question | Output layer | Loss |
|:--|:--|:--|
| Yes or no | `Dense(1, 'sigmoid')` | `binary_crossentropy` |
| One of N classes | `Dense(N, 'softmax')` | `sparse_categorical_crossentropy` |
| A number | `Dense(1)`, no activation | `mse` |

The loss is the measure of error that training tries to lower. The step The Training Loop explains it.

> **Warning:** Scale the inputs before they reach the network. If one column is counted in bytes and another from 0 to 1, the bytes drown everything else. The lab uses `StandardScaler`, fitted on the training rows only.

## Security angle: small data, small network

Labelled attacks are rare. The 1,600 training rows of the lab contain 191 rows marked as attacks, and many real teams have fewer confirmed incidents than that. A large network can learn 191 cases by heart, including the wrongly labelled ones.

When a vendor praises the number of parameters, ask for the number of confirmed attacks behind them. For tables of log features, that second figure says more about the quality of detection.

> **Takeaway:** The shape of a network decides how much it can learn and how much it can memorise. Start small and let unseen data ask for more.
