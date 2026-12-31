import pandas as pd
from sklearn.datasets import load_digits

digits = load_digits()
df = pd.DataFrame(digits.data, columns=[f"pixel_{i}" for i in range(64)])
df["target"] = digits.target

print("##SECTION:Raw pixel grid##")
# Print the raw 8x8 pixel grid — this is exactly what the ML model receives as input
image = digits.images[0].astype(int)
print(f"Image index 0 — label: {digits.target[0]}")
for row in image:
    print("  ".join(f"{v:2d}" for v in row))

print("##SECTION:Side-by-side comparison (1 vs 7)##")
# Compare two digits side-by-side to see how different classes differ numerically
for digit in [1, 7]:
    example = digits.images[digits.target == digit][0].astype(int)
    print(f"\n--- Digit {digit} ---")
    for row in example:
        print("  ".join(f"{v:2d}" for v in row))

print("##SECTION:Pixels most correlated with the label##")
# Rank the pixels by their correlation with the label. This is a first hint only:
# the label is a name, not an amount, so a useful pixel can have a low value
correlations = df.corr()["target"].abs().drop("target").sort_values(ascending=False)
print("\nTop 10 pixels most correlated with digit label:")
print(correlations.head(10).round(2))

print("##SECTION:Security feature analogy##")
# Key takeaway: to the model, an image is just a row of numbers — the same as a network log
print("\n=== Security Feature Analogy ===")
print("Digits:   [0, 0, 5, 13, 9, ...]  <- pixel brightnesses")
print("Network:  [1048576, 443, 0.24, 2, 14, ...]  <- bytes, port, duration, flags ...")
print("Same structure. Same algorithms. Different domain.")

print("\nDone: you looked at the digits as numbers, the way a model receives them.")
