# Lab: Can You Trust This Model?

You write two tiny model files yourself. One runs a function while it loads, the other cannot. Then you pin a hash and notice that somebody changed one bit. Nothing is downloaded.

> **Note:** The "attack" in this lab prints one line and does nothing else. Keep it that way, and never load a pickle file from somebody you do not know.

## Step 1: Write a pickle that calls a function

Create `04_can_you_trust.py` in the folder of this lab. When pickle saves an object, it asks the object how to rebuild it. The method `__reduce__` answers with a function and its arguments.

```python
import hashlib, json, pickle, pickletools, struct
from pathlib import Path
import numpy as np
from safetensors.numpy import save_file

class Surprise:
    def __reduce__(self):
        return print, ("  >>> This line was printed by the FILE, "
                       "not by the script.",)

model = {"weights": [0.5, -1.25, 2.0], "extra": Surprise()}
Path("pytorch_model.bin").write_bytes(pickle.dumps(model))
```

## Step 2: Load it

```python
print("Loading ...")
model = pickle.loads(Path("pytorch_model.bin").read_bytes())
print("Loaded. The weights look normal:", model["weights"])
```

```text
Loading ...
  >>> This line was printed by the FILE, not by the script.
Loaded. The weights look normal: [0.5, -1.25, 2.0]
```

Nothing in your code printed the second line. The person who loads the file still gets good weights, and has no reason to be suspicious.

## Step 3: Read the instructions instead

`pickletools.genops` walks through the file and runs none of it. A pickle scan builds on the same idea.

```python
texts = []
for op, value, pos in pickletools.genops(Path("pytorch_model.bin").read_bytes()):
    if isinstance(value, str):
        texts.append(value)
    if op.name == "STACK_GLOBAL":
        print(pos, "fetch the function", ".".join(texts[-2:]))
    if op.name == "REDUCE":
        print(pos, "call it")
```

You see `82 fetch the function builtins.print` and `148 call it`.

## Step 4: Read a safetensors file by hand

Save the same three numbers in the other format. The first 8 bytes hold the length of the header, then comes the header as JSON, then the numbers.

```python
SAFE = Path("model.safetensors")
save_file({"weights": np.array([0.5, -1.25, 2.0], dtype=np.float32)}, SAFE)
raw = SAFE.read_bytes()
length = struct.unpack("<Q", raw[:8])[0]
print(len(raw), "bytes, header", length)
print(json.loads(raw[8:8 + length]))
print(np.frombuffer(raw[8 + length:], dtype="<f4").tolist())
```

```text
84 bytes, header 64
{'weights': {'dtype': 'F32', 'shape': [3], 'data_offsets': [0, 12]}}
[0.5, -1.25, 2.0]
```

You read a model file with nothing but JSON and numbers.

## Step 5: Pin the hash

```python
def sha256(data):
    return hashlib.sha256(data).hexdigest()

pinned = sha256(raw)
changed = bytearray(raw)
changed[-1] ^= 1          # flip one bit in the last number
print(pinned[:16], sha256(changed)[:16], pinned == sha256(changed))
print(np.frombuffer(bytes(changed)[-4:], dtype="<f4")[0])
```

```text
18faffbc172db666 bd1c25b02b270af9 False
8.0
```

One bit turned the last number from 2 into 8. The file still opens, and only the hash gives it away. Delete the two files when you are done.

## Check your work

Compare your file with [solution_can_you_trust_this_model.py](solution_can_you_trust_this_model.py). It does the same steps in a temporary folder that it removes at the end.
