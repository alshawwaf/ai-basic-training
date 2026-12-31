# Can You Trust This Model?
#
# HARMLESS BY DESIGN: the "attack" in this script prints one line and does
# nothing else. It writes two tiny files into a temporary folder and removes
# them at the end. No network, no download, no real model.
#
# 1. A pickle file runs a function while it is being loaded.
# 2. A safetensors file can be read as plain JSON and numbers.
# 3. A pinned hash shows whether a file is still the one you checked.

import hashlib
import json
import pickle
import pickletools
import struct
import tempfile
from pathlib import Path

import numpy as np
from safetensors.numpy import save_file

folder = tempfile.TemporaryDirectory()
PICKLE_FILE = Path(folder.name) / "pytorch_model.bin"
SAFE_FILE = Path(folder.name) / "model.safetensors"

# ============================================================
#   TASK 1: Load a pickle file and watch it run code
# ============================================================
print("=" * 60)
print("  TASK 1: A Pickle File Runs Code")
print("=" * 60)


class Surprise:
    """Pickle asks an object how to rebuild it. The answer may be any function."""

    def __reduce__(self):
        return print, ("  >>> This line was printed by the FILE, not by the script.",)


# To the person who loads it, this looks like a normal file with weights.
PICKLE_FILE.write_bytes(pickle.dumps({"weights": [0.5, -1.25, 2.0], "extra": Surprise()}))

print(f"\nLoading {PICKLE_FILE.name} ...")
model = pickle.loads(PICKLE_FILE.read_bytes())
print(f"Loaded. The weights look normal: {model['weights']}")
print("Here the function was print. An attacker would choose another one.")


# ============================================================
#   TASK 2: Look inside the pickle without loading it
# ============================================================
print("\n" + "=" * 60)
print("  TASK 2: Read the Instructions, Do Not Run Them")
print("=" * 60)

# genops walks through the instructions and executes none of them.
# This is the idea behind the pickle scan of a model hub.
print()
texts = []
for opcode, value, position in pickletools.genops(PICKLE_FILE.read_bytes()):
    if isinstance(value, str):
        texts.append(value)
    if opcode.name == "STACK_GLOBAL":
        print(f"  byte {position:>3}  {opcode.name:<13} fetch the function {texts[-2]}.{texts[-1]}")
    if opcode.name == "REDUCE":
        print(f"  byte {position:>3}  {opcode.name:<13} call it")

print("\nReal PyTorch files call a few known helpers that rebuild the numbers.")
print("Any other function in a file of weights needs an explanation.")


# ============================================================
#   TASK 3: Read a safetensors file by hand
# ============================================================
print("\n" + "=" * 60)
print("  TASK 3: Read a safetensors File by Hand")
print("=" * 60)

save_file({"weights": np.array([0.5, -1.25, 2.0], dtype=np.float32)}, SAFE_FILE)
raw = SAFE_FILE.read_bytes()

# The format: 8 bytes with the length of the header, the header as JSON, then numbers.
header_length = struct.unpack("<Q", raw[:8])[0]
header = json.loads(raw[8:8 + header_length])
print(f"\nFile size:     {len(raw)} bytes")
print(f"Header length: {header_length} bytes")
print(f"Header:        {json.dumps(header)}")

entry = header["weights"]
start, end = entry["data_offsets"]
body = raw[8 + header_length:]
print(f"Numbers:       {np.frombuffer(body[start:end], dtype='<f4').tolist()}")
print("\nA name, a type, a shape, a position. The format has no place for a function.")


# ============================================================
#   TASK 4: Pin the hash
# ============================================================
print("\n" + "=" * 60)
print("  TASK 4: Pin the Hash")
print("=" * 60)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(path, expected):
    found = sha256(path)
    verdict = "OK, same file" if found == expected else "STOP, not the file you checked"
    print(f"  {found[:16]}...  {verdict}")


# In a project this value stands in your code or your list of approved models.
PINNED = sha256(SAFE_FILE)
print(f"\nPinned: {PINNED[:16]}...")
print("Today:")
check(SAFE_FILE, PINNED)

changed = bytearray(raw)
changed[-1] ^= 1                    # flip one single bit in the last number
SAFE_FILE.write_bytes(changed)
print("After somebody flipped one bit:")
check(SAFE_FILE, PINNED)
last = np.frombuffer(bytes(changed)[-4:], dtype="<f4")[0]
print(f"\nThe file still opens. Its last number is now {last:.3g} instead of 2.0.")
print("The hash proves that nothing changed. It does not prove that the file was good.")

folder.cleanup()
print("\nDone: you opened two model files and trusted neither of them blindly.")
