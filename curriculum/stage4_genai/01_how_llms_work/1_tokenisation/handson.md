# Lab: Tokenisation

You build a tokeniser with a list of 20 tokens, then you turn a sentence into IDs and back again. It needs no library. The lab of the next step, Vocabulary Limits, continues with the same file.

## Step 1: Create your script

Create a file called `01_tokenisation.py`. A comment at the top reminds you that nothing has to be installed:

```python
# No external libraries needed: this is pure Python
```

## Step 2: Build the vocabulary

The vocabulary gives every known word a number. `<UNK>` has ID 0 and stands for any word that is not on the list. `<EOS>` has ID 19 and marks the end of a text.

```python
vocab = {
    "<UNK>": 0,
    "the": 1, "network": 2, "connection": 3, "is": 4,
    "suspicious": 5, "malicious": 6, "benign": 7,
    "port": 8, "scan": 9, "firewall": 10, "blocked": 11,
    "allowed": 12, "traffic": 13, "alert": 14,
    "endpoint": 15, "detected": 16, "attack": 17, "normal": 18,
    "<EOS>": 19,
}

print("Vocabulary (20 tokens):")
for word, id_ in vocab.items():
    print(f"  {id_:2d}: {word}")
```

Run the file. The list starts and ends like this:

```text
Vocabulary (20 tokens):
   0: <UNK>
   1: the
   2: network
   ...
  18: normal
  19: <EOS>
```

## Step 3: Turn sentences into IDs

`encode` cuts the text at the spaces, looks up each word and adds the end token. The `0` in `vocab.get(word, 0)` is the answer for unknown words.

```python
def encode(text):
    ids = [vocab.get(word, 0) for word in text.split()]
    ids.append(vocab["<EOS>"])
    return ids

sentence1 = "the network connection is suspicious"
sentence2 = "port scan detected on endpoint"

print(f'"{sentence1}" -> {encode(sentence1)}')
print(f'"{sentence2}" -> {encode(sentence2)}')
```

```text
"the network connection is suspicious" -> [1, 2, 3, 4, 5, 19]
"port scan detected on endpoint" -> [8, 9, 16, 0, 15, 19]
```

The second list contains a 0. The word "on" is missing from the vocabulary, so it became `<UNK>`.

> **Tip:** If you see a `KeyError`, you wrote `vocab[word]`. Square brackets stop at an unknown word, while `.get(word, 0)` returns 0 and goes on.

## Step 4: Turn the IDs back into text

For the way back you need the list the other way round, from ID to word. Then you check that nothing was lost. The only difference is the end token, because `encode` added it.

```python
id_to_word = {id_: word for word, id_ in vocab.items()}

def decode(ids):
    return " ".join(id_to_word[i] for i in ids)

encoded = encode(sentence1)
decoded = decode(encoded)
print(f"{encoded} -> \"{decoded}\"")
print(f"Round-trip successful: {decoded == sentence1 + ' <EOS>'}")
```

```text
[1, 2, 3, 4, 5, 19] -> "the network connection is suspicious <EOS>"
Round-trip successful: True
```

## Check your work

Your file now does tasks 1 to 3 of the finished script. That script also prints a heading above each task. Before you go on, replace `encode(sentence1)` with `encode(sentence2)` and the comparison in the last line with `sentence2`. What does the round trip say now, and why? Then change both back.
