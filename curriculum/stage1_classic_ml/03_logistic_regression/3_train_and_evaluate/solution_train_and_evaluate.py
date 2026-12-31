import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix

# Generate the same synthetic phishing dataset as in the lab Feature Engineering for URLs
np.random.seed(42)
n, half = 1000, 500
def make_urls(n_legit, n_phish):
    legit = pd.DataFrame({
        'url_length':     np.random.normal(50, 15, n_legit).clip(10, 100).astype(int),
        'num_dots':       np.random.poisson(2.1, n_legit),
        'has_at_symbol':  (np.random.rand(n_legit) < 0.05).astype(int),
        'uses_https':     (np.random.rand(n_legit) < 0.82).astype(int),
        'num_subdomains': np.random.poisson(0.8, n_legit),
        'has_ip_address': (np.random.rand(n_legit) < 0.02).astype(int),
        'num_hyphens':    np.random.poisson(0.4, n_legit),
        'path_length':    np.random.normal(18, 10, n_legit).clip(0, 60).astype(int),
        'is_phishing':    0
    })
    phish = pd.DataFrame({
        'url_length':     np.random.normal(80, 25, n_phish).clip(30, 250).astype(int),
        'num_dots':       np.random.poisson(3.8, n_phish),
        'has_at_symbol':  (np.random.rand(n_phish) < 0.20).astype(int),
        'uses_https':     (np.random.rand(n_phish) < 0.61).astype(int),
        'num_subdomains': np.random.poisson(1.8, n_phish),
        'has_ip_address': (np.random.rand(n_phish) < 0.12).astype(int),
        'num_hyphens':    np.random.poisson(1.4, n_phish),
        'path_length':    np.random.normal(35, 18, n_phish).clip(0, 150).astype(int),
        'is_phishing':    1
    })
    return pd.concat([legit, phish], ignore_index=True).sample(frac=1, random_state=42)
df = make_urls(half, half)
FEATURES = ['url_length', 'num_dots', 'has_at_symbol', 'uses_https',
            'num_subdomains', 'has_ip_address', 'num_hyphens', 'path_length']
X = df[FEATURES]
y = df['is_phishing']
# Hold out 20% for testing; stratify keeps the same class ratio in both splits
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print("=" * 60)
print("TASK 1 — Feature scaling")
print("=" * 60)
# StandardScaler centres each feature to mean=0 and std=1 so no single feature dominates
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled  = scaler.transform(X_test)          # transform only: never fit the scaler on test data
#
# Compare raw vs scaled url_length to verify the scaler worked
raw_col   = X_train['url_length']
scaled_col = X_train_scaled[:, 0]   # url_length is first column
print(f"Raw url_length:    mean={raw_col.mean():.1f}, std={raw_col.std():.1f}")
print(f"Scaled url_length: mean={scaled_col.mean():.2f}, std={scaled_col.std():.2f}")

print("\n" + "=" * 60)
print("TASK 2 — Model coefficients")
print("=" * 60)
# Train logistic regression on the scaled features
model = LogisticRegression(max_iter=1000, random_state=42)
model.fit(X_train_scaled, y_train)
# With scaled data, coefficient magnitude shows each feature's relative importance
coef_df = pd.DataFrame({
    'feature': FEATURES,
    'coefficient': model.coef_[0]
}).sort_values('coefficient', key=abs, ascending=False)
print(coef_df.to_string(index=False))

print("\n" + "=" * 60)
print("TASK 3 — Evaluation: classification report + confusion matrix")
print("=" * 60)
# Predict on the held-out test set and print precision, recall, and F1 per class
y_pred = model.predict(X_test_scaled)
print(classification_report(y_test, y_pred,
                             target_names=['legitimate', 'phishing']))
#
# Confusion matrix: TN/FP/FN/TP — FN matters most in security (missed phishing)
cm = confusion_matrix(y_test, y_pred)
print("\nConfusion matrix:")
print("                Predicted Legit  Predicted Phishing")
print(f"Actual Legit       {cm[0,0]:3d} (TN)         {cm[0,1]:3d} (FP)")
print(f"Actual Phish       {cm[1,0]:3d} (FN)         {cm[1,1]:3d} (TP)")
#
# Optional: seaborn heatmap
# import seaborn as sns
# sns.heatmap(cm, annot=True, fmt='d', xticklabels=['Legit','Phish'],
#             yticklabels=['Legit','Phish'])
# plt.show()

print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Scaled vs unscaled comparison")
print("=" * 60)
# Train on raw (unscaled) features with fewer iterations to demonstrate convergence issues
import warnings
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    model_unscaled = LogisticRegression(max_iter=100, random_state=42)
    model_unscaled.fit(X_train, y_train)
    if w:
        print(f"Warning: {w[-1].message}")
# Compare accuracy: here it is almost the same. Scaling helps the optimiser converge
# and makes the coefficients comparable
acc_scaled   = model.score(X_test_scaled, y_test)
acc_unscaled = model_unscaled.score(X_test, y_test)
print(f"Scaled model accuracy:   {acc_scaled:.3f}")
print(f"Unscaled model accuracy: {acc_unscaled:.3f}")
